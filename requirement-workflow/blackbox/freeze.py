"""Deterministic hashing and freeze helpers for Acceptance Plans."""

import hashlib
import json
from pathlib import Path


def canonical_json(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def data_hash(data):
    return hashlib.sha256(canonical_json(data).encode("utf-8")).hexdigest()


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def freeze_manifest(requirements_hash, plan, coverage_matrix, status):
    result = {
        "schemaVersion": 1,
        "status": status,
        "requirementsHash": requirements_hash,
        "acceptancePlanVersion": plan.get("acceptancePlanVersion"),
        "acceptancePlanHash": data_hash(plan),
        "coverageMatrixHash": data_hash(coverage_matrix),
    }
    for key in ("resolvedRequirementsHash", "requirementsResolutionHash"):
        if plan.get("source", {}).get(key):
            result[key] = plan["source"][key]
    return result
