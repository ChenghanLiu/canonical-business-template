"""Load P1-relevant policies from the workflow policy index."""

from pathlib import Path

from yaml_io import read_structured


def repo_root():
    return Path(__file__).resolve().parents[2]


def load_p1_policies(root=None):
    root = Path(root or repo_root())
    index = read_structured(root / "requirement-workflow" / "policy-index.yaml")
    policies = []
    for item in index.get("policyIndex", {}).get("policies", []):
        if "P1" not in item.get("phases", []):
            continue
        path = root / item["path"]
        text = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
        policies.append({"id": item["id"], "path": item["path"], "text": text[:4000]})
    return policies

