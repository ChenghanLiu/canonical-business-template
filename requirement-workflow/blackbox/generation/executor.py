#!/usr/bin/env python3
"""Compile a Stage-2 prompt and optionally invoke Codex inside the safe boundary."""

import argparse
import json
import sys
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from generation.prompt_compiler import compile_generation_prompt, validate_compiled_prompt
from generation.provider.boundary import CUSTOMER_ROOT, CodexCliProvider, canonical_result_path_for_run, execute_stage2_generation, planned_customer_workspace, provider_preflight


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--framework-root", default=str(Path(__file__).resolve().parents[3]))
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--acceptance-plan", required=True)
    parser.add_argument("--coverage-matrix", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--customer-root", default=str(CUSTOMER_ROOT))
    parser.add_argument("--timeout-seconds", type=int, default=180)
    parser.add_argument("--compile-only", action="store_true")
    args = parser.parse_args(argv)

    customer_root = Path(args.customer_root)
    customer_workspace = planned_customer_workspace(args.run_id, customer_root)
    result_path = canonical_result_path_for_run(args.run_id, customer_root)
    workspace_constraints = {
        "approvedCustomerRoot": str(customer_root),
        "customerWorkspace": str(customer_workspace),
        "canonicalGenerationResultPath": str(result_path),
        "forbiddenPaths": ["/Users/liuchenghan/Desktop/canonical-business-template"],
        "frameworkMutationAllowed": False,
        "frozenInputMutationAllowed": False,
        "compiledPromptMutationAllowed": False,
    }
    compiled = compile_generation_prompt(args.requirements, args.acceptance_plan, args.coverage_matrix, args.output, workspace_constraints=workspace_constraints)
    validation = validate_compiled_prompt(compiled["promptText"])
    if validation["status"] != "PASS":
        print(json.dumps({"status": "FAIL", "validation": validation}, indent=2))
        return 1

    preflight = provider_preflight()
    if args.compile_only:
        print(
            json.dumps(
                {
                    "status": "COMPILED",
                    "promptPath": str(compiled["promptPath"]),
                    "manifestPath": str(compiled["manifestPath"]),
                    "customerWorkspace": str(customer_workspace),
                    "canonicalGenerationResultPath": str(result_path),
                    "compiledGenerationPromptHash": compiled["manifest"]["hashes"]["compiledGenerationPromptHash"],
                    "preflight": preflight,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0

    if not preflight["codexCliInstalled"]:
        print(json.dumps({"status": "FAIL", "reason": "Codex CLI is not installed or not on PATH.", "preflight": preflight}, indent=2, sort_keys=True))
        return 1

    result = execute_stage2_generation(
        args.framework_root,
        compiled["promptPath"],
        compiled["manifestPath"],
        [args.requirements, args.acceptance_plan, args.coverage_matrix],
        args.run_id,
        CodexCliProvider(customer_root, args.framework_root),
        args.timeout_seconds,
        customer_root,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS_TO_BLACK_BOX_VALIDATION" else 1


if __name__ == "__main__":
    sys.exit(main())
