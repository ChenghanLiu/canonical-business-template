#!/usr/bin/env python3
"""Semantic Blueprint Agent V1 CLI.

Compiles raw requirements into Business Blueprint V1, validates it, and emits a
P4 compatibility adapter artifact. It does not run P4-P8.
"""

import argparse
import os
from pathlib import Path

from adapter import adapt_blueprint_to_p4
from adapter import BLUEPRINT_P4_ADAPTER_VERSION
from catalog import build_catalog
from models import BLUEPRINT_AGENT_VERSION, BLUEPRINT_SCHEMA_VERSION, FakeBlueprintModelClient, HeuristicBlueprintModelClient, OpenAICompatibleBlueprintModelClient, WORKFLOW_VERSION
from prompt_builder import PROMPT_VERSION, build_request
from validator import validate_blueprint
from yaml_io import read_text, write_json, write_yaml


MAX_BLUEPRINT_REPAIR_ATTEMPTS = 2
FRONTEND_MODES = {"LEGACY_FRONTEND", "SEMANTIC_BLUEPRINT_V1"}


def run_semantic_blueprint(input_path, output_dir, client=None, live=False, model=None, root=None, mode="SEMANTIC_BLUEPRINT_V1", validate_only=False, extra_catalog_entries=None):
    if mode not in FRONTEND_MODES:
        raise ValueError("Unknown frontend mode %s" % mode)
    if mode == "LEGACY_FRONTEND":
        raise ValueError("Semantic Blueprint Agent does not execute legacy P1/P2/P3; use the existing legacy CLIs.")
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    raw_text = read_text(input_path)
    root = Path(root or Path(__file__).resolve().parents[2])
    catalog = build_catalog(root=root, extra_entries=extra_catalog_entries)
    client = client or (OpenAICompatibleBlueprintModelClient(model=model) if live else HeuristicBlueprintModelClient())
    request = build_request(raw_text, input_path, catalog, root=root)
    repair_attempts = 0
    blueprint = client.generate(request)
    while True:
        validation = validate_blueprint(blueprint, catalog)
        if validation["status"] == "PASS" or validate_only or repair_attempts >= MAX_BLUEPRINT_REPAIR_ATTEMPTS:
            break
        repair_attempts += 1
        request = build_request(raw_text, input_path, catalog, root=root, correction_findings=validation.get("findings", []))
        blueprint = client.repair(request, blueprint, validation.get("findings", []))
    validation["repairAttempts"] = repair_attempts
    adapter_artifacts = adapt_blueprint_to_p4(blueprint, catalog, validation) if validation["status"] == "PASS" else {}
    metadata = metadata_for(input_path, client, model, request, validation)
    write_run(output_dir, input_path, raw_text, blueprint, validation, catalog, adapter_artifacts, metadata)
    return blueprint, validation, adapter_artifacts


def metadata_for(input_path, client, model, request, validation):
    return {
        "workflowVersion": WORKFLOW_VERSION,
        "semanticBlueprintAgentVersion": BLUEPRINT_AGENT_VERSION,
        "blueprintSchemaVersion": BLUEPRINT_SCHEMA_VERSION,
        "blueprintValidatorVersion": validation.get("blueprintValidatorVersion"),
        "blueprintP4AdapterVersion": BLUEPRINT_P4_ADAPTER_VERSION,
        "templateCatalogFormatVersion": request.get("catalog", {}).get("catalogFormatVersion"),
        "promptVersion": PROMPT_VERSION,
        "inputPath": str(input_path),
        "modelClient": client.name,
        "modelIdentifier": model or os.environ.get("SEMANTIC_BLUEPRINT_MODEL") if client.name == "openai-compatible" else client.name,
        "promptComposition": request.get("promptComposition", {}),
        "hiddenReasoningPersisted": False,
        "validationStatus": validation.get("status"),
        "repairAttempts": validation.get("repairAttempts", 0),
        "frontendMode": "SEMANTIC_BLUEPRINT_V1",
        "legacyFrontendDefaultChanged": False,
    }


