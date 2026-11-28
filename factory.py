import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

REPO_URL = "https://github.com/pallets/click"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
AUTHOR_NAME = "Siddesh Lohkare"
MODEL_NAME = os.getenv("LLM_MODEL", "qwen/qwen3.8-27b")

TARGET_MODULES = [
    {
        "id": "01",
        "file": "src/click/types.py",
        "domain": "Custom Parameter Type Validation & Conversion",
        "regression_tests": ["tests/test_arguments.py", "tests/test_options.py"],
    },
    {
        "id": "02",
        "file": "src/click/formatting.py",
        "domain": "Help Text & Usage Formatting Engine",
        "regression_tests": ["tests/test_formatting.py"],
    },
    {
        "id": "03",
        "file": "src/click/core.py",
        "domain": "Command & Group Execution / Context Lifecycle",
        "regression_tests": ["tests/test_basic.py", "tests/test_commands.py"],
    },
    {
        "id": "04",
        "file": "src/click/decorators.py",
        "domain": "CLI Option & Argument Decorators",
        "regression_tests": ["tests/test_options.py", "tests/test_arguments.py"],
    },
    {
        "id": "05",
        "file": "src/click/shell_completion.py",
        "domain": "Shell Completion Filtering & Candidate Generation",
        "regression_tests": ["tests/test_shell_completion.py"],
    },
]

SYSTEM_PROMPT = """You are an expert Python benchmark engineer creating Harbor v0.25.0 feature-development tasks for pallets/click (commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1).

Rules:
1. Design a brand-new, standalone additive feature (e.g., a new ParamType subclass, helper class, or function) appended to the end of the module using `"old_str": ""`. NEVER modify or redefine existing Click classes/functions (like Choice, Option, or Command) so existing regression tests cannot break.
   Every test in `test_feature.py` MUST directly import and exercise the new symbol so that ALL tests in `fail_to_pass` fail on unpatched Click.
2. Return ONLY valid JSON with keys:
   - "slug": snake_case short name (e.g., "duration_param_type")
   - "description": 1-sentence summary
   - "instruction_md": Detailed, unambiguous feature specification for an AI coding agent. Do NOT include implementation code.
   - "edits": List of exact search-and-replace edits, each object having:
       {"file": "src/click/...", "old_str": "<exact verbatim substring copied from the provided snippet>", "new_str": "<replacement code>"}
     CRITICAL: You may ONLY edit the Primary File or `src/click/__init__.py` (both provided verbatim in the user message). To add new classes/functions at the end of the file, set `"old_str": ""` (preferred!). Otherwise copy `old_str` character-for-character from the snippet.
   - "test_feature_py": Complete pytest file testing the new feature (normal cases, edge cases, error raising). Import click normally (`import click`). If using CliRunner, ALWAYS write `from click.testing import CliRunner` (NEVER `click.testing.CliRunner()`).
   - "fail_to_pass": List of pytest node IDs inside test_feature.py, e.g. ["test_feature.py::test_valid_input", "test_feature.py::test_invalid_input"].
3. Keep the feature focused (1-2 files modified, ~30-60 lines of clean Python) and keep instruction_md concise (~150 words).
4. Your JSON MUST contain ALL 6 top-level keys: "slug", "description", "instruction_md", "edits", "test_feature_py", "fail_to_pass".
"""


def write_unix(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.replace("\r\n", "\n"))


