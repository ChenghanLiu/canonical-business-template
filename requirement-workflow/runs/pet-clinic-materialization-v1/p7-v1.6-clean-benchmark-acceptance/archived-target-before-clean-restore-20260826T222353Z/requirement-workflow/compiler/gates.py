"""P1 schema and semantic gate evaluation."""

import importlib.util
from pathlib import Path

from normalizer import find_implementation_leaks
from yaml_io import write_yaml


def repo_root():
    return Path(__file__).resolve().parents[2]


def load_workflow_validator(root=None):
    root = Path(root or repo_root())
    tool = root / "requirement-workflow" / "tools" / "validate_workflow_artifacts.py"
    spec = importlib.util.spec_from_file_location("validate_workflow_artifacts", str(tool))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_schema(artifact, output_dir, root=None):
    root = Path(root or repo_root())
    temp = Path(output_dir) / "customer-requirements.yaml"
    write_yaml(temp, artifact)
    validator = load_workflow_validator(root)
    return validator.validate_artifact(root, temp)


def evaluate_semantic_gate(artifact, schema_findings):
    findings = []
    for item in schema_findings:
        findings.append({"code": item["code"], "severity": item["severity"], "message": item["message"]})
    leaks = find_implementation_leaks(artifact)
    for leak in leaks:
        findings.append({"code": "IMPLEMENTATION_LEAK", "severity": "BLOCKING", "message": "P1 artifact contains forbidden implementation/product-planning vocabulary: %s" % leak})
    for conflict in artifact.get("conflicts", []):
        findings.append({"code": "REQUIREMENT_CONFLICT", "severity": conflict.get("severity", "HUMAN_REQUIRED"), "message": conflict.get("statementA") or conflict.get("summary") or "Requirement conflict recorded"})
    for item in artifact.get("unresolvedItems", []):
        severity = item.get("severity", "HUMAN_REQUIRED")
        findings.append({"code": "REQUIREMENT_AMBIGUOUS", "severity": severity, "message": item.get("question") or item.get("summary") or "Requirement unresolved"})
    blocking = [f for f in findings if f["severity"] in {"BLOCKING", "HUMAN_REQUIRED"}]
    if any(f["code"].startswith("SCHEMA_") for f in blocking) or any(f["code"] == "IMPLEMENTATION_LEAK" for f in blocking):
        status = "FAIL"
    elif blocking:
        status = "MANUAL_REVIEW_REQUIRED"
    else:
        status = "PASS"
    return {
        "status": status,
        "findings": findings,
        "blockingCount": len(blocking),
        "nextPhaseAllowed": "P2" if status == "PASS" else None,
    }

