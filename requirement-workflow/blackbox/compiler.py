#!/usr/bin/env python3
"""Compile raw requirements into a frozen Black-Box Acceptance Plan."""

import argparse
import json
import re
import sys
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parent
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import data_hash, file_hash, freeze_manifest
from models import ACCEPTANCE_PLAN_VERSION, Ambiguity, AcceptanceObligation, SourceProvenance, SourceRequirement, empty_summary, to_plain
from quality import validate_acceptance_plan
from traceability import build_coverage_matrix
from observability import observation_evidence
from semantic_compiler import METHOD, compile_semantics
from requirement_resolution import apply_resolutions, resolve_requirements


def stable_id(prefix, index):
    return "%s-%03d" % (prefix, index)


def short_hash(text):
    return data_hash({"text": text})[:16]


def clean_requirement_text(line):
    return re.sub(r"^\s*[-*+]\s+|^\s*\d+[\.)]\s+", "", line).strip()


def extract_source_requirements(input_path):
    path = Path(input_path)
    current_section = ""
    requirements = []
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            current_section = line.strip("# ").strip()
            continue
        text = clean_requirement_text(line)
        if not text:
            continue
        classification = "REQUIRED"
        for marker in ("OPTIONAL", "DOCUMENTARY"):
            if text.startswith("[" + marker + "] "):
                classification = marker
        req = SourceRequirement(
            requirementId=stable_id("REQ", len(requirements) + 1),
            text=text,
            classification=classification,
            provenance=SourceProvenance(
                sourceDocument=str(path),
                section=current_section,
                lineStart=line_number,
                lineEnd=line_number,
                textHash=short_hash(text),
            ),
        )
        requirements.append(req)
    return requirements



def compile_obligations(source_requirements, requirements_hash=None, output_dir=None, provider=None, return_accounting=False):
    sources = []
    for item in source_requirements:
        value = to_plain(item)
        value["text"] = item.resolvedText or item.text
        sources.append(value)
    result = compile_semantics(sources, requirements_hash, output_dir, provider)
    source_map = {item.requirementId: item for item in source_requirements}
    obligations = []
    for atom in result["obligations"]:
        observation = atom["observation"]
        refs = atom.get("sourceRequirementIds") or [atom["sourceRequirementId"]]
        quotes = atom.get("sourceQuotes") or {refs[0]: atom["sourceQuote"]}
        source = source_map[refs[0]]
        require_same_classification = {source_map[ref].classification for ref in refs}
        if len(require_same_classification) != 1:
            raise ValueError("One obligation cannot merge source classifications.")
        negative = observation["negativeCaseType"] != "NONE"
        obligations.append(AcceptanceObligation(
            obligationId=atom["obligationId"], sourceRequirementIds=refs,
            title=observation["trigger"][:90], actor=atom["actor"],
            preconditions=atom["preconditions"], action=observation["trigger"],
            expectedResult=observation["predicate"], evidenceRequirements=observation_evidence(observation),
            criticality=source.classification, negativeCase=negative,
            negativeCaseType=observation["negativeCaseType"] if negative else "",
            sideEffects=atom["sideEffects"], observableBehavior=observation, sourceQuote=quotes[refs[0]], sourceQuotes=quotes,
            semanticKey=atom["semanticKey"], resolutionIds=source.resolutionIds,
        ))
    ambiguities = [Ambiguity(
        ambiguityId=item["ambiguityId"], sourceRequirementId=item["sourceRequirementId"],
        issue=item["issue"], impact=item["impact"], sourceQuote=item["sourceQuote"],
        blocking=False,
    ) for item in result["ambiguities"]]
    if return_accounting:
        return obligations, ambiguities, result.get("sourceAccounting")
    return obligations, ambiguities


def build_summary(source_requirements, obligations, matrix, ambiguities):
    summary = empty_summary()
    source = [to_plain(item) for item in source_requirements]
    obs = [to_plain(item) for item in obligations]
    summary["sourceRequirementCount"] = len(source)
    summary["requiredSourceRequirementCount"] = len([item for item in source if item["classification"] == "REQUIRED"])
    summary["acceptanceObligationCount"] = len(obs)
    summary["negativeObligationCount"] = len([item for item in obs if item.get("negativeCase")])
    for key, evidence in [
        ("backendApiEvidenceCount", "BACKEND_API"),
        ("browserEvidenceCount", "BROWSER"),
        ("persistenceEvidenceCount", "PERSISTENCE"),
        ("authorizationEvidenceCount", "AUTHORIZATION"),
        ("visualEvidenceCount", "VISUAL"),
    ]:
        summary[key] = len([item for item in obs if evidence in item.get("evidenceRequirements", [])])
    summary["unaccountedRequiredRequirementCount"] = len(matrix.get("unaccountedRequiredRequirementIds") or [])
    summary["ambiguityCount"] = len(ambiguities)
    return summary


