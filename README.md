# Innodata AI Hackathon (Track 1) — Coding Task Factory for `pallets/click`

Automated Harbor v0.25.0 benchmark task factory targeting `pallets/click` (commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`).

## Architecture
1. **Spec Generation:** Prompts Groq (`qwen/qwen3.8-27b` with `openai/gpt-oss-120b` fallback) to design additive features for target Click modules.
2. **Clean Patch Capture:** Applies structured edits to a local clone and extracts guaranteed-valid unified diffs via `git diff`.
3. **Harbor Packaging:** Assembles all 9 required Harbor files (`task.toml`, `instruction.md`, `Dockerfile`, `feature.patch`, `solve.sh`, `test.sh`, `test_feature.py`, `fail_to_pass.json`, `pass_to_pass.json`).
4. **Self-Healing Validation Loop:** Executes Harbor `nop` and `oracle` agents in Docker, feeding pytest tracebacks back on failure until `nop=0.0` and `oracle=1.0`.

## Validation Results (5/5 PASS)

| Task | `nop` | `oracle` | Status |
| :--- | :---: | :---: | :---: |
| `task_01_duration_param_type` | 0.0 | 1.0 | PASS |
| `task_02_aligned_key_value_pairs` | 0.0 | 1.0 | PASS |
| `task_03_context_lifecycle_tracker` | 0.0 | 1.0 | PASS |
| `task_04_version_flag_option` | 0.0 | 1.0 | PASS |
| `task_05_filter_completion_candidates` | 0.0 | 1.0 | PASS |
