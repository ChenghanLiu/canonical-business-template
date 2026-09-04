#!/usr/bin/env python3
"""Evaluate objective visual QA evidence collected from real browser runs."""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


VISUAL_QA_VERSION = "black-box-visual-qa-v1"
VIEWPORTS = [
    {"name": "desktop", "width": 1440, "height": 900},
    {"name": "medium", "width": 1024, "height": 768},
    {"name": "mobile", "width": 390, "height": 844},
]
SEVERITY_BLOCKS = {"CRITICAL"}
CRITICAL_CONSOLE_TYPES = {"error"}


class VisualQaError(RuntimeError):
    pass


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def bounded_text(value, limit=2000):
    text = "" if value is None else str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + "...[truncated]"


def run_command(command, cwd, timeout_seconds, env=None):
    started = time.time()
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=timeout_seconds,
        )
        return {
            "status": "PASS" if completed.returncode == 0 else "FAIL",
            "exitCode": completed.returncode,
            "stdout": bounded_text(completed.stdout),
            "stderr": bounded_text(completed.stderr),
            "durationSeconds": round(time.time() - started, 3),
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "TIMEOUT",
            "exitCode": None,
            "stdout": bounded_text(getattr(exc, "stdout", "")),
            "stderr": bounded_text(getattr(exc, "stderr", "")),
            "durationSeconds": round(time.time() - started, 3),
        }


def severity_for(element):
    return element.get("criticality") or element.get("severity") or "IMPORTANT"


def finding(code, severity, message, viewport=None, route=None, element=None, evidence=None):
    payload = {
        "code": code,
        "severity": severity,
        "message": message,
        "viewport": viewport,
        "route": route,
        "element": element,
        "evidence": evidence or {},
    }
    return payload


def boxes_overlap(a, b):
    return not (a["right"] <= b["left"] or b["right"] <= a["left"] or a["bottom"] <= b["top"] or b["bottom"] <= a["top"])


def outside_viewport(box, viewport):
    return box.get("right", 0) > viewport["width"] or box.get("bottom", 0) > viewport["height"] or box.get("left", 0) < 0 or box.get("top", 0) < 0


def clipped(box, viewport):
    return box.get("visibleRatio", 1) < 0.9 or outside_viewport(box, viewport)


def critical_network_errors(page):
    errors = []
    for item in page.get("networkEvents") or []:
        status = item.get("status")
        if item.get("failed") or (isinstance(status, int) and status >= 500):
            errors.append(item)
    return errors


def critical_console_errors(page):
    errors = []
    ignored = [str(item) for item in page.get("ignoredConsoleErrorSubstrings") or []]
    for item in page.get("consoleEvents") or []:
        text = str(item.get("text", ""))
        if str(item.get("type", "")).lower() in CRITICAL_CONSOLE_TYPES and not any(pattern in text for pattern in ignored):
            errors.append(item)
    return errors


def evaluate_page(page, contract=None):
    contract = contract or {}
    viewport = page.get("viewport") or {}
    viewport_name = viewport.get("name")
    route = page.get("route")
    findings = []
    if page.get("blank"):
        findings.append(finding("BLANK_PAGE", "CRITICAL", "Page rendered blank.", viewport_name, route))
    if page.get("routeCrash") or page.get("pageErrors"):
        findings.append(finding("ROUTE_CRASH", "CRITICAL", "Route-level crash or page error captured.", viewport_name, route, evidence={"pageErrors": page.get("pageErrors") or []}))
    if page.get("document", {}).get("scrollWidth", 0) > viewport.get("width", 0) + 2:
        severity = "CRITICAL" if page.get("horizontalOverflowAffectsCriticalAction") else "IMPORTANT"
        findings.append(finding("HORIZONTAL_OVERFLOW", severity, "Document scroll width exceeds viewport width.", viewport_name, route, evidence={"document": page.get("document")}))
    if critical_network_errors(page) and page.get("requiredViewEmpty"):
        findings.append(finding("NETWORK_BREAKS_REQUIRED_VIEW", "CRITICAL", "Failed network request left a required view empty or broken.", viewport_name, route, evidence={"network": critical_network_errors(page)}))
    if critical_console_errors(page) and page.get("consoleErrorBreaksPage", True):
        findings.append(finding("CONSOLE_RUNTIME_ERROR", "CRITICAL", "Critical console/runtime error captured.", viewport_name, route, evidence={"console": critical_console_errors(page)}))

    elements = page.get("elements") or []
    for element in elements:
        severity = severity_for(element)
        box = element.get("box") or {}
        name = element.get("name") or element.get("role")
        if severity in {"CRITICAL", "IMPORTANT"}:
            if element.get("visible") is False:
                findings.append(finding("CRITICAL_ELEMENT_HIDDEN" if severity == "CRITICAL" else "IMPORTANT_ELEMENT_HIDDEN", severity, "Required element is hidden.", viewport_name, route, name, element))
            if element.get("enabled") is False and element.get("mustBeEnabled", False):
                findings.append(finding("CRITICAL_ELEMENT_DISABLED", severity, "Required enabled control is disabled.", viewport_name, route, name, element))
            if box and (box.get("width", 0) < 4 or box.get("height", 0) < 4):
                findings.append(finding("NEAR_ZERO_SIZE_CONTROL", severity, "Control is zero-size or nearly invisible.", viewport_name, route, name, element))
            if box and clipped(box, viewport):
                findings.append(finding("CRITICAL_ELEMENT_CLIPPED" if severity == "CRITICAL" else "IMPORTANT_ELEMENT_CLIPPED", severity, "Element is clipped or outside the viewport.", viewport_name, route, name, element))
            if element.get("requiresVisibleLabel") and not element.get("visibleLabel"):
                findings.append(finding("MISSING_VISIBLE_LABEL", severity, "Important control is missing a visible label.", viewport_name, route, name, element))
            if element.get("textTruncated") and element.get("truncationExtreme"):
                findings.append(finding("EXTREME_TEXT_TRUNCATION", severity, "Important text is extremely truncated.", viewport_name, route, name, element))
        if element.get("modal") and element.get("criticalActionClipped"):
            findings.append(finding("MODAL_CRITICAL_ACTION_CLIPPED", "CRITICAL", "Modal clips a critical action.", viewport_name, route, name, element))

    for index, left in enumerate(elements):
        if severity_for(left) != "CRITICAL" or not left.get("box") or left.get("visible") is False:
            continue
        for right in elements[index + 1 :]:
            if severity_for(right) != "CRITICAL" or not right.get("box") or right.get("visible") is False:
                continue
            if boxes_overlap(left["box"], right["box"]):
                findings.append(finding("CRITICAL_ELEMENT_OVERLAP", "CRITICAL", "Critical interactive elements overlap.", viewport_name, route, "%s/%s" % (left.get("name"), right.get("name")), {"left": left, "right": right}))

    for issue in page.get("cosmeticIssues") or []:
        findings.append(finding(issue.get("code", "COSMETIC_ISSUE"), "COSMETIC", issue.get("message", "Cosmetic issue."), viewport_name, route, issue.get("element"), issue))

    if viewport_name == "mobile" and page.get("catastrophicMobileBreakage"):
        severity = "CRITICAL" if contract.get("responsiveRequired", False) else "IMPORTANT"
        findings.append(finding("MOBILE_CATASTROPHIC_BREAKAGE", severity, "Mobile viewport has catastrophic layout breakage.", viewport_name, route))
    if viewport_name == "mobile" and page.get("minorMobileImperfection"):
        findings.append(finding("MOBILE_MINOR_IMPERFECTION", "COSMETIC", "Minor mobile imperfection recorded.", viewport_name, route))
    return findings