def compile_acceptance_plan(input_path, output_dir=None, provider=None, resolution_provider=None):
    input_path = Path(input_path)
    if input_path.suffix.lower() not in {".md", ".txt"}:
        raise ValueError("Black-Box Stage 1 supports Markdown and plain-text requirements only.")
    source_hash = file_hash(input_path)
    raw_requirements = extract_source_requirements(input_path)
    raw_plain = [to_plain(item) for item in raw_requirements]
    resolution = resolve_requirements(raw_plain, source_hash, output_dir, resolution_provider)
    resolved = {item["requirementId"]: item for item in resolution["requirements"]}
    source_requirements = [SourceRequirement(
        requirementId=item.requirementId, text=item.text, classification=item.classification,
        provenance=item.provenance, resolvedText=resolved[item.requirementId]["resolvedText"],
        resolutionIds=resolved[item.requirementId]["resolutionIds"],
    ) for item in raw_requirements]
    obligations, ambiguities, source_accounting = compile_obligations(source_requirements, resolution["resolvedRequirementsHash"], output_dir, provider, return_accounting=True)
    if source_hash != file_hash(input_path):
        raise ValueError("Requirements mutated during semantic compilation.")
    source_plain = [to_plain(item) for item in source_requirements]
    obligation_plain = [to_plain(item) for item in obligations]
    ambiguity_plain = [to_plain(item) for item in ambiguities]
    matrix = build_coverage_matrix(source_plain, obligation_plain, source_accounting)
    plan = {
        "schemaVersion": 1,
        "acceptancePlanVersion": ACCEPTANCE_PLAN_VERSION,
        "principle": "OBSERVABLE_BEHAVIOR",
        "compilationMethod": METHOD,
        "source": {
            "inputPath": str(input_path),
            "requirementsHash": file_hash(input_path),
            "resolvedRequirementsHash": resolution["resolvedRequirementsHash"],
            "requirementsResolutionHash": resolution["requirementsResolutionHash"],
        },
        "sourceRequirements": source_plain,
        "requirementsResolution": resolution,
        "acceptanceObligations": obligation_plain,
        "ambiguities": ambiguity_plain,
        "coverageSummary": build_summary(source_requirements, obligations, matrix, ambiguity_plain),
    }
    if source_accounting is not None:
        plan["sourceAccounting"] = source_accounting
    validation = validate_acceptance_plan(plan)
    plan["status"] = validation["status"]
    plan["qualityGate"] = {
        "status": validation["status"],
        "findings": validation["findings"],
        "unaccountedRequiredRequirements": matrix.get("unaccountedRequiredRequirementIds") or [],
    }
    return plan, matrix


def write_human_plan(path, plan, matrix):
    lines = [
        "# Black-Box Acceptance Plan",
        "",
        "Status: `%s`" % plan.get("status"),
        "",
        "## Coverage Summary",
        "",
    ]
    for key, value in plan.get("coverageSummary", {}).items():
        lines.append("- `%s`: %s" % (key, value))
    lines.extend(["", "## Requirement Coverage", ""])
    obligations = {item["obligationId"]: item for item in plan.get("acceptanceObligations") or []}
    for req in plan.get("sourceRequirements") or []:
        lines.append("### %s" % req["requirementId"])
        lines.append("")
        lines.append(req["text"])
        if req.get("resolvedText") and req["resolvedText"] != req["text"]:
            lines.append("\nResolved: " + req["resolvedText"])
        lines.append("")
        refs = matrix.get("sourceToObligations", {}).get(req["requirementId"], [])
        if not refs:
            lines.append("- No acceptance obligation mapped.")
        for ref in refs:
            obligation = obligations[ref["obligationId"]]
            lines.append("- `%s`: %s" % (obligation["obligationId"], obligation["title"]))
            lines.append("  Expected: %s" % obligation["expectedResult"])
            lines.append("  Evidence: %s" % ", ".join(obligation["evidenceRequirements"]))
        lines.append("")
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def write_outputs(input_path, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    plan, matrix = compile_acceptance_plan(input_path, output_dir=output_dir)
    plan_path = output_dir / "black-box-acceptance-plan-v1.json"
    matrix_path = output_dir / "requirement-coverage-matrix.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    matrix_path.write_text(json.dumps(matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    resolution_path = output_dir / "requirements-resolution.json"
    resolution_path.write_text(json.dumps({
        "schemaVersion": 1, "rawRequirementsHash": plan["source"]["requirementsHash"],
        "resolutions": plan["requirementsResolution"]["resolutions"],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "resolved-requirements.json").write_text(json.dumps(plan["requirementsResolution"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_human_plan(output_dir / "black-box-acceptance-plan-v1.md", plan, matrix)
    manifest = freeze_manifest(plan["source"]["requirementsHash"], plan, matrix, plan["status"])
    manifest_path = output_dir / "acceptance-plan-freeze-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return plan, matrix, manifest, plan_path, manifest_path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Raw requirements .md or .txt")
    parser.add_argument("--output", required=True, help="Output directory for Stage 1 artifacts")
    args = parser.parse_args(argv)
    try:
        plan, _matrix, manifest, plan_path, _manifest_path = write_outputs(args.input, args.output)
    except Exception as exc:
        print("Black-Box Stage 1: FAIL")
        print(str(exc))
        return 1
    summary = plan.get("coverageSummary") or {}
    print("Black-Box Stage 1: %s" % plan.get("status"))
    print("source requirements: %s" % summary.get("sourceRequirementCount"))
    print("acceptance obligations: %s" % summary.get("acceptanceObligationCount"))
    print("unaccounted required requirements: %s" % summary.get("unaccountedRequiredRequirementCount"))
    print("ambiguities: %s" % summary.get("ambiguityCount"))
    print("plan: %s" % plan_path)
    print("plan hash: %s" % manifest.get("acceptancePlanHash"))
    return 0 if plan.get("status") == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
