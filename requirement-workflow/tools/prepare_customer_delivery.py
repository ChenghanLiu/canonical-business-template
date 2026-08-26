#!/usr/bin/env python3
"""Prepare a sanitized customer delivery staging copy.

This tool is copy/filter based. It never deletes or mutates the source project.
"""

import argparse
import fnmatch
import json
import shutil
import subprocess
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


CLASSIFICATIONS = {
    "INTERNAL_BUILD_ARTIFACT",
    "INTERNAL_VALIDATION_ARTIFACT",
    "INTERNAL_FRAMEWORK_ARTIFACT",
    "RUNTIME_REQUIRED",
    "DELIVERY_DOCUMENTATION",
    "DELIVERY_SOURCE",
    "DELIVERY_OPTIONAL",
}
INCLUDE_DEFAULT = {"RUNTIME_REQUIRED", "DELIVERY_DOCUMENTATION", "DELIVERY_SOURCE"}
INTERNAL_CLASSIFICATIONS = {"INTERNAL_BUILD_ARTIFACT", "INTERNAL_VALIDATION_ARTIFACT", "INTERNAL_FRAMEWORK_ARTIFACT"}
DANGEROUS_NAMES = {".env", ".env.local", ".DS_Store"}
DANGEROUS_DIRS = {"node_modules", "target", "dist", "logs", ".idea", ".vscode", "uploads", "mysql-data"}
LEAK_TERMS = [
    "Golden Master",
    "Canonical Business Template",
    "Canonical Conversion Workflow",
    "Regression 1",
    "Regression 2",
    "Regression 3",
    "Regression 4",
    "Conversion Agent",
    "upstream backport",
    "framework gap",
    "Requirement Compiler",
]
INTERNAL_PATTERNS = [
    "CANONICAL_*_REPORT.md",
    "CANONICAL_MAPPING.md",
    "canonical-mapping.yaml",
    "CANONICAL_FRAMEWORK_GAPS.md",
    "HUMAN_ACCEPTANCE_*_REPORT.md",
    "*_REGRESSION_*_REPORT.md",
    "*_UPSTREAM_*_REPORT.md",
    "requirement-workflow/*",
    "reports/browser-qa/*",
]


