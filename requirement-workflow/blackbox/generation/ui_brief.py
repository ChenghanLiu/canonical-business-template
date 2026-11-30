#!/usr/bin/env python3
"""Generate a lightweight project-specific UI Design Brief."""

import argparse
import json
import re
import sys
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import data_hash


UI_BRIEF_VERSION = "black-box-ui-design-brief-v1"


def _text_blob(raw_requirements, acceptance_plan):
    pieces = [raw_requirements]
    for req in acceptance_plan.get("sourceRequirements") or []:
        pieces.append(req.get("text") or "")
    for obligation in acceptance_plan.get("acceptanceObligations") or []:
        pieces.append(obligation.get("action") or "")
        pieces.append(obligation.get("expectedResult") or "")
    return "\n".join(pieces).lower()


def infer_domain(raw_requirements, acceptance_plan):
    blob = _text_blob(raw_requirements, acceptance_plan)
    candidates = [
        ("scheduling operations", ["appointment", "reserve", "reservation", "booking", "calendar", "availability"]),
        ("resource tracking operations", ["stock", "warehouse", "replenish", "quantity", "capacity"]),
        ("approval workflow operations", ["approve", "reject", "submitted", "request", "manager"]),
        ("transaction operations", ["order", "pay", "purchase", "catalog", "customer"]),
        ("content collaboration operations", ["forum", "post", "comment", "review", "content"]),
    ]
    for domain, words in candidates:
        if any(word in blob for word in words):
            return domain
    headings = [line.strip("# ").strip() for line in raw_requirements.splitlines() if line.startswith("#")]
    return headings[0].lower() if headings else "customer business operations"


def generate_ui_design_brief(raw_requirements, acceptance_plan):
    domain = infer_domain(raw_requirements, acceptance_plan)
    blob = _text_blob(raw_requirements, acceptance_plan)
    visual_required = any("VISUAL" in item.get("evidenceRequirements", []) for item in acceptance_plan.get("acceptanceObligations") or [])
    auth_required = any("AUTHORIZATION" in item.get("evidenceRequirements", []) for item in acceptance_plan.get("acceptanceObligations") or [])
    browser_required = any("BROWSER" in item.get("evidenceRequirements", []) for item in acceptance_plan.get("acceptanceObligations") or [])

    if "calendar" in blob or "appointment" in blob or "reservation" in blob or "booking" in blob:
        navigation = "WORKSPACE_NAV"
        density = "balanced"
        pattern = "calendar-first workspace with contextual detail panel"
        homepage = "schedule overview with next actions and availability cues"
        interaction = "guided scheduling and status transitions"
    elif "approve" in blob or "reject" in blob or "submitted" in blob:
        navigation = "QUEUE_NAV"
        density = "compact"
        pattern = "queue plus decision context workspace"
        homepage = "action queue organized by urgency, owner, and state"
        interaction = "review, approve, reject, and audit with clear feedback"
    elif "inventory" in blob or "stock" in blob or "quantity" in blob:
        navigation = "WORKSPACE_NAV"
        density = "compact"
        pattern = "resource management workspace"
        homepage = "inventory exceptions, replenishment needs, and operational status"
        interaction = "inline updates with confirmation for risky stock changes"
    elif "forum" in blob or "review" in blob or "content" in blob:
        navigation = "PORTAL_NAV"
        density = "editorial"
        pattern = "content portal with contribution and moderation paths"
        homepage = "featured content, recent activity, and role-appropriate publishing actions"
        interaction = "progressive contribution flows with moderation feedback"
    else:
        navigation = "STANDARD_HEADER"
        density = "balanced"
        pattern = "business workspace tailored to the primary customer workflow"
        homepage = "task-oriented overview of required actions and current state"
        interaction = "direct manipulation with persistent feedback"

    brief = {
        "schemaVersion": 1,
        "uiDesignBriefVersion": UI_BRIEF_VERSION,
        "domain": domain,
        "audience": "business users and administrators" if auth_required else "business users",
        "visualDirection": "polished operational interface with domain-specific hierarchy" if visual_required else "clear business application with restrained polish",
        "navigationModel": navigation,
        "informationDensity": density,
        "primaryWorkspacePattern": pattern,
        "homepageComposition": homepage,
        "dashboardStrategy": "show operational facts only when backed by generated data or persisted state",
        "interactionStyle": interaction,
        "mediaIntensity": "medium" if re.search(r"image|photo|cover|gallery|upload|media", blob) else "low",
        "demoContentGuidance": "Use coherent native customer seed data, role demo accounts and valid state diversity when meaningful; deterministic, idempotent and compatible with documented acceptance reset. Honor explicit empty-state requirements.",
        "demoAssetPolicy": "Coding agent decides where imagery adds value. Only legitimate real web images with provenance and local packaging; AI-generated images and required hotlinks prohibited. Icons, initials and data-driven charts allowed. No mandatory imagery or fixed page composition.",
        "localization": "use customer requirement language consistently; avoid mixed locale labels",
        "accessibilityPriorities": ["accessible control names", "keyboard-reachable primary workflows", "visible validation feedback"],
        "domainRationale": "The composition follows the dominant workflow signals in the raw requirements and frozen obligations.",
        "notableScreens": notable_screens(blob, browser_required, auth_required),
        "antiTemplateCloneGuidance": "Share canonical quality foundations, but vary information architecture and page composition to fit this domain.",
        "compositionFingerprint": {
            "navigationType": navigation,
            "homepageType": homepage,
            "heroType": "domain media or none, depending on product need",
            "primaryWorkspaceType": pattern,
            "kpiArrangement": "only when real operational metrics exist",
            "tableProminence": "high" if density == "compact" else "medium",
            "chartProminence": "low unless analytics are required",
            "detailInteraction": "context panel or dedicated detail page based on workflow depth",
            "layoutDensity": density,
        },
    }
    brief["uiDesignBriefHash"] = data_hash(brief)
    return brief


