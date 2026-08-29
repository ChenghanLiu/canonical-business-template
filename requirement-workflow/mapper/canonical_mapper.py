#!/usr/bin/env python3
"""Canonical Mapper V1 CLI.

Consumes P1 `customer-requirements.yaml` and emits P2 mapping artifacts only.
This tool does not perform product planning, media acquisition, UI DNA choice,
customer code generation, or orchestration.
"""

import argparse
import os
from pathlib import Path

from mapping_validator import summarize, validate_schema_shape, validate_semantics
from models import MAPPER_VERSION, WORKFLOW_VERSION, FakeMappingModelClient, HeuristicMappingModelClient, OpenAICompatibleMappingModelClient, reconcile_artifacts
from prompt_builder import build_request
from yaml_io import read_structured, write_yaml


MAX_SCHEMA_REPAIR_ATTEMPTS = 2
MAX_SEMANTIC_REPAIR_ATTEMPTS = 1


ARTIFACT_FILES = {
    "canonicalMapping": "canonical-mapping.yaml",
    "roleCapabilityMatrix": "role-capability-matrix.yaml",
    "moduleSelection": "module-selection.yaml",
    "domainExtensionPlan": "domain-extension-plan.yaml",
    "canonicalEscapePlan": "canonical-escape-plan.yaml",
}


def run_mapper(input_path, output_dir, client=None, p1_result_path=None, decisions_path=None, live=False, model=None, root=None, validate_only=False):
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    customer_requirements = read_structured(input_path)
    p1_status = p1_status_from(customer_requirements, p1_result_path)
    if p1_status != "PASS":
        result = refusal_result(p1_status)
        output_dir.mkdir(parents=True, exist_ok=True)
        write_yaml(output_dir / "mapping-result.yaml", result)
        write_review_questions(output_dir, ["P1 status is %s; P2 requires P1 PASS before automatic mapping." % p1_status])
        return {}, result

    decisions = read_structured(decisions_path) if decisions_path else {}
    client = client or (OpenAICompatibleMappingModelClient(model=model) if live else HeuristicMappingModelClient())
    request = build_request(customer_requirements, input_path, decisions=decisions, root=root)
    repair_attempts = 0
    semantic_repairs = 0
    model_output = client.map(request)

    while True:
        artifacts = reconcile_artifacts(customer_requirements, normalize_model_output(model_output), request["modules"])
        findings = validate_schema_shape(artifacts, root=root)
        if findings and repair_attempts < MAX_SCHEMA_REPAIR_ATTEMPTS and not validate_only:
            repair_attempts += 1
            model_output = client.repair(request, model_output, findings)
            continue
        semantic_findings = [] if findings else validate_semantics(customer_requirements, artifacts, root=root)
        repairable = only_repairable_semantic(semantic_findings)
        if semantic_findings and repairable and semantic_repairs < MAX_SEMANTIC_REPAIR_ATTEMPTS and not validate_only:
            semantic_repairs += 1
            repair_attempts += 1
            model_output = client.repair(request, model_output, semantic_findings)
            continue
        findings.extend(semantic_findings)
        break

    result = summarize(customer_requirements, artifacts, findings, repair_attempts)
    write_artifacts(output_dir, artifacts, result, input_path, client, model, decisions)
    if result["status"] != "PASS":
        write_review_questions(output_dir, questions_for(result))
    return artifacts, result


def p1_status_from(customer_requirements, p1_result_path):
    if p1_result_path:
        return read_structured(p1_result_path).get("status", "UNKNOWN")
    if "status" in customer_requirements:
        return customer_requirements.get("status")
    if customer_requirements.get("conflicts") or customer_requirements.get("unresolvedItems"):
        return "MANUAL_REVIEW_REQUIRED"
    return "PASS"


def refusal_result(p1_status):
    return {
        "schemaVersion": 1,
        "status": "FAIL",
        "schemaValidation": "NOT_RUN",
        "coverage": {"requiredCount": 0, "mappedCount": 0, "ratio": 0},
        "directReuseCount": 0,
        "configurationRelabelCount": 0,
        "domainExtensionCount": 0,
        "escapeCount": 0,
        "blockingEscapeCount": 0,
        "conflictCount": 0,
        "repairAttempts": 0,
        "fit": "LOW_FIT",
        "nextPhaseAllowed": None,
        "findings": [{"code": "P1_NOT_PASS", "severity": "BLOCKING", "message": "P2 requires P1 PASS; found %s" % p1_status}],
    }