def write_run(output_dir, input_path, raw_text, blueprint, validation, catalog, adapter_artifacts, metadata):
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "raw-requirements-reference.txt").write_text(str(input_path) + "\n", encoding="utf-8")
    (output_dir / "raw-requirements-copy.md").write_text(raw_text, encoding="utf-8")
    write_json(output_dir / "business-blueprint.json", blueprint)
    write_yaml(output_dir / "business-blueprint.yaml", blueprint)
    write_json(output_dir / "blueprint-validation-result.json", validation)
    write_yaml(output_dir / "blueprint-validation-result.yaml", validation)
    write_json(output_dir / "template-catalog-snapshot.json", catalog)
    write_yaml(output_dir / "template-catalog-snapshot.yaml", catalog)
    for key, filename in {
        "adapterResult": "adapter-result.yaml",
        "customerBuildSpec": "customer-build-spec.yaml",
        "productPlan": "product-plan.yaml",
        "moduleSelection": "module-selection.yaml",
        "roleCapabilityMatrix": "role-capability-matrix.yaml",
        "canonicalMapping": "canonical-mapping.yaml",
        "domainExtensionPlan": "domain-extension-plan.yaml",
        "canonicalEscapePlan": "canonical-escape-plan.yaml",
    }.items():
        if key in adapter_artifacts:
            write_yaml(output_dir / filename, adapter_artifacts[key])
            write_json(output_dir / filename.replace(".yaml", ".json"), adapter_artifacts[key])
    write_yaml(output_dir / "metadata.yaml", metadata)
    write_json(output_dir / "metadata.json", metadata)
    write_summary(output_dir, validation, blueprint)


def write_summary(output_dir, validation, blueprint):
    coverage = validation.get("coverage", {})
    lines = [
        "# Semantic Blueprint V1 Summary",
        "",
        "- status: `%s`" % validation.get("status"),
        "- capabilities: `%s`" % len(blueprint.get("capabilities", [])),
        "- major sections: `%s/%s`" % (coverage.get("majorRawSectionsAccounted"), coverage.get("majorRawSectionsTotal")),
        "- atomic details orphaned: `%s`" % coverage.get("atomicDetailsOrphaned"),
        "- nextPhaseAllowed: `%s`" % validation.get("nextPhaseAllowed"),
    ]
    (output_dir / "semantic-blueprint-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_client(args):
    if args.fixture:
        return FakeBlueprintModelClient.from_path(args.fixture)
    if args.live:
        return OpenAICompatibleBlueprintModelClient(model=args.model)
    return HeuristicBlueprintModelClient()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Raw requirements .md/.txt")
    parser.add_argument("--output", required=True, help="Semantic Blueprint output directory")
    parser.add_argument("--fixture", help="Offline fixture model response JSON/YAML")
    parser.add_argument("--model", help="Live model identifier")
    parser.add_argument("--live", action="store_true", help="Use OpenAI-compatible live provider")
    parser.add_argument("--mode", default="SEMANTIC_BLUEPRINT_V1", choices=sorted(FRONTEND_MODES), help="Explicit frontend mode")
    parser.add_argument("--validate-only", action="store_true", help="Do not attempt Blueprint repair")
    args = parser.parse_args(argv)
    _, validation, _ = run_semantic_blueprint(
        args.input,
        args.output,
        client=build_client(args),
        live=args.live,
        model=args.model,
        mode=args.mode,
        validate_only=args.validate_only,
    )
    print("Semantic Blueprint V1: %s" % validation["status"])
    print("business-blueprint.yaml: %s" % (Path(args.output) / "business-blueprint.yaml"))
    print("nextPhaseAllowed: %s" % validation["nextPhaseAllowed"])
    return 0 if validation["status"] == "PASS" else 2 if validation["status"] == "REPAIR_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
