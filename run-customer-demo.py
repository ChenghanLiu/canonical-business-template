#!/usr/bin/env python3
"""Small operator entry point for one native Black-Box Agentic V1 run."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
if str(BLACKBOX) not in sys.path:
    sys.path.insert(0, str(BLACKBOX))


MIN_SUPPORTED_PYTHON = (3, 12)


def ensure_supported_python(version=None):
    version = version or sys.version_info[:2]
    if tuple(version[:2]) < MIN_SUPPORTED_PYTHON:
        raise SystemExit(
            "Unsupported Python %s.%s. This entry point requires Python %s.%s+; "
            "set BLACKBOX_PYTHON to the validated managed runtime."
            % (version[0], version[1], MIN_SUPPORTED_PYTHON[0], MIN_SUPPORTED_PYTHON[1])
        )


ensure_supported_python()

from canonical_runner import CanonicalRunner
from generation.provider.boundary import CUSTOMER_ROOT


def make_run_id(name):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return "%s-%s" % (name, stamp)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Run the authoritative Black-Box Agentic V1 customer pipeline."
    )
    parser.add_argument("requirements", type=Path, help="absolute or relative Markdown/text requirements file")
    parser.add_argument("--name", default="customer-demo", help="safe run name prefix")
    parser.add_argument(
        "--output",
        type=Path,
        help="fresh evidence directory; defaults to requirement-workflow/runs/<run-id>",
    )
    parser.add_argument(
        "--preflight-only",
        action="store_true",
        help="validate inputs and the native graph without starting providers",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    requirements = args.requirements.expanduser().resolve()
    if not requirements.is_file() or not os.access(requirements, os.R_OK):
        raise SystemExit("Requirements file must exist and be readable: %s" % requirements)
    if not requirements.stat().st_size:
        raise SystemExit("Requirements file must not be empty: %s" % requirements)
    if "/" in args.name or "\\" in args.name or ".." in args.name or not args.name.strip():
        raise SystemExit("--name must be a nonempty simple name without path separators or traversal")
    if shutil.disk_usage(ROOT).free < 10 * 1024**3:
        raise SystemExit("At least 10 GiB free disk space is required before a customer run")

    run_id = make_run_id(args.name)
    output = (args.output or ROOT / "requirement-workflow" / "runs" / run_id).expanduser().resolve()
    if output.exists():
        raise SystemExit("Evidence directory must be fresh: %s" % output)
    output.parent.mkdir(parents=True, exist_ok=True)
    configuration = {
        "runId": run_id,
        "repairRounds": 2,
        "timeoutSeconds": 600,
        "generationTimeoutSeconds": 3600,
        "aiGeneratedImages": False,
        "technicalConstraints": {
            "backend": "Java / Spring Boot / Maven stable track",
            "frontend": "Real responsive browser frontend; language and domain follow requirements; composition is free",
            "database": "Relational database, portable Compose, idempotent coherent demo bootstrap",
            "deployment": "Portable source-owned Docker Compose, dynamic run-owned URL discovery",
            "assetPolicy": "Legitimate real web-sourced local assets with provenance and hashes; AI-generated images prohibited; preserve required versus optional asset truth",
            "requirementsAuthority": "Resolve ordinary uncertainties and freeze material assumptions",
        },
    }
    destination = {"runDirectory": str(output), "customerRoot": str(CUSTOMER_ROOT)}
    runner = CanonicalRunner(requirements, configuration, destination)
    preflight = runner.preflight()
    if args.preflight_only:
        print(json.dumps({"status": "PREFLIGHT_PASS", "runId": run_id, "evidenceDirectory": str(output), "graph": preflight["graph"]}, ensure_ascii=False, indent=2))
        return 0
    result = runner.run()
    engineering = result.get("results", {}).get("ENGINEERING_RESULT", {})
    final = result.get("results", {}).get("FINAL_ACCEPTANCE", {})
    acceptance = result.get("results", {}).get("ACCEPTANCE_RESULT", {})
    delivery = result.get("results", {}).get("DELIVERY_RESULT", {})
    repair = result.get("results", {}).get("REPAIR_RESULT", {})
    print(json.dumps({
        "status": result.get("status"),
        "runId": run_id,
        "evidenceDirectory": str(output),
        "customerWorkspace": engineering.get("customerWorkspace"),
        "canonicalResult": str(output / "canonical-result.json"),
        "delivery": {
            "status": delivery.get("status"),
            "archive": delivery.get("archive"),
            "restoredWorkspace": delivery.get("restoredWorkspace"),
            "restoreVerification": delivery.get("restoreVerification"),
        },
        "stages": {
            "stage2": engineering.get("status"),
            "stage3": acceptance.get("status"),
            "stage4": final.get("status"),
            "stage5": final.get("stage5", {}).get("status") if isinstance(final.get("stage5"), dict) else None,
        },
        "customerRepairRounds": repair.get("roundsExecuted", 0),
        "findings": result.get("artifactFailures", {}),
        "provider": engineering.get("invocation", {}),
        "durationSeconds": result.get("durationSeconds"),
    }, ensure_ascii=False, indent=2))
    return 0 if result.get("status") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
