#!/usr/bin/env python3
"""Report customer-facing template terms that survived a conversion."""

import argparse
import fnmatch
from pathlib import Path


DEFAULT_TERMS = [
    "resource",
    "resources",
    "operation",
    "operations",
    "golden master",
    "template",
    "demo resource",
    "ui showcase",
]

SKIP_PARTS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "target",
    ".idea",
    ".vscode",
    "coverage",
}

DEV_PARTS = {
    "docs",
    "requirement-workflow",
    "reports",
    "test",
    "tests",
    "__tests__",
    "dev",
}

SCAN_GLOBS = [
    "frontend/src/App.vue",
    "frontend/src/appMeta.ts",
    "frontend/src/router/**/*.ts",
    "frontend/src/config/**/*.ts",
    "frontend/src/views/**/*.vue",
]


def is_skipped(path: Path) -> bool:
    return any(part in SKIP_PARTS for part in path.parts)


def is_dev_context(path: Path) -> bool:
    lowered = {part.lower() for part in path.parts}
    return bool(lowered & DEV_PARTS)


def iter_files(root):
    files = set()
    for pattern in SCAN_GLOBS:
        files.update(root.glob(pattern))
    return sorted(path for path in files if path.is_file() and not is_skipped(path.relative_to(root)))


def scan(root, terms):
    findings = []
    lowered_terms = [(term, term.lower()) for term in terms]
    for path in iter_files(root):
        rel = path.relative_to(root)
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        context = "allowed-dev-doc" if is_dev_context(rel) else "customer-facing-review"
        for line_no, line in enumerate(lines, start=1):
            low = line.lower()
            for term, low_term in lowered_terms:
                if low_term == "template" and ("<template" in low or "</template" in low):
                    continue
                if low_term in low:
                    findings.append((str(rel), line_no, term, context))
                    break
    return findings


def render(root, findings):
    review = [item for item in findings if item[3] == "customer-facing-review"]
    allowed = [item for item in findings if item[3] != "customer-facing-review"]
    lines = [
        "# Customer-Facing Term Scan",
        "",
        f"Project: `{root}`",
        f"Customer-facing findings: {len(review)}",
        f"Allowed developer/docs findings: {len(allowed)}",
        "",
        "## Findings",
        "",
        "| Context | File | Line | Term |",
        "| --- | --- | ---: | --- |",
    ]
    for file_name, line_no, term, context in findings:
        lines.append(f"| {context} | `{file_name}` | {line_no} | `{term}` |")
    if not findings:
        lines.append("| OK | - | - | - |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "Customer-facing findings should be reviewed before acceptance. Developer/docs findings are informational because conversion artifacts may intentionally describe template rules.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--terms", nargs="*", default=DEFAULT_TERMS)
    args = parser.parse_args()
    root = args.project.resolve()
    findings = scan(root, args.terms)
    report = render(root, findings)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 1 if any(item[3] == "customer-facing-review" for item in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
