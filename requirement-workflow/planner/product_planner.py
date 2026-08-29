#!/usr/bin/env python3
"""Canonical Product Planner V1.1 CLI.

Consumes P1/P2 PASS artifacts and emits P3 planning artifacts only.
No media acquisition, customer code generation, P4 executor, or orchestration.
"""

import argparse
import os
from pathlib import Path

from models import PLANNER_VERSION, WORKFLOW_VERSION, FakePlanningModelClient, HeuristicPlanningModelClient, OpenAICompatiblePlanningModelClient, reconcile_artifacts
from planning_validator import summarize, validate_schema_shape, validate_semantics
from prompt_builder import build_request
from yaml_io import read_structured, write_yaml


MAX_REPAIR_ATTEMPTS = 2


def run_planner(requirements_path, mapping_path, role_matrix_path, modules_path, extensions_path, output_dir, client=None, mapping_result_path=None, escape_plan_path=None, decisions_path=None, live=False, model=None, root=None, validate_only=False):
    inputs = {
        "requirements": read_structured(requirements_path),
        "mapping": read_structured(mapping_path),
        "roleMatrix": read_structured(role_matrix_path),
        "modules": read_structured(modules_path),
        "extensions": read_structured(extensions_path),
        "escapePlan": read_structured(escape_plan_path) if escape_plan_path else {},
    }
    p2_status = read_structured(mapping_result_path).get("status") if mapping_result_path else "PASS"
    output_dir = Path(output_dir)
    if p2_status != "PASS":
        result = refusal_result(p2_status)
        output_dir.mkdir(parents=True, exist_ok=True)
        write_yaml(output_dir / "planning-result.yaml", result)
        write_review_questions(output_dir, ["P2 status is %s; P3 requires P2 PASS before automatic planning." % p2_status])
        return {}, result
    decisions = read_structured(decisions_path) if decisions_path else {}
    client = client or (OpenAICompatiblePlanningModelClient(model=model) if live else HeuristicPlanningModelClient())
    request = build_request(inputs, decisions=decisions, root=root)
    repair_attempts = 0
    model_output = client.plan(request)
    while True:
        artifacts = normalize_model_output(model_output)
        artifacts = reconcile_artifacts(inputs, artifacts)
        findings = validate_schema_shape(artifacts)
        if not findings:
            findings.extend(validate_semantics(inputs, artifacts))
        if findings and repair_attempts < MAX_REPAIR_ATTEMPTS and repairable(findings) and not validate_only:
            repair_attempts += 1
            model_output = client.repair(request, model_output, findings)
            continue
        break
    result = summarize(artifacts, findings, repair_attempts)
    write_artifacts(output_dir, artifacts, result, client, model, decisions)
    if result["status"] != "PASS":
        write_review_questions(output_dir, questions_for(result))
    return artifacts, result


def refusal_result(p2_status):
    return {"schemaVersion": 1, "status": "FAIL", "schemaValidation": "NOT_RUN", "crossArtifactValidation": "NOT_RUN", "locale": None, "uiDnaValid": False, "roleLandingValid": False, "deadSurfacePlanCount": 0, "mediaOpportunityCount": 0, "requiredMediaCount": 0, "generatedMediaPlannedCount": 0, "executiveAnalyticsSatisfied": False, "lowVisualVariationRisk": True, "repairAttempts": 0, "reviewQuestionCount": 1, "nextPhaseAllowed": None, "findings": [{"code": "P2_NOT_PASS", "severity": "BLOCKING", "message": "P3 requires P2 PASS; found %s" % p2_status}]}


def normalize_model_output(model_output):
    if not isinstance(model_output, dict):
        return {}
    return {
        "productPlan": model_output.get("productPlan", model_output.get("product-plan", model_output.get("product_plan", {}))),
        "customerBuildSpec": model_output.get("customerBuildSpec", model_output.get("customer-build-spec", model_output.get("customer_build_spec", {}))),
    }


def repairable(findings):
    allowed = {"PRODUCT_PLAN_SCHEMA_INVALID", "BUILD_SPEC_INCOMPLETE", "UI_DNA_INVALID", "MEDIA_PLAN_INSUFFICIENT"}
    return all(item["code"] in allowed for item in findings)


def write_artifacts(output_dir, artifacts, result, client, model, decisions):
    output_dir.mkdir(parents=True, exist_ok=True)
    write_yaml(output_dir / "product-plan.yaml", artifacts.get("productPlan", {}))
    write_yaml(output_dir / "customer-build-spec.yaml", artifacts.get("customerBuildSpec", {}))
    write_yaml(output_dir / "requirement-traceability.yaml", artifacts.get("customerBuildSpec", {}).get("traceabilityContract", {}))
    write_yaml(output_dir / "implementation-obligations.yaml", {"schemaVersion": 1, "obligations": artifacts.get("customerBuildSpec", {}).get("implementationObligations", [])})
    write_yaml(output_dir / "planning-result.yaml", result)
    write_yaml(output_dir / "metadata.yaml", {"workflowVersion": WORKFLOW_VERSION, "plannerVersion": PLANNER_VERSION, "modelClient": client.name, "modelIdentifier": model or os.environ.get("CANONICAL_PRODUCT_PLANNER_MODEL") if client.name == "openai-compatible" else client.name, "repairAttempts": result["repairAttempts"], "decisionsApplied": bool(decisions)})
    (output_dir / "planning-summary.md").write_text("# Product Planner V1.1 Summary\n\n- status: `%s`\n- locale: `%s`\n- nextPhaseAllowed: `%s`\n" % (result["status"], result["locale"], result["nextPhaseAllowed"]), encoding="utf-8")


def questions_for(result):
    return ["Resolve planning blocker: %s" % item["message"] for item in result.get("findings", []) if item["severity"] in {"BLOCKING", "HUMAN_REQUIRED"}] or ["Review product planning before P4."]


def write_review_questions(output_dir, questions):
    lines = ["# Planning Review Questions", ""]
    for index, question in enumerate(questions, 1):
        lines.append("%d. %s" % (index, question))
    (Path(output_dir) / "planning-review-questions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_client(args):
    if args.fixture:
        return FakePlanningModelClient.from_path(args.fixture)
    if args.live:
        return OpenAICompatiblePlanningModelClient(model=args.model)
    return HeuristicPlanningModelClient()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--mapping", required=True)
    parser.add_argument("--role-matrix", required=True)
    parser.add_argument("--modules", required=True)
    parser.add_argument("--extensions", required=True)
    parser.add_argument("--escape-plan")
    parser.add_argument("--mapping-result")
    parser.add_argument("--output", required=True)
    parser.add_argument("--fixture")
    parser.add_argument("--decisions")
    parser.add_argument("--model")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args(argv)
    _, result = run_planner(args.requirements, args.mapping, args.role_matrix, args.modules, args.extensions, args.output, client=build_client(args), mapping_result_path=args.mapping_result, escape_plan_path=args.escape_plan, decisions_path=args.decisions, live=args.live, model=args.model, validate_only=args.validate_only)
    print("Canonical Product Planner V1.1: %s" % result["status"])
    print("planning-result.yaml: %s" % (Path(args.output) / "planning-result.yaml"))
    print("nextPhaseAllowed: %s" % result["nextPhaseAllowed"])
    return 0 if result["status"] == "PASS" else 2 if result["status"] == "MANUAL_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
