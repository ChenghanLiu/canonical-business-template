#!/usr/bin/env python3
"""Portable Stage 1-7/build/integrity gates; never generates customer applications."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
BLACKBOX = Path(__file__).resolve().parent


def checks():
    groups = [("stage1", "tests"), ("stage2", "generation/tests"),
              ("stage3", "backend_acceptance/tests"), ("stage4", "browser_acceptance/tests"),
              ("stage5", "visual_qa/tests"), ("diversity", "ui_diversity/tests"),
              ("stage6", "repair/tests"), ("stage7", "delivery/tests")]
    result = [(name, [sys.executable, "-B", "-m", "unittest", "discover", "-s",
                     str(BLACKBOX / folder), "-p", "test_*.py", "-v"], ROOT)
              for name, folder in groups]
    result += [
        ("maven-test", ["mvn", "test"], ROOT / "backend"),
        ("maven-package", ["mvn", "package"], ROOT / "backend"),
        ("frontend-build", ["npm", "run", "build"], ROOT / "frontend"),
        ("python-syntax", [sys.executable, "-B", "-c",
            "import ast,pathlib; [ast.parse(p.read_text(),filename=str(p)) for p in "
            "pathlib.Path('requirement-workflow/blackbox').rglob('*.py')]"], ROOT),
        ("node-syntax", [sys.executable, "-B", "-c",
            "import pathlib,subprocess; [subprocess.check_call(['node','--check',str(p)]) for p in "
            "pathlib.Path('requirement-workflow/blackbox').rglob('*') if p.suffix in {'.cjs','.mjs'}]"], ROOT),
        ("git-diff-check", ["git", "diff", "--check"], ROOT),
        ("git-fsck", ["git", "fsck", "--full"], ROOT),
    ]
    return result


def run(output, selected=None):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
               NODE_PATH=str(ROOT / "frontend/node_modules"))
    env.setdefault("RUN_STAGE7_LIVE_SMOKE", "0")
    results = {}
    for name, command, cwd in checks():
        if selected and name not in selected:
            continue
        started = time.monotonic()
        try:
            result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=1200)
            log = result.stdout + result.stderr
            row = {"status": "PASS" if result.returncode == 0 else "FAIL", "exitCode": result.returncode}
        except (OSError, subprocess.SubprocessError) as exc:
            log, row = str(exc), {"status": "FAIL", "error": str(exc)}
        found = re.search(r"Ran (\d+) tests? in", log)
        row.update(command=command, cwd=str(cwd), testsRun=int(found.group(1)) if found else 0,
                   durationSeconds=round(time.monotonic() - started, 3))
        for label in ("failures", "errors", "skipped"):
            found = re.search(label + r"=(\d+)", log)
            row[label] = int(found.group(1)) if found else 0
        (output / (name + ".log")).write_text(log, encoding="utf-8")
        results[name] = row
        (output / "verification-result.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(name + " " + json.dumps(row), flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="New evidence directory; existing paths are refused")
    parser.add_argument("--gate", action="append", choices=[row[0] for row in checks()],
                        help="Focused verification only; omit for the complete 15-gate suite")
    args = parser.parse_args()
    results = run(args.output, args.gate)
    return 0 if results and all(row["status"] == "PASS" for row in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
