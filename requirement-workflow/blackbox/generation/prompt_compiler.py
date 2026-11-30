#!/usr/bin/env python3
"""Compile frozen Stage-1 inputs into a self-contained generation prompt."""

import argparse
import json
import sys
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import data_hash, file_hash
from acceptance_hooks import assign_hooks, GENERATION_RULES
from generation.ui_brief import generate_ui_design_brief, write_ui_brief
from generation.contract import contract_identity, contract_prompt
from workspace_config import CUSTOMER_ROOT, FORBIDDEN_DESKTOP_REPO


PROMPT_COMPILER_VERSION = "black-box-generation-prompt-compiler-v1"
MASTER_PROMPT_VERSION = "master-generation-prompt-v1"
ENGINEERING_STANDARDS_VERSION = "engineering-standards-v1"
UI_QUALITY_CONTRACT_VERSION = "ui-quality-contract-v1"
GENERATION_DISCIPLINE_VERSION = "generation-discipline-v1"
CUSTOMER_COMPLETENESS_VERSION = "customer-completeness-rules-v1"
SECURITY_WORKSPACE_VERSION = "security-workspace-rules-v1"

PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"
COMPILED_HASH_PLACEHOLDER = "{{COMPILED_GENERATION_PROMPT_HASH}}"
PROMPT_MODULES = [
    ("Master Generation Prompt", MASTER_PROMPT_VERSION, PROMPTS_DIR / "master-generation-prompt-v1.md"),
    ("Engineering Standards", ENGINEERING_STANDARDS_VERSION, PROMPTS_DIR / "engineering-standards-v1.md"),
    ("Generation Discipline", GENERATION_DISCIPLINE_VERSION, PROMPTS_DIR / "generation-discipline-v1.md"),
    ("Canonical UI Quality Contract", UI_QUALITY_CONTRACT_VERSION, PROMPTS_DIR / "ui-quality-contract-v1.md"),
    ("Customer Completeness Rules", CUSTOMER_COMPLETENESS_VERSION, PROMPTS_DIR / "customer-completeness-rules-v1.md"),
    ("Security And Workspace Rules", SECURITY_WORKSPACE_VERSION, PROMPTS_DIR / "security-workspace-rules-v1.md"),
]

REQUIRED_SECTION_TITLES = [
    "Mission / Customer System Objective",
    "Raw Requirements",
    "Resolved Requirements Revision",
    "Frozen Acceptance Obligations",
    "Stable Acceptance Hooks",
    "Requirement Coverage Matrix",
    "Engineering Standards",
    "Generation Discipline",
    "Canonical UI Quality Contract",
    "Project UI Design Brief",
    "Security / Workspace Constraints",
    "Technical / Runtime Constraints",
    "Canonical Application Generation Contract",
    "Completion Checklist",
    "Structured Generation Result Instructions",
]


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def stable_json(data):
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)


def require_file(path, label):
    path = Path(path)
    if not path.exists():
        raise ValueError("%s is required: %s" % (label, path))
    if not path.read_text(encoding="utf-8").strip():
        raise ValueError("%s is empty: %s" % (label, path))
    return path


def load_prompt_modules():
    modules = []
    for title, version, path in PROMPT_MODULES:
        require_file(path, title)
        modules.append({"title": title, "version": version, "path": str(path), "content": path.read_text(encoding="utf-8"), "hash": file_hash(path)})
    return modules


def prompt_source_hash(modules):
    return data_hash([{key: module[key] for key in ("title", "version", "hash")} for module in modules])


def validate_required_inputs(raw_requirements, acceptance_plan, coverage_matrix, modules):
    if not str(raw_requirements).strip():
        raise ValueError("Raw requirements are required.")
    if not acceptance_plan or not acceptance_plan.get("acceptanceObligations"):
        raise ValueError("Frozen Acceptance Plan with obligations is required.")
    if not coverage_matrix or not coverage_matrix.get("sourceToObligations"):
        raise ValueError("Requirement Coverage Matrix is required.")
    titles = {module["title"] for module in modules}
    for required in ["Master Generation Prompt", "Engineering Standards", "Generation Discipline", "Canonical UI Quality Contract"]:
        if required not in titles:
            raise ValueError("%s module is required." % required)