def normalize_model_output(model_output):
    if not isinstance(model_output, dict):
        return {}
    if "canonicalMapping" in model_output:
        return {
            "canonicalMapping": model_output.get("canonicalMapping", {}),
            "roleCapabilityMatrix": model_output.get("roleCapabilityMatrix", {}),
            "moduleSelection": model_output.get("moduleSelection", {}),
            "domainExtensionPlan": model_output.get("domainExtensionPlan", {}),
            "canonicalEscapePlan": model_output.get("canonicalEscapePlan", {}),
        }
    return {
        "canonicalMapping": model_output.get("canonical-mapping", model_output.get("canonical_mapping", {})),
        "roleCapabilityMatrix": model_output.get("role-capability-matrix", model_output.get("role_capability_matrix", {})),
        "moduleSelection": model_output.get("module-selection", model_output.get("module_selection", {})),
        "domainExtensionPlan": model_output.get("domain-extension-plan", model_output.get("domain_extension_plan", {})),
        "canonicalEscapePlan": model_output.get("canonical-escape-plan", model_output.get("canonical_escape_plan", {})),
    }


def only_repairable_semantic(findings):
    if not findings:
        return False
    repairable_codes = {"UNMAPPED_REQUIREMENT", "MODULE_SELECTION_INCOMPLETE"}
    return all(item["code"] in repairable_codes for item in findings)


def write_artifacts(output_dir, artifacts, result, input_path, client, model, decisions):
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, filename in ARTIFACT_FILES.items():
        write_yaml(output_dir / filename, artifacts.get(key, {}))
    write_yaml(output_dir / "requirement-traceability.yaml", artifacts.get("canonicalMapping", {}).get("traceabilityContract", {}))
    metadata = {
        "workflowVersion": WORKFLOW_VERSION,
        "mapperVersion": MAPPER_VERSION,
        "inputPath": str(input_path),
        "modelClient": client.name,
        "modelIdentifier": model or os.environ.get("CANONICAL_MAPPER_MODEL") if client.name == "openai-compatible" else client.name,
        "repairAttempts": result["repairAttempts"],
        "decisionsApplied": bool(decisions),
    }
    write_yaml(output_dir / "mapping-result.yaml", result)
    write_yaml(output_dir / "metadata.yaml", metadata)
    write_summary(output_dir, result)


def write_summary(output_dir, result):
    lines = [
        "# Canonical Mapper V1 Summary",
        "",
        "- status: `%s`" % result["status"],
        "- fit: `%s`" % result["fit"],
        "- coverage: `%s/%s`" % (result["coverage"]["mappedCount"], result["coverage"]["requiredCount"]),
        "- nextPhaseAllowed: `%s`" % result["nextPhaseAllowed"],
    ]
    (output_dir / "mapping-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def questions_for(result):
    questions = []
    for item in result.get("findings", []):
        if item["code"] == "CANONICAL_ESCAPE_REQUIRED" or "ESCAPE" in item["code"]:
            questions.append("Resolve escape: %s" % item["message"])
        elif item["severity"] in {"BLOCKING", "HUMAN_REQUIRED"}:
            questions.append("Resolve mapping blocker: %s" % item["message"])
    return questions or ["Review P2 mapping result before proceeding to P3."]


def write_review_questions(output_dir, questions):
    output_dir.mkdir(parents=True, exist_ok=True)
    lines = ["# Mapping Review Questions", ""]
    for index, question in enumerate(questions, start=1):
        lines.append("%d. %s" % (index, question))
    (output_dir / "mapping-review-questions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_client(args):
    if args.fixture:
        return FakeMappingModelClient.from_path(args.fixture)
    if args.live:
        return OpenAICompatibleMappingModelClient(model=args.model)
    return HeuristicMappingModelClient()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="P1 customer-requirements.yaml")
    parser.add_argument("--output", required=True, help="P2 output directory")
    parser.add_argument("--fixture", help="Offline fixture model response JSON/YAML")
    parser.add_argument("--p1-result", help="Optional P1 requirement-result.yaml")
    parser.add_argument("--decisions", help="Optional mapping-decisions.yaml")
    parser.add_argument("--model", help="Live model identifier")
    parser.add_argument("--live", action="store_true", help="Use OpenAI-compatible live provider")
    parser.add_argument("--validate-only", action="store_true", help="Do not attempt repair")
    args = parser.parse_args(argv)
    _, result = run_mapper(
        args.input,
        args.output,
        client=build_client(args),
        p1_result_path=args.p1_result,
        decisions_path=args.decisions,
        live=args.live,
        model=args.model,
        validate_only=args.validate_only,
    )
    print("Canonical Mapper V1: %s" % result["status"])
    print("mapping-result.yaml: %s" % (Path(args.output) / "mapping-result.yaml"))
    print("nextPhaseAllowed: %s" % result["nextPhaseAllowed"])
    return 0 if result["status"] == "PASS" else 2 if result["status"] == "MANUAL_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