def evaluate_visual_evidence(evidence, contract=None):
    contract = contract or {}
    pages = evidence.get("pages") or []
    findings = []
    for page in pages:
        findings.extend(evaluate_page(page, contract))
    blocking = [item for item in findings if item["severity"] in SEVERITY_BLOCKS]
    result = {
        "schemaVersion": 1,
        "visualQaVersion": VISUAL_QA_VERSION,
        "status": "FAIL" if blocking else "PASS",
        "viewportSet": evidence.get("viewportSet") or VIEWPORTS,
        "testedSystem": evidence.get("testedSystem", ""),
        "pagesTested": len(pages),
        "screenshotRefs": evidence.get("screenshotRefs") or [],
        "findings": findings,
        "blockingFindings": blocking,
        "nonBlockingFindings": [item for item in findings if item["severity"] not in SEVERITY_BLOCKS],
        "summary": {
            "criticalFindings": len([item for item in findings if item["severity"] == "CRITICAL"]),
            "importantFindings": len([item for item in findings if item["severity"] == "IMPORTANT"]),
            "cosmeticFindings": len([item for item in findings if item["severity"] == "COSMETIC"]),
            "screenshots": len(evidence.get("screenshotRefs") or []),
            "viewports": len({(page.get("viewport") or {}).get("name") for page in pages}),
        },
    }
    return result


def run_visual_qa(adapter_manifest_path, output_dir, contract_path=None, timeout_seconds=180, runtime_env=None):
    adapter_manifest_path = Path(adapter_manifest_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = read_json(adapter_manifest_path)
    evidence_path = output_dir / "visual-qa-browser-evidence.json"
    command = manifest.get("command")
    if not isinstance(command, list) or not command:
        raise VisualQaError("Visual QA adapter command must be a non-empty list.")
    env = dict(**os_environ(), VISUAL_QA_EVIDENCE_PATH=str(evidence_path), VISUAL_QA_OUTPUT_DIR=str(output_dir))
    env.update(runtime_env or {})
    execution = run_command(command, adapter_manifest_path.parent, timeout_seconds, env=env)
    if execution["status"] != "PASS":
        result = {"schemaVersion": 1, "visualQaVersion": VISUAL_QA_VERSION, "status": "BLOCKED", "adapterExecution": execution, "findings": [], "blockingFindings": [], "summary": {}}
    else:
        evidence = read_json(evidence_path)
        contract = read_json(contract_path) if contract_path else {}
        result = evaluate_visual_evidence(evidence, contract)
        result["adapterExecution"] = execution
    write_json(output_dir / "visual-qa-result.json", result)
    return result


def os_environ():
    import os

    return os.environ.copy()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence")
    parser.add_argument("--contract")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    evidence = read_json(args.evidence)
    contract = read_json(args.contract) if args.contract else {}
    result = evaluate_visual_evidence(evidence, contract)
    write_json(args.output, result)
    print("VISUAL_QA = %s" % result["status"])
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