def build_compiled_prompt(raw_requirements, acceptance_plan, coverage_matrix, ui_brief, technical_constraints=None, workspace_constraints=None):
    modules = load_prompt_modules()
    validate_required_inputs(raw_requirements, acceptance_plan, coverage_matrix, modules)
    module_by_title = {module["title"]: module for module in modules}
    versions = {
        "MasterPromptVersion": MASTER_PROMPT_VERSION,
        "EngineeringStandardsVersion": ENGINEERING_STANDARDS_VERSION,
        "UIQualityContractVersion": UI_QUALITY_CONTRACT_VERSION,
        "GenerationDisciplineVersion": GENERATION_DISCIPLINE_VERSION,
        "PromptCompilerVersion": PROMPT_COMPILER_VERSION,
        "GenerationContractVersion": contract_identity()["version"],
    }
    workspace_constraints = workspace_constraints or {
        "approvedCustomerRoot": str(CUSTOMER_ROOT),
        "customerWorkspace": "provided by Stage 2 executor",
        "canonicalGenerationResultPath": "provided by Stage 2 executor",
        "forbiddenPaths": [str(FORBIDDEN_DESKTOP_REPO)],
        "frameworkMutationAllowed": False,
        "frozenInputMutationAllowed": False,
    }
    technical_constraints = technical_constraints or {
        "preferredCodingAgent": "CODEX_CLI",
        "authentication": "CODEX_MANAGED_CHATGPT_AUTH",
        "openAiApiKeyRequired": False,
        "businessAcceptanceInStage2": False,
    }
    sections = [
        ("Mission / Customer System Objective", module_by_title["Master Generation Prompt"]["content"]),
        ("Raw Requirements", raw_requirements.strip()),
        ("Resolved Requirements Revision", stable_json(acceptance_plan.get("requirementsResolution") or {
            "status": "NO_MATERIAL_RESOLUTIONS", "requirements": acceptance_plan.get("sourceRequirements") or []
        })),
        ("Frozen Acceptance Obligations", stable_json(acceptance_plan)),
        ("Stable Acceptance Hooks", GENERATION_RULES + "\n" + stable_json({"contract": assign_hooks(acceptance_plan), "contractHash": data_hash(assign_hooks(acceptance_plan))})),
        ("Requirement Coverage Matrix", stable_json(coverage_matrix)),
        ("Engineering Standards", module_by_title["Engineering Standards"]["content"]),
        ("Generation Discipline", module_by_title["Generation Discipline"]["content"] + "\n\n" + module_by_title["Customer Completeness Rules"]["content"]),
        ("Canonical UI Quality Contract", module_by_title["Canonical UI Quality Contract"]["content"]),
        ("Project UI Design Brief", stable_json(ui_brief)),
        ("Security / Workspace Constraints", module_by_title["Security And Workspace Rules"]["content"] + "\n\n" + stable_json(workspace_constraints)),
        ("Technical / Runtime Constraints", stable_json(technical_constraints)),
        ("Canonical Application Generation Contract", contract_prompt()),
        ("Completion Checklist", completion_checklist()),
        ("Structured Generation Result Instructions", structured_result_instructions(workspace_constraints)),
    ]
    lines = [
        "# Compiled Customer Generation Prompt",
        "",
        "Architecture = REQUIREMENTS_DRIVEN_BLACK_BOX_AGENTIC_V1",
        "Generation Strategy = HEAVY_GUIDANCE_BLACK_BOX_VALIDATION",
        "Primary Validation Principle = OBSERVABLE_BEHAVIOR",
        "",
        "## Prompt Versions",
        "",
    ]
    for key in sorted(versions):
        lines.append("- `%s`: `%s`" % (key, versions[key]))
    lines.extend(["", "## Compiled Prompt Identity", "", "`compiledGenerationPromptHash`: `%s`" % COMPILED_HASH_PLACEHOLDER])
    for title, content in sections:
        lines.extend(["", "## %s" % title, "", content.strip()])
    return "\n".join(lines).rstrip() + "\n", modules, versions


def completion_checklist():
    return "\n".join(
        [
            "- All required frozen acceptance obligations are implemented.",
            "- All required workflows have real frontend/backend behavior where applicable.",
            "- Backend build/tests pass when a backend exists.",
            "- Frontend build/tests pass when a frontend exists.",
            "- Frontend reaches backend in normal runtime configuration.",
            "- Persistence exists for stateful customer workflows.",
            "- Authentication and authorization exist where required.",
            "- Loading, empty, error, disabled, unauthorized, and responsive states exist.",
            "- No required workflow is mock-only or frontend-only.",
            "- No obvious TODOs, placeholders, fake controls, or fake success messages remain.",
            "- Runtime startup configuration exists.",
            "- Useful coherent demo content has deterministic/idempotent native bootstrap and documented reset/demo users where applicable.",
            "- External images, if useful, follow the real-web-only provenance/localization contract; no AI imagery, fake URLs or remote-only required assets.",
        ]
    )


