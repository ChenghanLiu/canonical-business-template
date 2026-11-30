"""Opt-in deterministic Docker smoke, not a generation benchmark or repair run."""

import argparse
import json
import sys
import time
import uuid
from pathlib import Path

from static_frontend_fixture import StaticFixture, boundary, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = boundary.CUSTOMER_ROOT / ("static-frontend-contract-smoke-" + uuid.uuid4().hex[:12])
    started = time.monotonic()
    preflight = {}
    for key, command in [("version", ["docker", "version"]), ("compose", ["docker", "compose", "version"]),
                         ("containersBefore", ["docker", "ps", "--format", "{{.ID}} {{.Names}}"] )]:
        preflight[key] = boundary.run_command(command, Path.cwd(), 15)
    write_json(args.output / "docker-preflight.json", preflight)
    if any(value["status"] != "PASS" for value in preflight.values()):
        raise SystemExit("Docker preflight blocked; no smoke executed.")
    fixture = StaticFixture(root)
    result = fixture.run(args.output / "flow", live=True)
    result["fixtureRoot"] = str(root)
    result["totalDurationSeconds"] = round(time.monotonic() - started, 3)
    result["containersAfter"] = boundary.run_command(["docker", "ps", "--format", "{{.ID}} {{.Names}}"], Path.cwd(), 15)
    result["unrelatedContainersPreserved"] = sorted(preflight["containersBefore"]["stdout"].splitlines()) == sorted(result["containersAfter"]["stdout"].splitlines())
    write_json(args.output / "static-frontend-smoke-result.json", result)
    print(json.dumps({key: value for key, value in result.items() if key not in {"stage2", "realRevalidation", "stage7", "containersAfter"}}, indent=2))
    return 0 if result["status"] == "PASS" and result["unrelatedContainersPreserved"] else 1


if __name__ == "__main__":
    sys.exit(main())
