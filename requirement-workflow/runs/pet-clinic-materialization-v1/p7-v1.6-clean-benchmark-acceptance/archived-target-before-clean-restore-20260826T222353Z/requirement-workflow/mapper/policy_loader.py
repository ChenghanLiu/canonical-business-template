"""Load P2-relevant Canonical knowledge without pulling P3 visual policy."""

from pathlib import Path
from functools import lru_cache

from yaml_io import read_structured


def repo_root():
    return Path(__file__).resolve().parents[2]


def _read_optional(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.exists() else ""


def load_module_inventory(root=None):
    root = Path(root or repo_root())
    return _load_module_inventory_cached(str(root.resolve()))


@lru_cache(maxsize=16)
def _load_module_inventory_cached(root_text):
    root = Path(root_text)
    modules = {}
    for path in sorted((root / "canonical-modules").glob("*/module.yaml")):
        data = read_structured(path)
        module_id = data.get("moduleId")
        if module_id:
            modules[module_id] = data
    return modules


def load_p2_policies(root=None):
    root = Path(root or repo_root())
    return _load_p2_policies_cached(str(root.resolve()))


@lru_cache(maxsize=16)
def _load_p2_policies_cached(root_text):
    root = Path(root_text)
    policy_paths = [
        root / "canonical-business-model.yaml",
        root / "CANONICAL_REQUIREMENT_MAPPING_POLICY.md",
        root / "CANONICAL_FRAMEWORK_LIMITS.md",
        root / "GOLDEN_MASTER_FEATURE_MATRIX.md",
        root / "GOLDEN_MASTER_ROLE_JOURNEYS.md",
        root / "requirement-workflow" / "schemas" / "canonical-mapping.schema.yaml",
        root / "requirement-workflow" / "schemas" / "role-capability-matrix.schema.yaml",
    ]
    return [{"id": path.name, "path": str(path), "text": _read_optional(path)} for path in policy_paths]
