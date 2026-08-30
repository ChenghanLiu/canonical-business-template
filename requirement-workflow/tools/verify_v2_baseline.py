#!/usr/bin/env python3
"""Verify the frozen Canonical Workflow V2 baseline hash manifest."""

import argparse
import hashlib
import json
import sys
from pathlib import Path


DEFAULT_MANIFEST = "requirement-workflow/baselines/v2-generalization/framework-hashes.json"
EXECUTABLE_SUFFIXES = {
    ".java",
    ".js",
    ".py",
    ".sh",
    ".sql",
    ".ts",
    ".vue",
    ".xml",
    ".yml",
    ".yaml",
}
EXECUTABLE_FILENAMES = {
    "Dockerfile",
    "package.json",
    "package-lock.json",
    "pom.xml",
}
EXCLUDED_PARTS = {
    ".git",
    ".idea",
    "__pycache__",
    "dist",
    "node_modules",
    "target",
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_framework_executable(path):
    path = Path(path)
    parts = set(path.parts)
    if parts & EXCLUDED_PARTS:
        return False
    if path.parts[:2] == ("requirement-workflow", "runs"):
        return False
    if path.parts[:2] == ("requirement-workflow", "baselines"):
        return False
    if path.name.endswith(".pyc"):
        return False
    if path.name in EXECUTABLE_FILENAMES:
        return True
    return path.suffix in EXECUTABLE_SUFFIXES


def iter_framework_executables(root):
    root = Path(root)
    for path in sorted(root.rglob("*")):
        if path.is_file():
            rel = path.relative_to(root)
            if is_framework_executable(rel):
                yield rel


def load_manifest(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = data.get("files", data if isinstance(data, list) else [])
    return {row["path"]: row for row in rows if is_framework_executable(Path(row["path"]))}


def compare_baseline(root, manifest_path):
    root = Path(root)
    manifest_path = Path(manifest_path)
    expected = load_manifest(manifest_path)
    current_paths = {str(path) for path in iter_framework_executables(root)}
    expected_paths = set(expected)
    missing = sorted(expected_paths - current_paths)
    new_files = sorted(current_paths - expected_paths)
    changed = []
    for rel in sorted(expected_paths & current_paths):
        actual_hash = sha256(root / rel)
        expected_hash = expected[rel].get("sha256")
        if actual_hash != expected_hash:
            changed.append({"path": rel, "expected": expected_hash, "actual": actual_hash})
    status = "MATCH" if not (missing or new_files or changed) else "DIVERGED"
    return {
        "status": status,
        "manifest": str(manifest_path),
        "root": str(root),
        "fileCount": len(expected),
        "currentExecutableFileCount": len(current_paths),
        "missingFiles": missing,
        "newExecutableFiles": new_files,
        "changedFiles": changed,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify Canonical Workflow V2 frozen baseline hashes.")
    parser.add_argument("--repo", default=".", help="Repository root")
    parser.add_argument("--manifest", default=DEFAULT_MANIFEST, help="Frozen framework hash manifest")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args(argv)
    root = Path(args.repo).resolve()
    manifest = Path(args.manifest)
    if not manifest.is_absolute():
        manifest = root / manifest
    result = compare_baseline(root, manifest)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Baseline Verification Result = %s" % result["status"])
        print("Manifest = %s" % result["manifest"])
        print("Frozen Executable Files = %s" % result["fileCount"])
        print("Current Executable Files = %s" % result["currentExecutableFileCount"])
        if result["missingFiles"]:
            print("Missing Files:")
            for path in result["missingFiles"]:
                print("- %s" % path)
        if result["newExecutableFiles"]:
            print("New Executable Files:")
            for path in result["newExecutableFiles"]:
                print("- %s" % path)
        if result["changedFiles"]:
            print("Changed Files:")
            for row in result["changedFiles"]:
                print("- %s" % row["path"])
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
