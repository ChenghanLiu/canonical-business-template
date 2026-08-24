#!/usr/bin/env python3
"""Report likely untranslated UI literals for localized conversions."""

import argparse
import re
from pathlib import Path


SKIP_PARTS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "target",
    "coverage",
    "dev",
}

SCAN_GLOBS = [
    "frontend/src/App.vue",
    "frontend/src/appMeta.ts",
    "frontend/src/router/**/*.ts",
    "frontend/src/config/**/*.ts",
    "frontend/src/components/**/*.vue",
    "frontend/src/views/**/*.vue",
]

ALLOW_PATTERNS = [
    re.compile(r"^\s*(import|export|const|let|var|function|async|return|if|else|for|while|watch|onMounted)\b"),
    re.compile(r"^\s*(class|interface|type)\b"),
    re.compile(r"^\s*//"),
    re.compile(r"^\s*\*"),
    re.compile(r"^\s*</?script"),
    re.compile(r"^\s*</?style"),
    re.compile(r"https?://"),
    re.compile(r"/api/|/uploads/|localhost|Bearer "),
    re.compile(r"[A-Z0-9_]{3,}"),
    re.compile(r"placeholder=\"[A-Z_,. ]+\""),
    re.compile(r":(?:aria-label|title|label|description|action|action-label|placeholder|alt)=\"[^\"]*(?:t|term)\("),
]

VISIBLE_LITERAL = re.compile(
    r"(?:>\s*([A-Za-z][A-Za-z0-9 ,.:'()/&+-]{2,})\s*<)|"
    r"(?:(?<!:)\b(?:title|label|description|action|placeholder|alt)=\"([A-Za-z][A-Za-z0-9 ,.:'()/&+-]{2,})\")|"
    r"(?:\b(?:title|label|description|actionLabel|placeholder|message):\s*'([A-Za-z][A-Za-z0-9 ,.:'()/&+-]{2,})')"
)


def is_skipped(path: Path) -> bool:
    return any(part in SKIP_PARTS for part in path.parts)


def iter_files(root: Path):
    files = set()
    for pattern in SCAN_GLOBS:
        files.update(root.glob(pattern))
    return sorted(path for path in files if path.is_file() and not is_skipped(path.relative_to(root)))


def allowed(line: str) -> bool:
    return any(pattern.search(line) for pattern in ALLOW_PATTERNS)


def scan(root: Path):
    findings = []
    for path in iter_files(root):
        rel = path.relative_to(root)
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for line_no, line in enumerate(lines, start=1):
            if allowed(line):
                continue
            for match in VISIBLE_LITERAL.finditer(line):
                literal = next(group for group in match.groups() if group)
                if literal.strip() in {"true", "false", "number", "text", "password", "datetime"}:
                    continue
                findings.append((str(rel), line_no, literal.strip()))
                break
    return findings


def render(root: Path, findings):
    status = "PASS" if not findings else "MANUAL_REVIEW"
    lines = [
        "# Localization Scan",
        "",
        f"Project: `{root}`",
        f"Status: {status}",
        f"Findings: {len(findings)}",
        "",
        "| File | Line | Literal |",
        "| --- | ---: | --- |",
    ]
    if findings:
        for file_name, line_no, literal in findings:
            lines.append(f"| `{file_name}` | {line_no} | `{literal}` |")
    else:
        lines.append("| - | - | - |")
    lines.extend([
        "",
        "Interpretation: findings are likely visible English literals. They should be moved behind `t()` or `term()` unless they are intentional customer-supplied/domain values.",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.project.resolve()
    findings = scan(root)
    report = render(root, findings)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
