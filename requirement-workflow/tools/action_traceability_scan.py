#!/usr/bin/env python3
"""Map required action names to implementation evidence."""

import argparse
import re
from pathlib import Path


SKIP_PARTS = {".git", "node_modules", "dist", "build", "target", "reports"}
SCAN_EXTS = {".java", ".vue", ".ts", ".js", ".sql", ".md"}


def normalize_action(raw):
    raw = re.sub(r"`|\*|\|", " ", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def load_actions(path):
    actions = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "|" not in line:
            continue
        cells = [normalize_action(cell) for cell in line.split("|") if normalize_action(cell)]
        for cell in cells:
            if re.fullmatch(r"[A-Z][A-Z0-9_ -]{3,}", cell) and cell not in {"ROLE", "ACTION", "ENTITY", "STATUS", "NOTES"}:
                actions.append(cell)
    return sorted(set(actions))


def candidates(action):
    words = re.split(r"[_\s-]+", action.lower())
    camel = words[0] + "".join(word.title() for word in words[1:])
    kebab = "-".join(words)
    snake = "_".join(words)
    return sorted({action.lower(), camel, kebab, snake, " ".join(words)})


def iter_files(root: Path):
    for path in sorted(root.glob("**/*")):
        if not path.is_file() or path.suffix not in SCAN_EXTS:
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        yield path, rel


def scan(root, actions):
    text_cache = []
    for path, rel in iter_files(root):
        text_cache.append((path, str(rel), path.read_text(encoding="utf-8", errors="ignore").lower()))
    results = {}
    for action in actions:
        hits = []
        needles = candidates(action)
        for _path, rel, text in text_cache:
            if any(needle.lower() in text for needle in needles):
                hits.append(rel)
        results[action] = hits[:12]
    return results


def render(root, actions_file, results):
    lines = [
        "# Action Traceability Scan",
        "",
        f"Project: `{root}`",
        f"Actions source: `{actions_file}`",
        "",
        "| Action | Evidence Files | Status |",
        "| --- | --- | --- |",
    ]
    for action, hits in results.items():
        status = "TRACE_FOUND" if hits else "NO_STATIC_TRACE"
        evidence = "<br>".join(f"`{hit}`" for hit in hits) if hits else "-"
        lines.append(f"| `{action}` | {evidence} | {status} |")
    if not results:
        lines.append("| - | - | NO_ACTIONS_PARSED |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("actions_file", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.project.resolve()
    actions_file = args.actions_file.resolve()
    results = scan(root, load_actions(actions_file))
    report = render(root, actions_file, results)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 1 if any(not hits for hits in results.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