def parse_json_response(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```\$", "", text)
    return json.loads(text)


def generate_task_spec(module_cfg: dict, error_feedback: str = "") -> dict:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set in your PowerShell environment.")

    local_file = Path("click") / module_cfg["file"]
    full_text = local_file.read_text(encoding="utf-8")
    source_snippet = full_text[-2500:]
    init_snippet = (Path("click") / "src/click/__init__.py").read_text(encoding="utf-8")[-800:]

    user_msg = (
        f"Target Subsystem: {module_cfg['domain']}\n"
        f"Primary File ({module_cfg['file']}):\n```python\n{source_snippet}\n```\n\n"
        f"Package Exports File (src/click/__init__.py):\n```python\n{init_snippet}\n```\n"
    )
    if error_feedback:
        user_msg += (
            f"\nPrevious attempt failed validation with error:\n{error_feedback}\n"
            "Fix the edits or tests so everything applies and passes cleanly."
        )

    models_to_try = [MODEL_NAME, "openai/gpt-oss-120b"]
    url = "https://api.groq.com/openai/v1/chat/completions"

    last_err = None
    for retry in range(6):
        current_model = models_to_try[retry % len(models_to_try)]
        payload = {
            "model": current_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            "temperature": 0.3,
            "max_completion_tokens": 4096,
            "response_format": {"type": "json_object"},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "InnodataTaskFactory/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                raw_text = data["choices"][0]["message"]["content"]
                return parse_json_response(raw_text)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            last_err = f"HTTP {e.code} on {current_model}: {body}"
            if e.code in (429, 503, 504, 404, 400):
                wait_sec = 35 if e.code == 429 else 5 * (retry + 1)
                print(f"   [Groq {e.code} on {current_model}] Retrying in {wait_sec}s...")
                time.sleep(wait_sec)
                continue
            raise RuntimeError(f"Groq API {last_err}") from e
        except (TimeoutError, urllib.error.URLError) as e:
            last_err = f"Timeout/Network error on {current_model}: {e}"
            wait_sec = 5 * (retry + 1)
            print(f"   [{last_err}] Retrying in {wait_sec}s...")
            time.sleep(wait_sec)

    raise RuntimeError(f"All Groq retries failed. Last error: {last_err}")


def build_clean_patch(edits: list[dict]) -> str:
    """Apply edits to local click/ repo, capture real `git diff`, then reset click/."""
    repo_dir = Path("click")
    subprocess.run(["git", "-C", str(repo_dir), "checkout", "--", "."], check=True)
    try:
        for edit in edits:
            rel_path = edit["file"].lstrip("/")
            if rel_path.startswith("click/"):
                rel_path = rel_path[len("click/"):]
            target = repo_dir / rel_path
            text = target.read_text(encoding="utf-8").replace("\r\n", "\n")
            old_str = edit["old_str"].replace("\r\n", "\n")
            new_str = edit["new_str"].replace("\r\n", "\n")
            if not old_str.strip():
                target.write_text(text.rstrip() + "\n\n" + new_str.strip() + "\n", encoding="utf-8", newline="\n")
            elif old_str in text:
                target.write_text(text.replace(old_str, new_str, 1), encoding="utf-8", newline="\n")
            else:
                raise ValueError(f"old_str not found verbatim in {rel_path}")

        diff_proc = subprocess.run(
            ["git", "-C", str(repo_dir), "diff"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        if not diff_proc.stdout.strip():
            raise ValueError("Generated git diff is empty.")
        return diff_proc.stdout
    finally:
        subprocess.run(["git", "-C", str(repo_dir), "checkout", "--", "."], check=True)


def assemble_harbor_package(task_dir: Path, spec: dict, patch_text: str, module_cfg: dict) -> None:
    slug = f"task_{module_cfg['id']}_{spec['slug']}"

    write_unix(task_dir / "instruction.md", spec["instruction_md"].strip() + "\n")

    task_toml = f"""schema_version = "1.4"
artifacts = []

[task]
name = "Siddesh-Lohkare/{slug}"
version = "1.0.0"
description = {json.dumps(spec["description"])}
authors = [{{ name = {json.dumps(AUTHOR_NAME)} }}]
keywords = ["python", "click", "cli", "feature"]

[metadata]
repo = "{REPO_URL}"
base_commit = "{BASE_COMMIT}"
license = "BSD-3-Clause"

[verifier]
timeout_sec = 600.0
collect = []

[verifier.env]

[agent]
timeout_sec = 600.0

[environment]
network_mode = "public"
build_timeout_sec = 600.0
os = "linux"
mcp_servers = []

[environment.env]

[solution.env]
"""
    write_unix(task_dir / "task.toml", task_toml)

    dockerfile = f"""FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git patch && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN git clone {REPO_URL}.git . && \\
    git checkout {BASE_COMMIT} && \\
    pip install --no-cache-dir -e . pytest
"""
    write_unix(task_dir / "environment" / "Dockerfile", dockerfile)

    write_unix(task_dir / "solution" / "feature.patch", patch_text)
    solve_sh = """#!/bin/bash
set -euo pipefail
cd /app
git apply /solution/feature.patch
"""
    write_unix(task_dir / "solution" / "solve.sh", solve_sh)

    valid_p2p = [t for t in module_cfg["regression_tests"] if (Path("click") / t).exists()]
    write_unix(task_dir / "tests" / "test_feature.py", spec["test_feature_py"].strip() + "\n")
    write_unix(task_dir / "tests" / "fail_to_pass.json", json.dumps(spec["fail_to_pass"], indent=2) + "\n")
    write_unix(task_dir / "tests" / "pass_to_pass.json", json.dumps(valid_p2p, indent=2) + "\n")

    test_sh = """#!/bin/bash
set -uo pipefail
cd /app
mkdir -p /logs/verifier

python3 -c '
import json, subprocess, sys
p2p = json.load(open("/tests/pass_to_pass.json"))
if p2p:
    res = subprocess.run(["pytest", "-q", *p2p])
    if res.returncode != 0:
        open("/logs/verifier/reward.txt", "w").write("0.0\\n")
        sys.exit(0)
'
if [ -f /logs/verifier/reward.txt ]; then
    exit 0
fi

python3 -c '
import json, subprocess
f2p = json.load(open("/tests/fail_to_pass.json"))
passed = 0
for node in f2p:
    res = subprocess.run(["pytest", "-q", "/tests/" + node])
    if res.returncode == 0:
        passed += 1
reward = 1.0 if passed == len(f2p) else round(passed / max(len(f2p), 1), 4)
open("/logs/verifier/reward.txt", "w").write(f"{reward}\\n")
print(f"Feature tests passed: {passed}/{len(f2p)} -> reward={reward}")
'
"""
    write_unix(task_dir / "tests" / "test.sh", test_sh)


def run_harbor_agent(task_dir: Path, agent: str, out_dir: Path) -> tuple[float | None, str]:
    cmd = [
        sys.executable, "-c", "from harbor.cli.main import app; app()",
        "run", "-p", str(task_dir), "-a", agent, "-k", "1", "-o", str(out_dir), "--no-delete", "-y"
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    logs = proc.stdout + "\n" + proc.stderr
    test_outs = list(out_dir.rglob("test-stdout.txt"))
    if test_outs:
        latest_test = sorted(test_outs, key=lambda f: f.stat().st_mtime)[-1]
        logs += "\n=== PYTEST OUTPUT ===\n" + latest_test.read_text(encoding="utf-8", errors="ignore")
    reward_files = list(out_dir.rglob("reward.txt"))
    if not reward_files:
        return None, logs
    latest_reward = sorted(reward_files, key=lambda p: p.stat().st_mtime)[-1]
    try:
        return float(latest_reward.read_text().strip()), logs
    except ValueError:
        return None, logs


def main() -> None:
    print("Starting Innodata Coding Task Factory (Groq)...")
    out_root = Path("generated_tasks")
    log_root = Path("validation_logs")
    out_root.mkdir(exist_ok=True)
    log_root.mkdir(exist_ok=True)

    summary = []
    for mod in TARGET_MODULES:
        error_msg = ""
        for attempt in range(1, 4):
            print(f"[{mod['id']}] Generating task for {mod['domain']} (attempt {attempt})...")
            try:
                spec = generate_task_spec(mod, error_msg)
                missing = [k for k in ("slug", "description", "instruction_md", "edits", "test_feature_py") if k not in spec]
                if missing:
                    raise KeyError(f"Missing required JSON keys: {missing}")
                if not spec.get("fail_to_pass"):
                    spec["fail_to_pass"] = [
                        f"test_feature.py::{fn}"
                        for fn in re.findall(r"^def (test_\w+)\s*\(", spec["test_feature_py"], re.M)
                    ]
                if not spec["fail_to_pass"]:
                    raise ValueError("No test_ functions found in test_feature_py")
                patch_text = build_clean_patch(spec["edits"])
            except Exception as e:
                print(f"   -> Patch build failed: {e}")
                error_msg = str(e)
                time.sleep(3)
                continue

            task_dir = out_root / f"task_{mod['id']}_{spec['slug']}"
            assemble_harbor_package(task_dir, spec, patch_text, mod)

            nop_reward, nop_logs = run_harbor_agent(task_dir, "nop", log_root / f"{task_dir.name}_nop")
            oracle_reward, oracle_logs = run_harbor_agent(task_dir, "oracle", log_root / f"{task_dir.name}_oracle")

            write_unix(log_root / f"{task_dir.name}_nop.log", nop_logs)
            write_unix(log_root / f"{task_dir.name}_oracle.log", oracle_logs)

            print(f"   -> nop={nop_reward}, oracle={oracle_reward}")
            if nop_reward == 0.0 and oracle_reward == 1.0:
                summary.append({"task": task_dir.name, "nop": nop_reward, "oracle": oracle_reward, "status": "PASS"})
                break
            error_msg = f"nop={nop_reward}, oracle={oracle_reward}\nOracle logs:\n{oracle_logs[-3000:]}"

    write_unix(log_root / "validation_summary.json", json.dumps(summary, indent=2))
    print("\nValidation Summary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()