def notable_screens(blob, browser_required, auth_required):
    screens = ["primary workflow workspace"]
    if auth_required:
        screens.append("role-aware sign-in or account surface")
    if "approve" in blob or "reject" in blob:
        screens.append("approval queue")
    if "create" in blob or "submit" in blob or "upload" in blob:
        screens.append("creation or submission form")
    if "detail" in blob or "view" in blob:
        screens.append("detail/read-back view")
    if browser_required:
        screens.append("responsive user-facing workflow")
    return sorted(set(screens), key=screens.index)


def write_ui_brief(output_dir, raw_requirements, acceptance_plan):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    brief = generate_ui_design_brief(raw_requirements, acceptance_plan)
    machine = output_dir / "ui-design-brief.json"
    human = output_dir / "ui-design-brief.md"
    machine.write_text(json.dumps(brief, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# UI Design Brief",
        "",
        "- `domain`: %s" % brief["domain"],
        "- `navigationModel`: %s" % brief["navigationModel"],
        "- `informationDensity`: %s" % brief["informationDensity"],
        "- `primaryWorkspacePattern`: %s" % brief["primaryWorkspacePattern"],
        "- `homepageComposition`: %s" % brief["homepageComposition"],
        "- `interactionStyle`: %s" % brief["interactionStyle"],
        "- `demoContentGuidance`: %s" % brief["demoContentGuidance"],
        "- `demoAssetPolicy`: %s" % brief["demoAssetPolicy"],
        "- `antiTemplateCloneGuidance`: %s" % brief["antiTemplateCloneGuidance"],
    ]
    human.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return brief, machine, human


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requirements", required=True)
    parser.add_argument("--acceptance-plan", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    raw = Path(args.requirements).read_text(encoding="utf-8")
    plan = json.loads(Path(args.acceptance_plan).read_text(encoding="utf-8"))
    brief, machine, human = write_ui_brief(args.output, raw, plan)
    print("UI Design Brief: %s" % brief["uiDesignBriefHash"])
    print("machine: %s" % machine)
    print("human: %s" % human)
    return 0


if __name__ == "__main__":
    sys.exit(main())
