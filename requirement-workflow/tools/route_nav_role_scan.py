#!/usr/bin/env python3
"""Collect static route and navigation role/permission evidence."""

import argparse
import re
from pathlib import Path


PATTERNS = [
    re.compile(r"path\s*:\s*['\"]([^'\"]+)['\"]"),
    re.compile(r"(permission|permissions|role|roles)\s*:\s*([^,\n}\]]+)"),
    re.compile(r"label\s*:\s*['\"]([^'\"]+)['\"]"),
    re.compile(r"to\s*=\s*['\"]([^'\"]+)['\"]"),
]
SCAN_GLOBS = ["frontend/src/router/**/*.ts", "frontend/src/config/**/*.ts", "frontend/src/**/*.vue"]
SKIP_PARTS = {".git", "node_modules", "dist", "build", "target"}


def iter_files(root):
    files = set()
    for pattern in SCAN_GLOBS:
        files.update(root.glob(pattern))
    return sorted(path for path in files if path.is_file())


def scan(root):
    findings = []
    for path in iter_files(root):
        rel = path.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            if any(pattern.search(line) for pattern in PATTERNS):
                findings.append((str(rel), line_no, line.strip()))
    return findings


def render(root, findings):
    lines = [
        "# Route/Nav Role Scan",
        "",
        f"Project: `{root}`",
        "",
        "| File | Line | Evidence |",
        "| --- | ---: | --- |",
    ]
    for file_name, line_no, evidence in findings:
        safe = evidence.replace("|", "\\|")
        lines.append(f"| `{file_name}` | {line_no} | `{safe}` |")
    if not findings:
        lines.append("| - | - | No static route/nav evidence found. |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "This report prepares manual route-role review. It is intentionally static and should be paired with browser and API authorization checks.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.project.resolve()
    report = render(root, scan(root))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
