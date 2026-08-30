"""Prompt construction for Semantic Blueprint V1."""

from pathlib import Path

from yaml_io import read_text


PROMPT_VERSION = "2"


def build_request(raw_text, input_path, catalog, root=None, correction_findings=None):
    root = Path(root or Path(__file__).resolve().parents[2])
    system_prompt = read_text(root / "semantic-blueprint" / "prompts" / "system.md") if (root / "semantic-blueprint").exists() else read_text(Path(__file__).resolve().parent / "prompts" / "system.md")
    return {
        "promptVersion": PROMPT_VERSION,
        "systemPrompt": system_prompt,
        "userPrompt": user_prompt(raw_text, input_path, catalog, correction_findings),
        "rawText": raw_text,
        "inputPath": str(input_path),
        "catalog": catalog,
        "correctionFindings": correction_findings or [],
        "promptComposition": {
            "systemPrompt": "semantic-blueprint/prompts/system.md",
            "rawRequirementsChars": len(raw_text),
            "catalogEntryCount": len(catalog.get("entries", [])),
            "schemaContract": "business-blueprint-v1.schema.yaml",
            "hiddenReasoningRequested": False,
        },
    }


def user_prompt(raw_text, input_path, catalog, correction_findings=None):
    return "\n".join(
        [
            "Generate a Semantic Blueprint V1 JSON object.",
            "Input path: %s" % input_path,
            "Catalog format version: %s" % catalog.get("catalogFormatVersion"),
            "Catalog entry IDs: %s" % ", ".join(sorted(entry.get("moduleId", "") for entry in catalog.get("entries", []))),
            "Correction findings: %s" % (correction_findings or []),
            "Raw requirements:",
            raw_text,
        ]
    )
