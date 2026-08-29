#!/usr/bin/env python3
"""Requirement Compiler V1 CLI.

Compiles raw customer requirements into P1 `customer-requirements.yaml`.
This tool stops at P1 and does not perform Canonical mapping, product planning,
or customer code generation.
"""

import argparse
import os
import sys
from pathlib import Path

from gates import evaluate_semantic_gate, validate_schema
from models import COMPILER_VERSION, WORKFLOW_VERSION, FakeModelClient, HeuristicModelClient, OpenAICompatibleModelClient
from normalizer import normalize_model_output
from output_writer import write_run
from prompt_builder import build_request
from yaml_io import read_structured


TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))
from traceability_contract import attach_p1_trace, required_failures


MAX_REPAIR_ATTEMPTS = 2


def compile_requirements(input_path, output_dir, client=None, clarifications_path=None, live=False, model=None, validate_only=False, root=None):
    input_path = Path(input_path)
    if input_path.suffix.lower() not in {".md", ".txt"}:
        raise ValueError("Requirement Compiler V1 supports .md and .txt inputs")
    raw_text = input_path.read_text(encoding="utf-8")
    clarifications = read_structured(clarifications_path) if clarifications_path else {}
    client = client or (OpenAICompatibleModelClient(model=model) if live else HeuristicModelClient())
    request = build_request(raw_text, input_path, clarifications=str(clarifications or ""), root=root)
    repair_attempts = 0
    model_output = client.compile(request)
    p1_dir = Path(output_dir) / "p1"
    p1_dir.mkdir(parents=True, exist_ok=True)
    while True:
        artifact = normalize_model_output(model_output, raw_text, clarifications)
        artifact = attach_p1_trace(raw_text, artifact)
        schema_findings = validate_schema(artifact, p1_dir, root=root)
        gate = evaluate_semantic_gate(artifact, schema_findings)
        trace_failures = required_failures(artifact.get("traceabilityContract", {}).get("requirements", []))
        if trace_failures:
            gate["status"] = "FAIL"
            gate["nextPhaseAllowed"] = None
            gate.setdefault("findings", []).extend(
                {
                    "code": "P1_REQUIRED_REQUIREMENT_NOT_PRESERVED",
                    "severity": "BLOCKING",
                    "message": "Required requirement is not preserved in P1 trace: %s" % item.get("requirementId"),
                    "requirementId": item.get("requirementId"),
                }
                for item in trace_failures
            )
        schema_ok = not schema_findings
        if schema_ok or repair_attempts >= MAX_REPAIR_ATTEMPTS or validate_only:
            break
        repair_attempts += 1
        model_output = client.repair(request, model_output, schema_findings)
    result = {
        "schemaVersion": 1,
        "status": gate["status"],
        "schemaValidation": "PASS" if not schema_findings else "FAIL",
        "semanticGate": gate["status"],
        "assumptionCount": len(artifact.get("assumptions", [])),
        "conflictCount": len(artifact.get("conflicts", [])),
        "unresolvedCount": len(artifact.get("unresolvedItems", [])),
        "blockingCount": gate["blockingCount"],
        "traceabilityContractVersion": artifact.get("traceabilityContract", {}).get("contractVersion"),
        "traceabilityCoverage": artifact.get("traceabilityContract", {}).get("summary", {}),
        "repairAttempts": repair_attempts,
        "nextPhaseAllowed": gate["nextPhaseAllowed"],
        "findings": gate["findings"],
    }
    metadata = {
        "workflowVersion": WORKFLOW_VERSION,
        "compilerVersion": COMPILER_VERSION,
        "inputPath": str(input_path),
        "modelClient": client.name,
        "modelIdentifier": model or os.environ.get("REQUIREMENT_COMPILER_MODEL") if live else client.name,
        "validationResult": result["status"],
        "repairAttempts": repair_attempts,
    }
    write_run(output_dir, input_path, artifact, result, metadata, raw_text)
    return artifact, result


def build_client(args):
    if args.fixture:
        return FakeModelClient.from_path(args.fixture)
    if args.live:
        return OpenAICompatibleModelClient(model=args.model)
    return HeuristicModelClient()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Raw requirements .md or .txt")
    parser.add_argument("--output", required=True, help="Run output directory")
    parser.add_argument("--fixture", help="Offline fixture model response JSON/YAML")
    parser.add_argument("--clarifications", help="Optional clarifications YAML/JSON")
    parser.add_argument("--model", help="Live model identifier")
    parser.add_argument("--live", action="store_true", help="Use OpenAI-compatible live provider")
    parser.add_argument("--validate-only", action="store_true", help="Do not attempt schema repair")
    args = parser.parse_args(argv)
    artifact, result = compile_requirements(
        args.input,
        args.output,
        client=build_client(args),
        clarifications_path=args.clarifications,
        live=args.live,
        model=args.model,
        validate_only=args.validate_only,
    )
    print("Requirement Compiler V1: %s" % result["status"])
    print("customer-requirements.yaml: %s" % (Path(args.output) / "p1" / "customer-requirements.yaml"))
    print("nextPhaseAllowed: %s" % result["nextPhaseAllowed"])
    return 0 if result["status"] == "PASS" else 2 if result["status"] == "MANUAL_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
