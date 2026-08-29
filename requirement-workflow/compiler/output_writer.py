"""Write Requirement Compiler run artifacts."""

import shutil
from datetime import datetime
from pathlib import Path

from yaml_io import write_yaml


def write_run(output_dir, input_path, artifact, result, metadata, raw_text):
    output_dir = Path(output_dir)
    input_dir = output_dir / "input"
    p1_dir = output_dir / "p1"
    input_dir.mkdir(parents=True, exist_ok=True)
    p1_dir.mkdir(parents=True, exist_ok=True)
    source_copy = input_dir / Path(input_path).name
    if Path(input_path).exists():
        shutil.copyfile(str(input_path), str(source_copy))
    else:
        source_copy.write_text(raw_text, encoding="utf-8")
    write_yaml(p1_dir / "customer-requirements.yaml", artifact)
    write_yaml(p1_dir / "requirement-traceability.yaml", artifact.get("traceabilityContract", {}))
    write_markdown_findings(p1_dir / "requirement-assumptions.md", "Requirement Assumptions", artifact.get("assumptions", []), "statement")
    write_markdown_findings(p1_dir / "requirement-conflicts.md", "Requirement Conflicts", artifact.get("conflicts", []), "statementA")
    write_markdown_findings(p1_dir / "requirement-unresolved.md", "Requirement Unresolved Items", artifact.get("unresolvedItems", []), "question")
    if result["status"] == "MANUAL_REVIEW_REQUIRED":
        write_clarification_questions(p1_dir / "clarification-questions.md", artifact)
    write_yaml(p1_dir / "compilation-result.yaml", result)
    metadata = dict(metadata)
    metadata["timestamp"] = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    metadata["inputCopy"] = str(source_copy)
    metadata["outputPath"] = str(p1_dir)
    write_yaml(p1_dir / "metadata.yaml", metadata)


def write_markdown_findings(path, title, items, primary_key):
    if not items:
        return
    lines = ["# " + title, ""]
    for item in items:
        lines.append("- `%s`: %s" % (item.get("id", "ITEM"), item.get(primary_key) or item.get("summary") or item))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_clarification_questions(path, artifact):
    questions = []
    for item in artifact.get("unresolvedItems", []):
        questions.append(item.get("question") or item.get("summary"))
    for item in artifact.get("conflicts", []):
        questions.append("Resolve conflict `%s`: %s / %s" % (item.get("id", "CONFLICT"), item.get("statementA", ""), item.get("statementB", "")))
    questions = [q for q in questions if q][:5]
    lines = ["# Clarification Questions", ""]
    for i, question in enumerate(questions, 1):
        lines.append("%d. %s" % (i, question))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
