#!/bin/bash
set -uo pipefail
cd /app
mkdir -p /logs/verifier

python3 -c '
import json, subprocess, sys
p2p = json.load(open("/tests/pass_to_pass.json"))
if p2p:
    res = subprocess.run(["pytest", "-q", *p2p])
    if res.returncode != 0:
        open("/logs/verifier/reward.txt", "w").write("0.0\n")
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
open("/logs/verifier/reward.txt", "w").write(f"{reward}\n")
print(f"Feature tests passed: {passed}/{len(f2p)} -> reward={reward}")
'