def load_yaml(path):
    path = Path(path)
    if yaml is not None:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    command = ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", str(path)]
    result = subprocess.run(command, check=True, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return json.loads(result.stdout or "{}") or {}


def write_report(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(project, path):
    return str(Path(path).relative_to(project)).replace("\\", "/")


def iter_project_files(project):
    project = Path(project)
    for path in sorted(project.rglob("*")):
        if path.is_file():
            yield path


def match_entry(project, entry):
    raw = entry.get("path") or entry.get("pattern")
    if not raw:
        return []
    raw = raw.strip("/")
    files = []
    root = Path(project)
    if any(ch in raw for ch in "*?[]"):
        for path in iter_project_files(root):
            if fnmatch.fnmatch(rel(root, path), raw):
                files.append(path)
    else:
        candidate = root / raw
        if candidate.is_dir():
            files.extend([p for p in candidate.rglob("*") if p.is_file()])
        elif candidate.is_file():
            files.append(candidate)
    return files


def classify_files(project, manifest):
    entries = manifest.get("artifacts", [])
    file_rules = {}
    findings = []
    for index, entry in enumerate(entries):
        classification = entry.get("classification")
        if classification not in CLASSIFICATIONS:
            findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", "Invalid classification at artifact %s: %s" % (index, classification), entry.get("path")))
            continue
        if "include" not in entry:
            findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", "Artifact missing include flag", entry.get("path")))
            continue
        for path in match_entry(project, entry):
            file_rules[rel(project, path)] = entry
    return file_rules, findings


def default_entry_for(rel_path):
    parts = Path(rel_path).parts
    name = Path(rel_path).name
    if name in DANGEROUS_NAMES or any(part in DANGEROUS_DIRS for part in parts):
        return {"classification": "INTERNAL_BUILD_ARTIFACT", "include": False, "reason": "Local/secret/build output is excluded by default."}
    if rel_path == ".env.example":
        return {"classification": "DELIVERY_DOCUMENTATION", "include": True, "reason": "Environment example is safe delivery documentation."}
    if rel_path.startswith("requirement-workflow/"):
        return {"classification": "INTERNAL_FRAMEWORK_ARTIFACT", "include": False, "reason": "Canonical workflow is internal."}
    if rel_path.startswith("reports/"):
        return {"classification": "INTERNAL_VALIDATION_ARTIFACT", "include": False, "reason": "Validation reports are internal."}
    for pattern in INTERNAL_PATTERNS:
        if fnmatch.fnmatch(rel_path, pattern):
            return {"classification": "INTERNAL_BUILD_ARTIFACT", "include": False, "reason": "Internal artifact pattern."}
    if rel_path in {"README.md", "DEPLOYMENT.md", "LICENSE", "CHANGELOG.md", "docker-compose.yml"}:
        return {"classification": "DELIVERY_DOCUMENTATION" if rel_path.endswith(".md") else "RUNTIME_REQUIRED", "include": True, "reason": "Common delivery artifact."}
    if rel_path.startswith(("backend/", "frontend/", "config/", "demo-assets/")):
        return {"classification": "DELIVERY_SOURCE" if not rel_path.startswith(("config/", "demo-assets/")) else "RUNTIME_REQUIRED", "include": True, "reason": "Source/runtime path."}
    return {"classification": "DELIVERY_OPTIONAL", "include": False, "reason": "Not included unless manifest opts in."}


def finding(code, severity, message, path=None):
    item = {"code": code, "severity": severity, "message": message}
    if path:
        item["path"] = path
    return item


def text_file(path):
    return Path(path).suffix.lower() in {".md", ".txt", ".yml", ".yaml", ".json", ".xml", ".java", ".ts", ".js", ".vue", ".properties", ".sql", ".html", ".css"}


def prepare(project, manifest_path, output=None, dry_run=False):
    project = Path(project).resolve()
    manifest_path = Path(manifest_path).resolve()
    manifest = load_yaml(manifest_path)
    findings = []
    if "delivery" not in manifest or "artifacts" not in manifest:
        findings.append(finding("INVALID_DELIVERY_MANIFEST", "BLOCKING", "Manifest requires delivery and artifacts top-level fields."))
    explicit, explicit_findings = classify_files(project, manifest)
    findings.extend(explicit_findings)

    included = []
    excluded = []
    classifications = {}
    excluded_paths = set()
    for path in iter_project_files(project):
        rel_path = rel(project, path)
        entry = explicit.get(rel_path) or default_entry_for(rel_path)
        classification = entry.get("classification")
        include = bool(entry.get("include"))
        classifications[rel_path] = classification
        if path.name in DANGEROUS_NAMES and path.name != ".env.example":
            include = False
            findings.append(finding("DELIVERY_SECRET_FILE_PRESENT", "BLOCKING", "Secret/local file must not ship: %s" % rel_path, rel_path))
        if classification in INTERNAL_CLASSIFICATIONS and include:
            findings.append(finding("DELIVERY_INTERNAL_ARTIFACT_LEAK", "BLOCKING", "Internal artifact is included: %s" % rel_path, rel_path))
        if entry.get("runtimeDependency") and not include:
            findings.append(finding("DELIVERY_RUNTIME_DEPENDENCY_MISSING", "BLOCKING", "Runtime dependency is excluded: %s" % rel_path, rel_path))
        if include:
            included.append(rel_path)
        else:
            excluded.append(rel_path)
            excluded_paths.add(rel_path)

    for rel_path in included:
        path = project / rel_path
        if not text_file(path):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for term in LEAK_TERMS:
            if term in text:
                findings.append(finding("DELIVERY_CANONICAL_TERMINOLOGY_LEAK", "BLOCKING", "Canonical/internal terminology leak `%s` in %s" % (term, rel_path), rel_path))
        for excluded_path in sorted(excluded_paths):
            if excluded_path in text:
                findings.append(finding("DELIVERY_RUNTIME_DEPENDENCY_MISSING", "BLOCKING", "Included file %s references excluded path %s" % (rel_path, excluded_path), rel_path))

    copied = []
    if output and not dry_run:
        output = Path(output).resolve()
        output.mkdir(parents=True, exist_ok=True)
        for rel_path in included:
            src = project / rel_path
            dst = output / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(src), str(dst))
            copied.append(rel_path)

    status = "FAIL" if any(f["severity"] in {"BLOCKING", "HUMAN_REQUIRED"} for f in findings) else "PASS"
    report = {
        "schemaVersion": 1,
        "status": status,
        "deliveryMode": manifest.get("delivery", {}).get("mode"),
        "dryRun": dry_run,
        "sourceProject": str(project),
        "output": str(output) if output else None,
        "included": included,
        "excluded": excluded,
        "copied": copied,
        "findings": findings,
        "metrics": {"includedCount": len(included), "excludedCount": len(excluded), "copiedCount": len(copied)},
    }
    if output and not dry_run:
        write_report(Path(output) / "delivery-report.json", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--report")
    args = parser.parse_args(argv)
    report = prepare(args.project, args.manifest, args.output, args.dry_run)
    if args.report:
        write_report(args.report, report)
    print("Delivery sanitizer: %s" % report["status"])
    print("included=%s excluded=%s findings=%s" % (len(report["included"]), len(report["excluded"]), len(report["findings"])))
    for item in report["findings"]:
        print("- {severity} {code}: {message}".format(**item))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
