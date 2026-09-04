#!/usr/bin/env python3
"""Evaluate requirement-grounded UI diversity across generated systems."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


UI_DIVERSITY_VERSION = "black-box-ui-diversity-v1"
DOMAIN_WORDS = {
    "approval",
    "approvals",
    "appointment",
    "appointments",
    "booking",
    "bookings",
    "case",
    "cases",
    "catalog",
    "incident",
    "incidents",
    "inventory",
    "item",
    "items",
    "leave",
    "request",
    "requests",
    "schedule",
    "stock",
    "ticket",
    "tickets",
}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def normalize_token(value):
    pieces = re.findall(r"[A-Za-z0-9]+", str(value).lower())
    normalized = ["domain" if piece in DOMAIN_WORDS else piece for piece in pieces]
    return " ".join(normalized)


def normalize_list(values):
    return sorted({normalize_token(item) for item in values or [] if normalize_token(item)})


def jaccard(left, right):
    left = set(left or [])
    right = set(right or [])
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    return float(len(left.intersection(right))) / float(len(left.union(right)))


def page_type_distribution(system):
    return Counter(system.get("pageTypes") or [])


def counter_similarity(left, right):
    left = Counter(left or {})
    right = Counter(right or {})
    keys = set(left).union(right)
    if not keys:
        return 1.0
    numerator = sum(min(left[key], right[key]) for key in keys)
    denominator = sum(max(left[key], right[key]) for key in keys)
    return float(numerator) / float(denominator) if denominator else 1.0


def normalize_system(system):
    return {
        "systemId": system.get("systemId"),
        "domain": system.get("domain"),
        "requirementTraits": sorted(system.get("requirementTraits") or []),
        "routes": normalize_list(system.get("routes")),
        "navigation": normalize_list(system.get("navigation")),
        "actions": normalize_list(system.get("actions")),
        "formGroups": normalize_list(system.get("formGroups")),
        "workflowScreens": normalize_list(system.get("workflowScreens")),
        "roleViews": normalize_list(system.get("roleViews")),
        "dashboardSections": normalize_list(system.get("dashboardSections")),
        "pageTypes": page_type_distribution(system),
    }


def compare_pair(left, right):
    left_norm = normalize_system(left)
    right_norm = normalize_system(right)
    metrics = {
        "routeSimilarity": round(jaccard(left_norm["routes"], right_norm["routes"]), 3),
        "navigationSimilarity": round(jaccard(left_norm["navigation"], right_norm["navigation"]), 3),
        "actionSimilarity": round(jaccard(left_norm["actions"], right_norm["actions"]), 3),
        "formSimilarity": round(jaccard(left_norm["formGroups"], right_norm["formGroups"]), 3),
        "workflowSimilarity": round(jaccard(left_norm["workflowScreens"], right_norm["workflowScreens"]), 3),
        "roleViewSimilarity": round(jaccard(left_norm["roleViews"], right_norm["roleViews"]), 3),
        "dashboardSimilarity": round(jaccard(left_norm["dashboardSections"], right_norm["dashboardSections"]), 3),
        "pageTypeSimilarity": round(counter_similarity(left_norm["pageTypes"], right_norm["pageTypes"]), 3),
    }
    high = [key for key, value in metrics.items() if value >= 0.82]
    requirements_differ = jaccard(left_norm["requirementTraits"], right_norm["requirementTraits"]) <= 0.35
    workflow_difference = metrics["workflowSimilarity"] <= 0.65 or metrics["pageTypeSimilarity"] <= 0.65
    collapse = requirements_differ and len(high) >= 6 and not workflow_difference
    return {
        "leftSystemId": left.get("systemId"),
        "rightSystemId": right.get("systemId"),
        "requirementsDiffer": requirements_differ,
        "metrics": metrics,
        "highSimilarityMetrics": high,
        "meaningfulStructuralDifference": workflow_difference or len(high) <= 4,
        "templateCollapse": collapse,
    }


def evaluate_diversity(systems):
    pairs = []
    findings = []
    for index, left in enumerate(systems):
        for right in systems[index + 1 :]:
            pair = compare_pair(left, right)
            pairs.append(pair)
            if pair["templateCollapse"]:
                findings.append(
                    {
                        "code": "TEMPLATE_COLLAPSE",
                        "severity": "CRITICAL",
                        "leftSystemId": pair["leftSystemId"],
                        "rightSystemId": pair["rightSystemId"],
                        "message": "Materially different requirements produced suspiciously similar normalized UI structure.",
                        "metrics": pair["metrics"],
                    }
                )
    result = {
        "schemaVersion": 1,
        "uiDiversityVersion": UI_DIVERSITY_VERSION,
        "status": "FAIL" if findings else "PASS",
        "systemCount": len(systems),
        "pairCount": len(pairs),
        "systems": [normalize_system(system) for system in systems],
        "pairs": pairs,
        "templateCollapseFindings": findings,
        "summary": {
            "domains": sorted({system.get("domain") for system in systems}),
            "templateCollapseCount": len(findings),
            "materiallyDifferentDomainPatterns": len({tuple(sorted(system.get("requirementTraits") or [])) for system in systems}),
        },
    }
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--systems", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    payload = read_json(args.systems)
    systems = payload.get("systems") if isinstance(payload, dict) else payload
    result = evaluate_diversity(systems)
    write_json(args.output, result)
    print("UI_DIVERSITY = %s" % result["status"])
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
