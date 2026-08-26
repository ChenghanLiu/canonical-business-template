#!/usr/bin/env python3
"""Report Java files that combine persistence, service, and web layers."""

import argparse
from pathlib import Path


SKIP_PARTS = {".git", "target", "build", "node_modules"}
CATEGORIES = {
    "ENTITY": ["@Entity", "@Embeddable", "@MappedSuperclass"],
    "REPOSITORY": ["JpaRepository", "CrudRepository", "PagingAndSortingRepository"],
    "SERVICE": ["@Service"],
    "CONTROLLER": ["@RestController", "@Controller"],
}


def scan(root):
    results = []
    for path in sorted(root.glob("**/*.java")):
        rel = path.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        hits = [name for name, needles in CATEGORIES.items() if any(needle in text for needle in needles)]
        if len(hits) >= 4:
            severity = "HIGH_RISK"
        elif len(hits) >= 2:
            severity = "REVIEW"
        elif hits:
            severity = "INFO"
        else:
            continue
        results.append((str(rel), severity, hits))
    return results


def render(root, results):
    lines = [
        "# Java Layer Mixing Scan",
        "",
        f"Project: `{root}`",
        "",
        "| Severity | File | Layers Detected |",
        "| --- | --- | --- |",
    ]
    for file_name, severity, hits in results:
        lines.append(f"| {severity} | `{file_name}` | {', '.join(hits)} |")
    if not results:
        lines.append("| OK | - | - |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "`HIGH_RISK` means one Java file appears to contain entity, repository, service, and controller concerns. `REVIEW` means at least two layers share a file and should be justified for compact template demos.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.project.resolve()
    results = scan(root)
    report = render(root, results)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 1 if any(severity == "HIGH_RISK" for _, severity, _ in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
