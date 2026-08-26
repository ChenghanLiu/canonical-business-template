#!/usr/bin/env python3
"""Conversion Validator v1.

Static/report-oriented validation for converted Golden Master customer projects.
The validator is intentionally transparent and conservative: strong broken
contracts are FAIL; heuristics are WARNING or MANUAL_REVIEW.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    import customer_facing_term_scan
    import java_layer_mixing_scan
    import route_nav_role_scan
    import action_traceability_scan
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import customer_facing_term_scan
    import java_layer_mixing_scan
    import route_nav_role_scan
    import action_traceability_scan


VALIDATOR_VERSION = "1"
STATUSES = ["PASS", "WARNING", "FAIL", "SKIPPED", "MANUAL_REVIEW"]
OVERALL_FAIL = "FAIL"
OVERALL_MANUAL = "MANUAL_REVIEW_REQUIRED"
OVERALL_WARN = "PASS_WITH_WARNINGS"
OVERALL_PASS = "PASS"
SKIP_PARTS = {".git", "node_modules", "dist", "build", "target", "reports", "coverage"}
TEXT_EXTS = {".java", ".vue", ".ts", ".js", ".sql", ".md", ".yml", ".yaml", ".json"}
GENERIC_SEEDS = [
    "Shared Equipment Kit",
    "Flexible Service Space",
    "Guided Service Session",
    "Demo Resource A",
    "Demo Resource B",
    "Reusable Operations Template",
    "Comprehensive Operations Platform",
]
CUSTOMER_TERMS = [
    "Resource",
    "Resources",
    "persisted",
    "MySQL",
    "API",
    "RBAC",
    "CRUD",
    "backend",
    "frontend",
    "workflow entry point",
    "configurable resource",
    "Operations Template",
    "reference implementation",
]
MANUAL_VISUAL_CHECKLIST = [
    "Homepage 5-second test",
    "Dashboard metric type correctness",
    "Account center composition",
    "Operational workspace ergonomics",
    "Media richness and placeholder quality",
    "Mobile layout at narrow viewport",
    "Duplicated CTA/nav semantics",
]
OWNER_RENDER_ALIASES = {
    "BANNER": ["banner", "banners", "activeBanner"],
    "ANNOUNCEMENT": ["announcement", "announcements"],
    "USER": ["avatar", "AccountProfile"],
}


def rel(project, path):
    return str(path.relative_to(project))


def rel_or_abs(root, path):
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def iter_files(project, exts=None):
    for path in sorted(project.glob("**/*")):
        if not path.is_file():
            continue
        try:
            r = path.relative_to(project)
        except ValueError:
            continue
        if any(part in SKIP_PARTS for part in r.parts):
            continue
        if exts and path.suffix not in exts:
            continue
        yield path


def line_findings(project, files, pattern, label):
    findings = []
    rx = re.compile(pattern, re.IGNORECASE)
    for path in files:
        for i, line in enumerate(read_text(path).splitlines(), 1):
            if rx.search(line):
                findings.append({"file": rel(project, path), "line": i, "label": label, "text": line.strip()[:180]})
    return findings


def make_check(status, summary, findings=None, metrics=None, recommendations=None):
    return {
        "status": status,
        "summary": summary,
        "findings": findings or [],
        "metrics": metrics or {},
        "recommendations": recommendations or [],
    }


def status_rank(status):
    return {"FAIL": 4, "MANUAL_REVIEW": 3, "WARNING": 2, "SKIPPED": 1, "PASS": 0}.get(status, 0)


def determine_overall(checks):
    statuses = []
    for value in checks.values():
        if isinstance(value, dict) and "status" in value:
            statuses.append(value["status"])
    if "FAIL" in statuses:
        return OVERALL_FAIL
    if "MANUAL_REVIEW" in statuses:
        return OVERALL_MANUAL
    if "WARNING" in statuses:
        return OVERALL_WARN
    return OVERALL_PASS


def likely_rendered_line(line):
    stripped = line.strip()
    if not stripped or stripped.startswith("//") or stripped.startswith("*") or stripped.startswith("import "):
        return False
    if "<template" in stripped or "</template" in stripped:
        return False
    if re.search(r"(title|label|description|placeholder|action-label|message|body|name|subtitle)\s*[:=]", stripped, re.I):
        return True
    if re.search(r">\s*[^<{]+(Resource|Resources|CRUD|RBAC|API|backend|frontend|Operations Template)[^<{]*\s*<", stripped):
        return True
    if re.search(r"['\"][^'\"]*(Resource|Resources|CRUD|RBAC|API|backend|frontend|Operations Template)[^'\"]*['\"]", stripped):
        return True
    return False


def check_customer_copy(project):
    files = list(customer_facing_term_scan.iter_files(project))
    findings = []
    for path in files:
        rel_name = rel(project, path)
        dev = customer_facing_term_scan.is_dev_context(Path(rel_name))
        for i, line in enumerate(read_text(path).splitlines(), 1):
            low = line.lower()
            if "<template" in low or "</template" in low:
                continue
            for term in CUSTOMER_TERMS:
                if term.lower() in low:
                    rendered = likely_rendered_line(line)
                    if dev:
                        severity = "INFO"
                    elif rendered:
                        severity = "WARNING"
                    else:
                        severity = "INFO"
                    findings.append({"file": rel_name, "line": i, "term": term, "severity": severity, "renderedEvidence": rendered, "text": line.strip()[:180]})
                    break
    rendered_count = len([f for f in findings if f["severity"] == "WARNING"])
    status = "WARNING" if rendered_count else "PASS"
    return make_check(status, "%s suspicious rendered customer-copy terms" % rendered_count, findings[:120], {"totalFindings": len(findings), "renderedWarnings": rendered_count})


def check_generic_seed(project):
    files = []
    for pattern in ["backend/src/main/resources/db/migration/**/*", "frontend/src/config/**/*", "frontend/src/views/**/*", "README.md"]:
        files.extend([p for p in project.glob(pattern) if p.is_file()])
    findings = []
    for seed in GENERIC_SEEDS:
        for finding in line_findings(project, files, re.escape(seed), seed):
            file_name = finding["file"]
            if file_name.startswith("frontend/src/views/") or file_name.startswith("frontend/src/config/"):
                finding["severity"] = "FAIL"
                finding["message"] = "Generic template text appears in a likely rendered/customer navigation surface"
            elif "/db/migration/" in file_name:
                finding["severity"] = "WARNING"
                finding["message"] = "Generic seed text remains in database migrations; verify it is rewritten or not customer-visible"
            else:
                finding["severity"] = "INFO"
                finding["message"] = "Generic template text appears in documentation or non-rendered metadata"
            findings.append(finding)
    status = "FAIL" if any(f["severity"] == "FAIL" for f in findings) else "WARNING" if findings else "PASS"
    return make_check(status, "Generic seed leakage findings: %s" % len(findings), findings[:80])


def check_architecture(project):
    layer_results = java_layer_mixing_scan.scan(project)
    findings = []
    for file_name, severity, hits in layer_results:
        status = "FAIL" if severity == "HIGH_RISK" else "WARNING" if severity == "REVIEW" else "PASS"
        findings.append({"file": file_name, "severity": severity, "layers": hits, "status": status})
    monolith = []
    for path in iter_files(project, {".java"}):
        name = path.name.lower()
        if name in {"customerdomain.java", "skidomain.java", "everythingservice.java", "allservices.java"}:
            monolith.append({"file": rel(project, path), "severity": "HIGH_RISK"})
    feature_dirs = []
    java_root = project / "backend/src/main/java"
    if java_root.exists():
        for path in java_root.glob("**"):
            if path.is_dir() and path.name.lower() in {"venue", "reservation", "coach", "equipment", "ticket", "member", "order", "booking"}:
                feature_dirs.append(rel(project, path))
    status = "FAIL" if monolith or any(f["severity"] == "HIGH_RISK" for f in findings) else "WARNING" if any(f["severity"] == "REVIEW" for f in findings) else "PASS"
    return make_check(status, "Architecture scan found %s layer findings and %s feature dirs" % (len(findings), len(feature_dirs)), findings + monolith, {"featureDirectories": feature_dirs})


def parse_route_inventory(project):
    router_files = list((project / "frontend/src/router").glob("**/*.ts")) if (project / "frontend/src/router").exists() else []
    routes = []
    for path in router_files:
        lines = read_text(path).splitlines()
        for i, line in enumerate(lines, 1):
            path_match = re.search(r"path\s*:\s*['\"]([^'\"]+)['\"]", line)
            if not path_match:
                continue
            window = "\n".join(lines[max(0, i - 3):min(len(lines), i + 4)])
            perm_match = re.search(r"permission\s*:\s*['\"]([^'\"]+)['\"]", window)
            capability_match = re.search(r"capability\s*:\s*['\"]([^'\"]+)['\"]", window)
            auth = "auth: true" in window
            routes.append({"file": rel(project, path), "line": i, "path": path_match.group(1), "permission": perm_match.group(1) if perm_match else None, "capability": capability_match.group(1) if capability_match else None, "auth": auth})
    return routes


def parse_nav_inventory(project):
    files = list((project / "frontend/src/config").glob("**/*.ts")) if (project / "frontend/src/config").exists() else []
    nav = []
    for path in files:
        lines = read_text(path).splitlines()
        for i, line in enumerate(lines, 1):
            if "path:" not in line or "label:" not in line:
                continue
            label = re.search(r"label\s*:\s*['\"]([^'\"]+)['\"]", line)
            route = re.search(r"path\s*:\s*['\"]([^'\"]+)['\"]", line)
            perm = re.search(r"permission\s*:\s*['\"]([^'\"]+)['\"]", line)
            cap = re.search(r"capability\s*:\s*['\"]([^'\"]+)['\"]", line)
            nav.append({"file": rel(project, path), "line": i, "label": label.group(1) if label else None, "path": route.group(1) if route else None, "permission": perm.group(1) if perm else None, "capability": cap.group(1) if cap else None})
    return nav


def check_routes_nav_roles(project):
    routes = parse_route_inventory(project)
    nav = parse_nav_inventory(project)
    findings = []
    route_by_path = {r["path"]: r for r in routes}
    for item in nav:
        if item["permission"] and item["path"]:
            route = route_by_path.get(item["path"].strip("/"))
            route2 = route_by_path.get(item["path"])
            target = route or route2
            if target and target.get("permission") and target["permission"] != item["permission"]:
                findings.append({"severity": "WARNING", "message": "Nav permission differs from route permission", "nav": item, "route": target})
            if target and target.get("capability") and item.get("capability") != target.get("capability"):
                findings.append({"severity": "WARNING", "message": "Nav capability differs from route capability", "nav": item, "route": target})
    role_surface_paths = {"account", "feedback", "tasks", "reviews", "notifications"}
    for route in routes:
        if route["path"] in role_surface_paths and not route.get("capability"):
            findings.append({"severity": "WARNING", "message": "Role-specific route lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "route": route})
    for item in nav:
        if item.get("path") in {"/account", "/feedback", "/tasks", "/reviews", "/notifications"} and not item.get("capability"):
            findings.append({"severity": "WARNING", "message": "Role-specific nav item lacks capability metadata for NO CAPABILITY -> NO SURFACE checks", "nav": item})
    unguarded_business = []
    for route in routes:
        if route["path"] in {"reviewer", "my-reservations"} and not route["permission"]:
            unguarded_business.append(route)
    findings.extend({"severity": "FAIL", "message": "Business-role route lacks permission", "route": r} for r in unguarded_business)
    super_findings = []
    for path in iter_files(project, {".vue", ".ts", ".js"}):
        text = read_text(path)
        for i, line in enumerate(text.splitlines(), 1):
            if "ADMIN" in line and re.search(r"MEMBER|USER|COACH|REVIEWER", line):
                super_findings.append({"file": rel(project, path), "line": i, "severity": "MANUAL_REVIEW", "text": line.strip()[:180]})
    status = "FAIL" if any(f.get("severity") == "FAIL" for f in findings) else "WARNING" if findings else "MANUAL_REVIEW"
    return make_check(status, "Routes: %s, nav items: %s" % (len(routes), len(nav)), findings + super_findings[:40], {"routes": routes, "nav": nav})


def check_dead_surface_spec(project, spec_root):
    roots = [root for root in [spec_root, project / "requirement-workflow"] if root and root.exists()]
    if not roots:
        return make_check("SKIPPED", "No spec or workflow artifact root available")
    hits = []
    for root in roots:
        for path in iter_files(root, TEXT_EXTS):
            text = read_text(path)
            if re.search(r"NO\s+CAPABILITY\s*(?:->|→)\s*NO\s+SURFACE|DEAD_SURFACE", text, re.I):
                hits.append(rel_or_abs(root, path))
    status = "PASS" if hits else "WARNING"
    return make_check(status, "Dead-surface policy references: %s" % len(hits), [{"file": hit} for hit in sorted(set(hits))[:40]], recommendations=[
        "Document NO CAPABILITY -> NO SURFACE / DEAD_SURFACE expectations in ROLE_SURFACE_MATRIX.md or productization artifacts."
    ] if not hits else [])


def find_spec_file(spec_root, names):
    if not spec_root:
        return None
    if spec_root.is_file() and spec_root.name in names:
        return spec_root
    for name in names:
        matches = list(spec_root.glob("**/" + name))
        if matches:
            return matches[0]
    return None


def parse_actions(actions_file):
    if not actions_file or not actions_file.exists():
        return []
    rows = []
    headers = None
    for raw in read_text(actions_file).splitlines():
        line = raw.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip().strip("`") for c in line.strip("|").split("|")]
        if not cells:
            continue
        if all(re.match(r"^:?-{3,}:?$", c) for c in cells):
            continue
        lower = [c.lower() for c in cells]
        if "action" in lower:
            headers = lower
            continue
        if headers and len(cells) >= len(headers):
            idx = headers.index("action")
            value = cells[idx].strip()
            if value:
                rows.append(value)
    if rows:
        return sorted(set(rows))
    return action_traceability_scan.load_actions(actions_file)


def evidence_files(project, action):
    needles = action_traceability_scan.candidates(action)
    buckets = {"endpoint": [], "service": [], "frontendCall": [], "uiControl": [], "test": []}
    for path in iter_files(project, TEXT_EXTS):
        text = read_text(path)
        low = text.lower()
        if not any(n.lower() in low for n in needles):
            continue
        r = rel(project, path)
        if path.suffix == ".java" and ("@PostMapping" in text or "@PutMapping" in text or "@DeleteMapping" in text or "@PatchMapping" in text):
            buckets["endpoint"].append(r)
        if path.suffix == ".java" and ("@Service" in text or "status =" in text or ".save(" in text):
            buckets["service"].append(r)
        if path.suffix in {".vue", ".ts", ".js"} and re.search(r"http\.(post|put|delete|patch)|fetch\(", text):
            buckets["frontendCall"].append(r)
        if path.suffix == ".vue" and re.search(r"<el-button|<button|@click", text):
            buckets["uiControl"].append(r)
        if "src/test" in r or r.endswith("_test.py") or r.endswith(".spec.ts"):
            buckets["test"].append(r)
    return {k: sorted(set(v))[:8] for k, v in buckets.items()}


def check_actions(project, spec_root):
    actions_file = find_spec_file(spec_root, ["ROLE_ACTION_MATRIX.md"])
    actions = parse_actions(actions_file)
    if not actions:
        return make_check("SKIPPED", "No ROLE_ACTION_MATRIX.md actions parsed", [], {"actionsFile": str(actions_file) if actions_file else None})
    findings = []
    hard_fail = False
    for action in actions:
        ev = evidence_files(project, action)
        has_backend = bool(ev["endpoint"] or ev["service"])
        has_ui = bool(ev["frontendCall"] or ev["uiControl"])
        if ev["endpoint"] and ev["service"] and ev["frontendCall"] and ev["uiControl"]:
            action_status = "COMPLETE_EVIDENCE"
        elif has_backend and not has_ui:
            action_status = "BACKEND_ONLY"
            hard_fail = True
        elif has_ui and not has_backend:
            action_status = "UI_ONLY"
        elif has_backend or has_ui:
            action_status = "PARTIAL"
        else:
            action_status = "MISSING"
        if action_status == "BACKEND_ONLY":
            hard_fail = True
        findings.append({"action": action, "actionStatus": action_status, "evidence": ev})
    status = "FAIL" if hard_fail else "WARNING" if any(f["actionStatus"] != "COMPLETE_EVIDENCE" for f in findings) else "PASS"
    return make_check(status, "Action traceability checked %s actions" % len(actions), findings)


def load_manifest(project, spec_root):
    candidates = [project / "conversion-validation.yaml", project / "conversion-validation.yml"]
    if spec_root:
        candidates.extend([spec_root / "conversion-validation.yaml", spec_root / "conversion-validation.yml"])
    for path in candidates:
        if path.exists():
            return parse_simple_manifest(path), str(path)
    return {"features": {}}, None


def parse_simple_manifest(path):
    # Tiny manifest reader for the documented v1 shape. Uses PyYAML when present,
    # otherwise supports feature names plus ownerType/slots/endpoint hints.
    try:
        import yaml
        data = yaml.safe_load(read_text(path)) or {}
        return data
    except Exception:
        pass
    data = {"features": {}}
    current = None
    current_section = None
    for raw in read_text(path).splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        feature_match = re.match(r"\s{2}([A-Za-z0-9_-]+):\s*$", line)
        section_match = re.match(r"\s{4}([A-Za-z0-9_-]+):\s*$", line)
        kv_match = re.match(r"\s{4}([A-Za-z0-9_-]+):\s*(.+)$", line)
        nested_kv = re.match(r"\s{6}([A-Za-z0-9_-]+):\s*(.+)$", line)
        list_item = re.match(r"\s{8}-\s*(.+)$", line)
        if line.strip() == "features:":
            continue
        if feature_match:
            current = feature_match.group(1)
            data["features"][current] = {}
            current_section = None
        elif section_match and current:
            current_section = section_match.group(1)
            data["features"][current][current_section] = {}
        elif kv_match and current:
            key, value = kv_match.groups()
            data["features"][current][key] = coerce_manifest_value(value)
        elif nested_kv and current and current_section:
            key, value = nested_kv.groups()
            data["features"][current][current_section][key] = coerce_manifest_value(value)
        elif list_item and current and current_section:
            section = data["features"][current].setdefault(current_section, {})
            section.setdefault("slots", []).append(coerce_manifest_value(list_item.group(1)))
    return data


def coerce_manifest_value(value):
    value = value.strip().strip("'\"")
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    return value


def infer_media_features(project):
    text = "\n".join(read_text(p) for p in iter_files(project, {".vue", ".ts", ".java"}))
    features = {}
    owner_types = sorted(set(re.findall(r"owner-type=['\"]([A-Z_]+)['\"]", text) + re.findall(r"ownerType['\"]?\s*[:,]\s*['\"]([A-Z_]+)['\"]", text)))
    for owner in owner_types:
        name = owner.lower()
        features[name] = {"required": False, "customerVisible": owner in {"BANNER", "ANNOUNCEMENT", "VENUE", "USER"}, "media": {"ownerType": owner}}
    for owner in ["BANNER", "ANNOUNCEMENT", "USER", "VENUE"]:
        features.setdefault(owner.lower(), {"required": False, "customerVisible": True, "media": {"ownerType": owner}})
    return features


def feature_stage(project, owner_type, slots):
    all_java = "\n".join(read_text(p) for p in iter_files(project, {".java"}))
    frontend_files = list(iter_files(project, {".vue", ".ts", ".js"}))
    aliases = [owner_type]
    aliases.extend(OWNER_RENDER_ALIASES.get(owner_type, []))
    upload_ui = False
    public_read = False
    render = False
    render_files = []
    for path in frontend_files:
        text = read_text(path)
        has_owner = owner_type in text
        if has_owner and "EntityMediaEditor" in text:
            upload_ui = True
        if has_owner and ("listPublicMedia" in text or ("ownerType=%s" % owner_type) in text):
            public_read = True
        has_render_alias = any(alias in text for alias in aliases)
        if has_render_alias and re.search(r"<img|publicUrl|listPublicMedia|\\.media", text):
            render = True
            render_files.append(rel(project, path))
        if owner_type == "VENUE" and "venue.media" in text and "<img" in text:
            render = True
            render_files.append(rel(project, path))
    media_api = any("/api/media" in read_text(p) for p in frontend_files) and "saveAsset" in all_java
    binding = ('case "%s"' % owner_type) in all_java or ("case \"%s\" ->" % owner_type) in all_java
    public_list_call = 'publicList("%s"' % owner_type
    public_media_call = 'publicMedia("%s"' % owner_type
    owned_frontend_read = any(
        (
            "listOwnedMedia('%s'" % owner_type in read_text(p)
            or 'listOwnedMedia("%s"' % owner_type in read_text(p)
            or 'owner-type="%s"' % owner_type in read_text(p)
            or "owner-type='%s'" % owner_type in read_text(p)
        )
        for p in frontend_files
    )
    owned_backend_read = 'anyMedia("%s"' % owner_type in all_java or 'listOwned("%s"' % owner_type in all_java
    public_read = public_read or (public_list_call in all_java) or (public_media_call in all_java)
    if not public_read and owned_frontend_read and owned_backend_read:
        public_read = True
    if owner_type == "USER":
        public_read = public_read or any(("listOwnedMedia('USER'" in read_text(p) or 'listOwnedMedia("USER"' in read_text(p)) for p in frontend_files)
    return {
        "uploadUi": "PASS" if upload_ui else "FAIL",
        "mediaApi": "PASS" if media_api else "UNKNOWN",
        "ownerBinding": "PASS" if binding else "FAIL",
        "publicRead": "PASS" if public_read else "FAIL",
        "customerRender": "PASS" if render else "FAIL",
        "renderFiles": sorted(set(render_files))[:8],
        "slots": slots,
    }


def check_feature_media_wiring(project, spec_root):
    manifest, manifest_path = load_manifest(project, spec_root)
    features = infer_media_features(project)
    features.update(manifest.get("features", {}) or {})
    findings = []
    hard_fail = False
    for name, cfg in sorted(features.items()):
        media = cfg.get("media") or {}
        owner = media.get("ownerType") or media.get("owner_type") or name.upper()
        slots = media.get("slots") or ([media.get("slot")] if media.get("slot") else [])
        stage = feature_stage(project, owner, slots)
        customer_visible = bool(cfg.get("customerVisible", owner in {"BANNER", "ANNOUNCEMENT", "VENUE", "USER"}))
        required = bool(cfg.get("required", False))
        if stage["uploadUi"] == "PASS" and stage["ownerBinding"] == "PASS" and stage["customerRender"] == "FAIL" and customer_visible:
            feature_status = "MEDIA_STORED_BUT_NOT_RENDERED"
            if owner in {"BANNER", "ANNOUNCEMENT"} or required:
                hard_fail = True
        elif stage["uploadUi"] == "FAIL" and stage["ownerBinding"] == "PASS":
            feature_status = "BACKEND_CAPABILITY_UI_MISSING"
            if owner == "USER" or required:
                hard_fail = True
        elif all(stage[k] == "PASS" for k in ["uploadUi", "mediaApi", "ownerBinding", "publicRead", "customerRender"]):
            feature_status = "COMPLETE_EVIDENCE"
        else:
            feature_status = "PARTIAL"
        findings.append({"feature": name, "ownerType": owner, "customerVisible": customer_visible, "required": required, "featureStatus": feature_status, "stages": stage})
    status = "FAIL" if hard_fail else "WARNING" if any(f["featureStatus"] != "COMPLETE_EVIDENCE" for f in findings) else "PASS"
    return make_check(status, "Feature/media wiring checked %s features" % len(findings), findings, {"manifest": manifest_path})


def check_feature_completeness(project, spec_root, wiring_check):
    paths = []
    for root in [project, spec_root]:
        if root and root.exists():
            paths.extend(root.glob("**/FEATURE_COMPLETENESS_REPORT.md"))
    findings = []
    for path in paths:
        text = read_text(path)
        for feature in wiring_check.get("findings", []):
            if re.search(feature["feature"], text, re.I) and re.search(r"COMPLETE|Implemented", text, re.I) and feature["featureStatus"] != "COMPLETE_EVIDENCE":
                findings.append({"file": str(path), "feature": feature["feature"], "declared": "COMPLETE/Implemented", "validatorEvidence": feature["featureStatus"], "severity": "FAIL"})
    status = "FAIL" if findings else "PASS"
    return make_check(status, "Feature completeness mismatches: %s" % len(findings), findings)


def check_spec_traceability(project, spec_root):
    if not spec_root:
        return make_check("SKIPPED", "No spec path supplied")
    names = ["ROLE_ACTION_MATRIX.md", "ROLE_SURFACE_MATRIX.md", "WORKFLOW_SPEC.md", "FEATURE_COMPLETENESS_REPORT.md", "PAGE_MAP.md", "ACCEPTANCE_TESTS.md", "customer-spec.yaml"]
    findings = []
    present = []
    missing = []
    for name in names:
        found = find_spec_file(spec_root, [name])
        if found:
            present.append(str(found))
        else:
            missing.append(name)
            findings.append({"artifact": name, "severity": "WARNING", "message": "Spec artifact not found"})
    req_ids = []
    for path in iter_files(spec_root, TEXT_EXTS):
        req_ids.extend(re.findall(r"\bREQ[-_][A-Za-z0-9_-]+\b", read_text(path)))
    impl_text = "\n".join(read_text(p) for p in iter_files(project, TEXT_EXTS))
    req_missing = sorted({r for r in req_ids if r not in impl_text})
    for req in req_missing[:40]:
        findings.append({"requirementId": req, "severity": "MANUAL_REVIEW", "message": "REQ id not found in implementation text"})
    status = "WARNING" if missing else "PASS"
    if req_missing:
        status = "MANUAL_REVIEW"
    return make_check(status, "Spec artifacts present: %s/%s" % (len(present), len(names)), findings, {"present": present, "missing": missing, "reqIds": sorted(set(req_ids))})


def check_executive_chart_required(project):
    findings = []
    ui_dna = project / "frontend/src/config/uiDna.ts"
    chart_component = project / "frontend/src/components/dashboard/DashboardChart.vue"
    dashboard_view = project / "frontend/src/views/admin/DashboardView.vue"
    analytics_runtime = project / "backend/src/main/java/com/example/ops/model/DashboardAnalyticsRuntime.java"
    repositories = project / "backend/src/main/java/com/example/ops/model/Repositories.java"

    ui_text = read_text(ui_dna)
    executive_has_chart = bool(re.search(r"EXECUTIVE\s*:\s*\[[^\]]*(TREND_CHART|COMPARISON_CHART|DISTRIBUTION_CHART)", ui_text, re.S))
    backend_has_runtime = analytics_runtime.exists() and "DashboardAnalyticsService" in read_text(analytics_runtime)
    backend_has_grouping = "group by" in read_text(repositories).lower()
    frontend_has_component = chart_component.exists() and "chart.js" in read_text(chart_component)
    dashboard_uses_payload = "analyticsCharts" in read_text(dashboard_view) and "DashboardChart" in read_text(dashboard_view)

    if not executive_has_chart:
        findings.append({"contract": "EXECUTIVE_CHART_REQUIRED", "severity": "FAIL", "message": "EXECUTIVE dashboard sections do not include a chart section"})
    if not backend_has_runtime:
        findings.append({"contract": "EXECUTIVE_CHART_REQUIRED", "severity": "FAIL", "message": "Backend dashboard analytics runtime not found"})
    if not backend_has_grouping:
        findings.append({"contract": "EXECUTIVE_CHART_REQUIRED", "severity": "FAIL", "message": "No repository grouping evidence found for real aggregation"})
    if not frontend_has_component:
        findings.append({"contract": "EXECUTIVE_CHART_REQUIRED", "severity": "FAIL", "message": "Reusable DashboardChart component using the approved chart library not found"})
    if not dashboard_uses_payload:
        findings.append({"contract": "EXECUTIVE_CHART_REQUIRED", "severity": "FAIL", "message": "Admin dashboard does not appear to render analytics payload through DashboardChart"})

    status = "FAIL" if findings else "PASS"
    return make_check(status, "EXECUTIVE_CHART_REQUIRED evidence: %s issue(s)" % len(findings), findings, {
        "executiveHasChartSection": executive_has_chart,
        "backendAnalyticsRuntime": backend_has_runtime,
        "backendGroupingQueries": backend_has_grouping,
        "frontendChartComponent": frontend_has_component,
        "dashboardUsesAnalyticsPayload": dashboard_uses_payload,
    })


def run_command(project, command, cwd):
    try:
        proc = subprocess.run(command, cwd=str(cwd), shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=240)
        return {"command": command, "cwd": str(cwd), "exitCode": proc.returncode, "outputTail": proc.stdout.decode("utf-8", "ignore")[-4000:]}
    except Exception as exc:
        return {"command": command, "cwd": str(cwd), "exitCode": -1, "outputTail": str(exc)}


def check_build_tests(project, run_build, run_tests, docker_ps):
    results = []
    if run_tests and (project / "backend/pom.xml").exists():
        results.append(run_command(project, "mvn test", project / "backend"))
    if run_build and (project / "frontend/package.json").exists():
        results.append(run_command(project, "npm run build", project / "frontend"))
    if docker_ps and (project / "docker-compose.yml").exists():
        results.append(run_command(project, "docker compose ps", project))
    if not results:
        return make_check("SKIPPED", "Build/test execution not requested")
    status = "FAIL" if any(r["exitCode"] != 0 for r in results) else "PASS"
    return make_check(status, "Executed %s optional commands" % len(results), results)


def check_visual_manual():
    return make_check("MANUAL_REVIEW", "Manual visual/product QA remains required", [{"item": item, "status": "MANUAL_REVIEW"} for item in MANUAL_VISUAL_CHECKLIST])


def render_markdown(report):
    lines = ["# Conversion Validation Report", "", "Validator version: `%s`" % report["validatorVersion"], "Project: `%s`" % report["project"], "Overall status: **%s**" % report["overallStatus"], ""]
    lines.append("## Summary")
    lines.append("")
    lines.append("| Area | Status | Summary |")
    lines.append("| --- | --- | --- |")
    for name, check in report["checks"].items():
        lines.append("| `%s` | %s | %s |" % (name, check.get("status"), str(check.get("summary", "")).replace("|", "\\|")))
    lines.append("")
    for name, check in report["checks"].items():
        lines.append("## %s" % name)
        lines.append("")
        lines.append("Status: **%s**" % check.get("status"))
        lines.append("")
        lines.append(str(check.get("summary", "")))
        findings = check.get("findings") or []
        if findings:
            lines.append("")
            lines.append("### Evidence")
            for item in findings[:80]:
                lines.append("- `%s`" % json.dumps(item, ensure_ascii=False, sort_keys=True))
        if check.get("recommendations"):
            lines.append("")
            lines.append("### Recommendations")
            for rec in check["recommendations"]:
                lines.append("- %s" % rec)
        lines.append("")
    lines.append("## Recommended Next Actions")
    lines.append("")
    if report["overallStatus"] == OVERALL_FAIL:
        lines.append("- Fix hard FAIL findings before declaring READY.")
    lines.append("- Resolve feature/media wiring failures where customer-visible write paths do not reach public render surfaces.")
    lines.append("- Run manual visual QA; static validation cannot judge visual quality.")
    return "\n".join(lines) + "\n"


def write_outputs(report, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "conversion-validation.json"
    md_path = output_dir / "conversion-validation.md"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    return json_path, md_path


def print_summary(report, json_path, md_path):
    print("Conversion Validator v1")
    print("")
    labels = [
        ("Customer Copy", "customerCopy"),
        ("Generic Seed Leakage", "genericSeedLeakage"),
        ("Architecture", "architecture"),
        ("Role Surface", "routeNavRole"),
        ("Dead Surface Policy", "deadSurfacePolicy"),
        ("Action Traceability", "actionTraceability"),
        ("Feature Wiring", "featureWiring"),
        ("Media Wiring", "mediaWiring"),
        ("Spec Traceability", "specTraceability"),
        ("Executive Charts", "executiveChartRequired"),
        ("Build/Test Hooks", "buildTestEvidence"),
        ("Visual QA", "visualQa"),
    ]
    for label, key in labels:
        print("%-26s %s" % (label, report["checks"][key]["status"]))
    print("")
    print("Overall: %s" % report["overallStatus"])
    print("JSON: %s" % json_path)
    print("Markdown: %s" % md_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Converted customer project path")
    parser.add_argument("--spec", type=Path, help="Normalized/productization spec directory or file")
    parser.add_argument("--output-dir", type=Path, help="Report output directory")
    parser.add_argument("--strict", action="store_true", help="Treat warnings more prominently in the overall summary")
    parser.add_argument("--run-build", action="store_true", help="Optionally run frontend build")
    parser.add_argument("--run-tests", action="store_true", help="Optionally run backend tests")
    parser.add_argument("--docker-ps", action="store_true", help="Optionally run non-destructive docker compose ps")
    args = parser.parse_args()
    project = args.project.resolve()
    spec = args.spec.resolve() if args.spec else None
    output_dir = (args.output_dir.resolve() if args.output_dir else project / "reports")
    if not project.exists():
        raise SystemExit("Project does not exist: %s" % project)

    checks = {}
    checks["customerCopy"] = check_customer_copy(project)
    checks["genericSeedLeakage"] = check_generic_seed(project)
    checks["architecture"] = check_architecture(project)
    checks["routeNavRole"] = check_routes_nav_roles(project)
    checks["deadSurfacePolicy"] = check_dead_surface_spec(project, spec)
    checks["actionTraceability"] = check_actions(project, spec)
    wiring = check_feature_media_wiring(project, spec)
    checks["featureWiring"] = wiring
    checks["mediaWiring"] = wiring
    checks["featureCompleteness"] = check_feature_completeness(project, spec, wiring)
    checks["specTraceability"] = check_spec_traceability(project, spec)
    checks["executiveChartRequired"] = check_executive_chart_required(project)
    checks["buildTestEvidence"] = check_build_tests(project, args.run_build, args.run_tests, args.docker_ps)
    checks["visualQa"] = check_visual_manual()
    overall = determine_overall(checks)
    if args.strict and overall == OVERALL_WARN:
        overall = OVERALL_MANUAL
    report = {
        "validatorVersion": VALIDATOR_VERSION,
        "project": str(project),
        "spec": str(spec) if spec else None,
        "overallStatus": overall,
        "statusModel": STATUSES,
        "overallRules": {
            "FAIL": "Any hard contract failure",
            "MANUAL_REVIEW_REQUIRED": "No hard failures, but manual review items remain",
            "PASS_WITH_WARNINGS": "Only warnings/skips remain",
            "PASS": "All automated checks pass and no manual gates are represented",
        },
        "checks": checks,
    }
    json_path, md_path = write_outputs(report, output_dir)
    print_summary(report, json_path, md_path)
    return 1 if overall == OVERALL_FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