def structured_result_instructions(workspace_constraints):
    result_path = workspace_constraints.get("canonicalGenerationResultPath", "customer workspace generation-result.json")
    customer_workspace = workspace_constraints.get("customerWorkspace", "customer workspace")
    return "\n".join(
        [
            "The canonical filesystem result artifact is required.",
            "",
            "You MUST write the final structured generation result to this exact absolute path:",
            "",
            "`%s`" % result_path,
            "",
            "The customer workspace is:",
            "",
            "`%s`" % customer_workspace,
            "",
            "Write the result file only after implementation is complete, generated files are finalized, and your own local build/test/startup attempts have completed.",
            "",
            "The result file must be valid JSON only. Do not wrap it in Markdown. Do not print it only in stdout. Write the filesystem file before your final textual response.",
            "",
            "Use this JSON shape:",
            "",
            "```json",
            stable_json(
                {
                    "schemaVersion": 1,
                    "status": "GENERATED | FAILED",
                    "customerWorkspace": customer_workspace,
                    "compiledPromptHash": COMPILED_HASH_PLACEHOLDER,
                    "backendBuild": "PASS | FAIL | NOT_PRESENT",
                    "frontendBuild": "PASS | FAIL | NOT_PRESENT",
                    "customerTests": {"status": "PASS | FAIL | NOT_PRESENT", "count": 0},
                    "runtimeStartup": "PASS | FAIL | NOT_RUN",
                    "generatedFilesSummary": [],
                    "unresolvedGenerationIssues": [],
                    "notes": "",
                }
            ),
            "```",
            "",
            "If generation fails, still write this result file with `status` set to `FAILED` and describe the unresolved issues.",
            "",
            "Do not include canonical business acceptance claims such as requirement pass/fail or final acceptance.",
        ]
    )


def compiled_prompt_hash(prompt_text_with_placeholder):
    if COMPILED_HASH_PLACEHOLDER not in prompt_text_with_placeholder:
        raise ValueError("Compiled prompt hash placeholder is missing.")
    return data_hash({"compiledPromptCanonicalContent": prompt_text_with_placeholder})


def compile_generation_prompt(requirements_path, acceptance_plan_path, coverage_matrix_path, output_dir, technical_constraints=None, workspace_constraints=None):
    requirements_path = require_file(requirements_path, "Raw requirements")
    acceptance_plan_path = require_file(acceptance_plan_path, "Frozen Acceptance Plan")
    coverage_matrix_path = require_file(coverage_matrix_path, "Requirement Coverage Matrix")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_requirements = requirements_path.read_text(encoding="utf-8")
    acceptance_plan = read_json(acceptance_plan_path)
    coverage_matrix = read_json(coverage_matrix_path)
    ui_brief, ui_brief_path, human_ui_brief_path = write_ui_brief(output_dir, raw_requirements, acceptance_plan)
    prompt_text, modules, versions = build_compiled_prompt(raw_requirements, acceptance_plan, coverage_matrix, ui_brief, technical_constraints, workspace_constraints)
    prompt_hash = compiled_prompt_hash(prompt_text)
    prompt_text = prompt_text.replace(COMPILED_HASH_PLACEHOLDER, prompt_hash)
    prompt_path = output_dir / "compiled-generation-prompt.md"
    prompt_path.write_text(prompt_text, encoding="utf-8")
    manifest = {
        "schemaVersion": 1,
        "promptCompilerVersion": PROMPT_COMPILER_VERSION,
        "versions": versions,
        "acceptanceHooks": assign_hooks(acceptance_plan),
        "generationContract": contract_identity(),
        "inputs": {
            "requirementsPath": str(requirements_path),
            "acceptancePlanPath": str(acceptance_plan_path),
            "coverageMatrixPath": str(coverage_matrix_path),
            "uiDesignBriefPath": str(ui_brief_path),
            "humanUiDesignBriefPath": str(human_ui_brief_path),
        },
        "hashes": {
            "requirementsHash": file_hash(requirements_path),
            "acceptancePlanHash": data_hash(acceptance_plan),
            "coverageMatrixHash": data_hash(coverage_matrix),
            "uiDesignBriefHash": ui_brief["uiDesignBriefHash"],
            "masterPromptSourceHash": prompt_source_hash(modules),
            "compiledGenerationPromptHash": prompt_hash,
            "compiledGenerationPromptFileHash": file_hash(prompt_path),
        },
        "promptModules": [{key: module[key] for key in ("title", "version", "path", "hash")} for module in modules],
        "compiledPromptPath": str(prompt_path),
    }
    manifest_path = output_dir / "generation-prompt-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"promptPath": prompt_path, "manifestPath": manifest_path, "uiBriefPath": ui_brief_path, "manifest": manifest, "promptText": prompt_text}


def validate_compiled_prompt(prompt_text):
    missing = [title for title in REQUIRED_SECTION_TITLES if "## %s" % title not in prompt_text]
    forbidden = ["customerInterfaceHandoff", "runtimeRole mappings", "collectionPath", "valuePath", "controller shape metadata"]
    present_forbidden = [item for item in forbidden if item in prompt_text]
    return {"status": "PASS" if not missing and not present_forbidden else "FAIL", "missingSections": missing, "forbiddenRuntimeDslTerms": present_forbidden}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--acceptance-plan", required=True)
    parser.add_argument("--coverage-matrix", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    result = compile_generation_prompt(args.requirements, args.acceptance_plan, args.coverage_matrix, args.output)
    validation = validate_compiled_prompt(result["promptText"])
    print("Black-Box Stage 2 Prompt Compiler: %s" % validation["status"])
    print("prompt: %s" % result["promptPath"])
    print("manifest: %s" % result["manifestPath"])
    print("compiledGenerationPromptHash: %s" % result["manifest"]["hashes"]["compiledGenerationPromptHash"])
    return 0 if validation["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
