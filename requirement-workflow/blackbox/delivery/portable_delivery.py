#!/usr/bin/env python3
"""Deterministic packaging and fresh-restore verification for accepted demos."""

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

BLACKBOX_DIR = Path(__file__).resolve().parents[1]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

PROVIDER_DIR = BLACKBOX_DIR / "generation" / "provider"
if str(PROVIDER_DIR) not in sys.path:
    sys.path.insert(0, str(PROVIDER_DIR))

from boundary import (  # noqa: E402
    CUSTOMER_ROOT,
    FRONTEND_VERIFICATION_VERSION,
    assert_safe_customer_workspace,
    detect_backend_kind,
    run_command,
    verify_backend_build,
    verify_frontend_build,
    frontend_verification_passed,
)
from generation.demo_assets import check_assets, verify_served_assets, presentation_degraded
from workspace_config import DELIVERY_ROOT, RESTORE_ROOT


DELIVERY_VERSION = "black-box-portable-delivery-v1"
FINAL_STATUSES = {"PASS", "FAIL", "BLOCKED"}
FAILURE_OWNERS = {"CUSTOMER_DELIVERY", "FRAMEWORK", "ENVIRONMENT", "BOUNDARY"}

EXCLUDED_PARTS = {
    ".git", ".m2", ".idea", ".vscode", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "node_modules", "target", "dist", "build", ".venv", "venv", "__pycache__",
    "acceptance-evidence", "backend-acceptance", "browser-acceptance", "visual-qa",
    "repair-evidence", "repair-rounds", "requirement-workflow",
}
EXCLUDED_NAMES = {
    ".DS_Store", ".env", "generation-result.json", "portable-delivery-result.json",
    "delivery-manifest.json", "repair-result.json", "repair-prompt.md",
}
EXCLUDED_SUFFIXES = {".log", ".pyc", ".pyo"}
INTERNAL_NAME_MARKERS = (
    "acceptance-plan", "acceptance-adapter", "browser-evidence", "network-log",
    "console-log", "repair-evidence", "benchmark-report", "run-journal",
)
TEXT_SUFFIXES = {
    "", ".txt", ".md", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".conf", ".properties", ".xml", ".gradle", ".js", ".ts", ".jsx", ".tsx",
    ".vue", ".py", ".java", ".kt", ".sh", ".bat", ".ps1", ".env", ".example",
}
SOURCE_LITERAL_SUFFIXES = {".java", ".kt", ".js", ".ts", ".jsx", ".tsx", ".vue", ".py", ".gradle", ".ps1"}
SAFE_SECRET_VALUES = {
    "changeme", "change-me", "example", "placeholder", "demo", "test", "local",
    "your-api-key", "your-secret", "replace-me", "not-a-real-secret",
}


class DeliveryError(RuntimeError):
    """Base failure for Stage 7 delivery."""


class DeliveryBoundaryError(DeliveryError):
    """A source, archive, or restore boundary was violated."""


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_excluded(relative_path):
    path = PurePosixPath(str(relative_path).replace(os.sep, "/"))
    lowered_parts = {part.lower() for part in path.parts}
    name = path.name.lower()
    if lowered_parts.intersection({part.lower() for part in EXCLUDED_PARTS}):
        return True
    if name in {item.lower() for item in EXCLUDED_NAMES} or path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    return any(marker in name for marker in INTERNAL_NAME_MARKERS)


def delivery_paths(root):
    root = Path(root).resolve()
    files = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if is_excluded(relative):
            continue
        if path.is_symlink():
            raise DeliveryBoundaryError("symlinks are not permitted in portable delivery: %s" % relative.as_posix())
        if path.is_file() or path.is_dir():
            files.append((relative.as_posix(), path))
    return files


def delivery_files(root):
    return [(relative, path) for relative, path in delivery_paths(root) if path.is_file()]


def functional_source_hash(root):
    digest = hashlib.sha256()
    paths = delivery_paths(root)
    files = [(relative, path) for relative, path in paths if path.is_file()]
    for relative, path in files:
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\0")
    # File paths already imply their ancestors. Empty source directories can
    # independently affect builds and must also survive the identity boundary.
    for relative, path in paths:
        if path.is_dir() and not any(name.startswith(relative + "/") for name, _ in files):
            digest.update(b"DIRECTORY\0" + relative.encode("utf-8") + b"/\0")
    return digest.hexdigest()


def acceptance_gate(stage3, stage4, stage5, stage6=None):
    checks = {
        "stage3": (stage3 or {}).get("status"),
        "stage4": (stage4 or {}).get("status"),
        "stage5": (stage5 or {}).get("status"),
    }
    if stage6 is not None:
        checks["stage6"] = stage6.get("status")
    non_pass = {name: status for name, status in checks.items() if status != "PASS"}
    return {"status": "PASS" if not non_pass else "BLOCKED", "checks": checks, "nonPass": non_pass}


def likely_text(path):
    return path.suffix.lower() in TEXT_SUFFIXES or path.name in {"Dockerfile", "Makefile"}


def scan_hygiene(root):
    import re

    secret_patterns = [
        ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
        ("provider-key", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b")),
    ]
    assignment = r"(?i)\b(api[_-]?key|secret|token|password)\b[ \t]*[:=][ \t]*"
    # Source identifiers/calls are expressions; configuration also permits bare values.
    source_assignments = [
        re.compile(assignment + r'''(['"`])([^'"`\r\n]{8,})\2'''),
        re.compile(assignment + r"([0-9]{8,})(?![\w.])"),
    ]
    config_assignment = re.compile(assignment + r"['\"]?([^\s,'\"#]{8,})")
    reference_only = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*|\{[A-Za-z_][A-Za-z0-9_.-]*(?::[-]?)?\})")
    secret_findings = []
    path_findings = []
    for relative, path in delivery_files(root):
        if not likely_text(path) or path.stat().st_size > 2 * 1024 * 1024:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        assignments = source_assignments if path.suffix.lower() in SOURCE_LITERAL_SUFFIXES else [config_assignment]
        for kind, pattern in secret_patterns + [("credential-assignment", p) for p in assignments]:
            for match in pattern.finditer(text):
                value = match.group(match.lastindex or 0).strip("'\"").lower()
                if kind == "credential-assignment" and reference_only.fullmatch(value):
                    continue
                if any(safe in value for safe in SAFE_SECRET_VALUES):
                    continue
                secret_findings.append({"path": relative, "kind": kind, "line": text.count("\n", 0, match.start()) + 1})
        for marker in ("/Users/", "/home/", "C:\\Users\\"):
            if marker in text:
                path_findings.append({"path": relative, "marker": marker})
    return {
        "secretScanStatus": "PASS" if not secret_findings else "FAIL",
        "pathPortabilityStatus": "PASS" if not path_findings else "FAIL",
        "secretFindings": secret_findings,
        "pathFindings": path_findings,
    }


def audit_customer_content(root):
    files = [relative for relative, _ in delivery_files(root)]
    top_level = sorted({PurePosixPath(item).parts[0] for item in files})
    leaked = [item for item in files if is_excluded(item)]
    return {
        "status": "PASS" if files and not leaked else "FAIL",
        "fileCount": len(files),
        "includedTopLevelComponents": top_level,
        "forbiddenEntries": leaked,
    }


def validate_readme(root):
    candidates = [path for path in Path(root).iterdir() if path.is_file() and path.name.lower().startswith("readme")]
    if not candidates:
        return {"status": "FAIL", "reason": "Customer delivery has no top-level README."}
    text = candidates[0].read_text(encoding="utf-8", errors="replace").lower()
    checks = {
        "prerequisitesOrSetup": any(term in text for term in ("prerequisite", "requirement", "install", "docker")),
        "startup": any(term in text for term in ("start", "docker compose up", "npm run", "mvn spring-boot")),
        "access": any(term in text for term in ("http://", "https://", "frontend", "browser")),
        "shutdown": any(term in text for term in ("stop", "shutdown", "docker compose down")),
    }
    return {"status": "PASS" if all(checks.values()) else "FAIL", "path": candidates[0].name, "checks": checks}


def build_deterministic_zip(source_root, archive_path):
    source_root = Path(source_root).resolve()
    archive_path = Path(archive_path).resolve()
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative, path in delivery_paths(source_root):
            directory = path.is_dir()
            info = zipfile.ZipInfo(relative + ("/" if directory else ""), date_time=(1980, 1, 1, 0, 0, 0))
            mode = path.stat().st_mode
            permissions = 0o755 if directory or mode & stat.S_IXUSR else 0o644
            info.external_attr = ((stat.S_IFDIR if directory else stat.S_IFREG) | permissions) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, b"" if directory else path.read_bytes())
    return archive_path


def validate_archive_entries(archive_path):
    problems = []
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            path = PurePosixPath(info.filename)
            mode = info.external_attr >> 16
            if path.is_absolute() or ".." in path.parts or not path.parts:
                problems.append({"entry": info.filename, "reason": "unsafe-path"})
            elif stat.S_ISLNK(mode):
                problems.append({"entry": info.filename, "reason": "symlink"})
            elif stat.S_IFMT(mode) not in {0, stat.S_IFREG, stat.S_IFDIR}:
                problems.append({"entry": info.filename, "reason": "unsupported-type"})
            elif (stat.S_ISDIR(mode) and not info.is_dir()) or (info.is_dir() and (stat.S_ISREG(mode) or info.file_size)):
                problems.append({"entry": info.filename, "reason": "invalid-directory-entry"})
            elif is_excluded(path):
                problems.append({"entry": info.filename, "reason": "forbidden-content"})
    if problems:
        raise DeliveryBoundaryError("unsafe or forbidden archive entries: %s" % json.dumps(problems, sort_keys=True))
    return {"status": "PASS", "entryCount": len(zipfile.ZipFile(archive_path).infolist())}


def validate_delivery_manifest(manifest, archive_path, restored_source_hash):
    errors = []
    actual_archive_hash = sha256_file(archive_path)
    if manifest.get("deliveryArtifactHash") != actual_archive_hash:
        errors.append("archive hash does not match manifest")
    if manifest.get("acceptedSourceHash") != manifest.get("customerSourceHash"):
        errors.append("accepted and packaged source hashes differ")
    if manifest.get("acceptedSourceHash") != restored_source_hash:
        errors.append("accepted and restored source hashes differ")
    return {"status": "PASS" if not errors else "FAIL", "errors": errors}


def safe_extract(archive_path, destination):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    validate_archive_entries(archive_path)
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            target = (destination / info.filename).resolve()
            try:
                target.relative_to(destination)
            except ValueError as exc:
                raise DeliveryBoundaryError("archive entry escapes restore root: %s" % info.filename) from exc
            target.parent.mkdir(parents=True, exist_ok=True)
            if info.is_dir():
                target.mkdir(exist_ok=True)
                target.chmod(0o755)
                continue
            target.write_bytes(archive.read(info))
            mode = info.external_attr >> 16
            target.chmod(mode & 0o777 or 0o644)
    return destination


def probe_url(url, timeout_seconds=30):
    started = time.time()
    last_error = ""
    while time.time() - started < timeout_seconds:
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                return {"status": "PASS", "url": url, "httpStatus": response.status}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = str(exc)
            time.sleep(0.25)
    return {"status": "FAIL", "url": url, "error": last_error}


def verify_restored_runtime(restored_workspace, run_id, backend_url=None, frontend_url=None, timeout_seconds=180):
    from acceptance_runtime import OwnedAcceptanceRuntime, RuntimeFailure
    from generation.stage2_runtime import compose_bindings, RuntimeCoordinateError

    workspace = Path(restored_workspace).resolve()
    candidates = [workspace / name for name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml") if (workspace / name).is_file()]
    if len(candidates) != 1:
        return {"status": "FAIL", "failureOwner": "CUSTOMER_DELIVERY", "reason": "No delivered Docker Compose file."}
    if not shutil.which("docker"):
        return {"status": "BLOCKED", "failureOwner": "ENVIRONMENT", "reason": "Docker is unavailable."}
    started = time.time()
    result = {"status": "FAIL", "backendReachable": False, "frontendReachable": False,
              "urlAuthority": "OWNED_DOCKER_COMPOSE_PORT", "originalRuntimeUrlsUsed": False}

    class RestoreRuntime(OwnedAcceptanceRuntime):
        def prepare(self):
            super().prepare()
            config = json.loads(self.compose.read_text())
            # Restore does not restart adapters with frozen URLs. Docker may allocate
            # ports atomically; start() resolves and validates their actual ownership.
            for service in config["services"].values():
                for port in service.get("ports", []):
                    port["published"] = "0"
            self.compose.write_text(json.dumps(config, indent=2), encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="bb-restore-runtime-") as folder:
        runtime = None
        try:
            inspection = run_command(["docker", "compose", "-f", str(candidates[0]), "config", "--format", "json"], workspace, timeout_seconds)
            result["composeInspection"] = inspection
            if inspection["status"] != "PASS":
                raise RuntimeFailure("Delivered Compose inspection failed.")
            config = compose_bindings(json.loads(inspection["stdout"]), workspace)
            config["composeFile"] = candidates[0].name
            for layer, supplied_url in (("backend", backend_url), ("frontend", frontend_url)):
                if supplied_url:
                    # Preserve the declared probe path, never the historical authority.
                    parts = urllib.parse.urlsplit(supplied_url)
                    config[layer + "HealthPath"] = (parts.path or "/") + ("?" + parts.query if parts.query else "")
            runtime = RestoreRuntime(workspace, Path(folder), config, timeout_seconds)
            result["composeProject"] = runtime.identity
            runtime.start()
            result.update(runtime.evidence, backendReachable=True, frontendReachable=True, urls=dict(runtime.urls))
            result["demoAssets"] = verify_served_assets(workspace, runtime.urls["frontend"])
            if result["demoAssets"]["status"] not in {"PASS", "NOT_PRESENT"} and not presentation_degraded(result['demoAssets']):
                assets = result["demoAssets"]
                owner = assets.get("failureOwner", "CUSTOMER_DELIVERY")
                result.update(status="BLOCKED" if owner == "ENVIRONMENT" else "FAIL",
                              failureOwner=owner, reason=assets.get("reason", "Restored asset verification failed."))
        except RuntimeCoordinateError as exc:
            result.update(status="BLOCKED", failureOwner="FRAMEWORK", reason=str(exc))
        except (RuntimeFailure, ValueError, KeyError) as exc:
            result.update(status="BLOCKED" if getattr(exc, "owner", None) == "ENVIRONMENT" else "FAIL",
                          failureOwner=getattr(exc, "owner", "CUSTOMER_DELIVERY"), reason=str(exc))
        finally:
            if runtime is not None:
                try:
                    result["cleanup"] = runtime.cleanup()
                except RuntimeFailure as exc:
                    result.update(status="BLOCKED", failureOwner=exc.owner, cleanup={"status": "FAIL", "reason": str(exc)})
                result["commands"] = runtime.evidence["commands"]
    result["durationSeconds"] = round(time.time() - started, 3)
    return result


def default_restore_verifier(restored_workspace, run_id, runtime):
    backend = verify_backend_build(restored_workspace, timeout_seconds=300)
    frontend = verify_frontend_build(restored_workspace)
    runtime_result = verify_restored_runtime(
        restored_workspace,
        run_id,
        backend_url=(runtime or {}).get("backendUrl"),
        frontend_url=(runtime or {}).get("frontendUrl"),
    )
    return {"backendBuild": backend, "frontendBuild": frontend, "runtime": runtime_result}


def verification_passed(verification):
    backend = verification.get("backendBuild") or {}
    frontend = verification.get("frontendBuild") or {}
    runtime = verification.get("runtime") or {}
    return (
        backend.get("status") == "PASS"
        and frontend_verification_passed(frontend)
        and runtime.get("status") == "PASS"
        and runtime.get("backendReachable") is True
        and runtime.get("frontendReachable") is True
    )


def create_portable_delivery(customer_workspace, accepted_source_hash, acceptance_results, output_dir, restore_root=RESTORE_ROOT, runtime=None, restore_verifier=None, traceability=None, run_id=None, customer_root=CUSTOMER_ROOT):
    started = time.time()
    performance = {}
    customer_workspace = assert_safe_customer_workspace(customer_workspace, customer_root)
    output_dir = Path(output_dir).resolve()
    restore_root = Path(restore_root).resolve()
    if output_dir == customer_workspace or customer_workspace in output_dir.parents:
        raise DeliveryBoundaryError("delivery output must be outside the customer workspace")
    run_id = run_id or "delivery-%s" % int(started * 1000)
    gate = acceptance_gate(
        acceptance_results.get("stage3"), acceptance_results.get("stage4"),
        acceptance_results.get("stage5"), acceptance_results.get("stage6"),
    )
    result = {
        "schemaVersion": 1, "deliveryVersion": DELIVERY_VERSION, "status": "BLOCKED",
        "deliveryVerdict": "NOT_ESTABLISHED",
        "acceptedSourceHash": accepted_source_hash, "packagedSourceHash": "", "restoredSourceHash": "",
        "archiveHash": "", "archiveSize": 0, "acceptanceGate": gate,
        "acceptanceResultReferences": acceptance_results.get("references") or {},
        "traceability": traceability or {}, "failureOwner": "", "evidenceRefs": {}, "performance": performance,
    }
    output_dir.mkdir(parents=True, exist_ok=False)
    result_path = output_dir / "portable-delivery-result.json"
    if gate["status"] != "PASS":
        result.update({"failureOwner": "CUSTOMER_DELIVERY", "reason": "Required final acceptance is not PASS."})
        result["durationSeconds"] = round(time.time() - started, 3)
        write_json(result_path, result)
        return result

    identity_started = time.time()
    packaged_hash = functional_source_hash(customer_workspace)
    performance["sourceIdentitySeconds"] = round(time.time() - identity_started, 3)
    result["packagedSourceHash"] = packaged_hash
    if packaged_hash != accepted_source_hash:
        result.update({"status": "FAIL", "failureOwner": "BOUNDARY", "reason": "Post-acceptance source identity mismatch."})
        result["durationSeconds"] = round(time.time() - started, 3)
        write_json(result_path, result)
        return result

    audit_started = time.time()
    assets = check_assets(customer_workspace)
    result["demoAssets"] = assets
    excluded_assets = [a["localPath"] for a in assets.get("assets", []) if is_excluded(a["localPath"])]
    if assets["status"] not in {"PASS", "NOT_PRESENT"} or excluded_assets:
        owner = "ENVIRONMENT" if assets.get("failureOwner") == "ENVIRONMENT" else "CUSTOMER_DELIVERY"
        result.update(status="BLOCKED" if owner == "ENVIRONMENT" else "FAIL", failureOwner=owner,
                      reason="Demo asset policy/localization failed: %s" % (assets.get("reason") or excluded_assets), durationSeconds=round(time.time() - started, 3))
        write_json(result_path, result)
        return result
    hygiene = scan_hygiene(customer_workspace)
    audit = audit_customer_content(customer_workspace)
    readme = validate_readme(customer_workspace)
    performance["hygieneAndContentAuditSeconds"] = round(time.time() - audit_started, 3)
    result.update(hygiene)
    result["archiveAudit"] = audit
    result["readmeValidation"] = readme
    if hygiene["secretScanStatus"] != "PASS" or hygiene["pathPortabilityStatus"] != "PASS" or audit["status"] != "PASS" or readme["status"] != "PASS":
        result.update({"status": "FAIL", "failureOwner": "CUSTOMER_DELIVERY", "reason": "Customer delivery hygiene failed."})
        result["durationSeconds"] = round(time.time() - started, 3)
        write_json(result_path, result)
        return result

    packaging_started = time.time()
    from resume_provenance import CompletionJournal, identity
    journal = CompletionJournal(output_dir / "checkpoints", run_id)
    dependencies, contracts = delivery_provenance(accepted_source_hash, acceptance_results, runtime)
    journal.begin("archive", dependencies, contracts)
    archive_path = build_deterministic_zip(customer_workspace, output_dir / (run_id + ".zip"))
    performance["packagingSeconds"] = round(time.time() - packaging_started, 3)
    archive_audit_started = time.time()
    archive_validation = validate_archive_entries(archive_path)
    performance["archiveVerificationSeconds"] = round(time.time() - archive_audit_started, 3)
    result.update({"archiveHash": sha256_file(archive_path), "archiveSize": archive_path.stat().st_size})
    result["archiveAudit"].update(archive_validation)

    journal.commit("archive", {"result": result, "archive": str(archive_path), "assets": assets,
        "audit": audit, "runId": run_id}, witnesses=identity([archive_path]))
    return finish_restore(archive_path, accepted_source_hash, output_dir, restore_root, runtime,
                          restore_verifier, run_id, result, assets, audit, started, dependencies, contracts)


def delivery_provenance(source_hash, acceptance, runtime):
    from freeze import data_hash
    from artifact_compatibility import contract_hash
    return ({"acceptedSourceHash": source_hash, "acceptanceHash": data_hash(acceptance),
             "runtimeInstructionsHash": data_hash(runtime or {})},
            {"delivery": contract_hash(("delivery/portable_delivery.py",))})


def resume_portable_delivery(prior_output, output_dir, restore_root, run_id, accepted_source_hash,
                             acceptance_results, runtime=None, restore_verifier=None):
    """Verify a committed archive on a fresh restore; never rebuild its customer source."""
    from resume_provenance import CompletionJournal
    dependencies, contracts = delivery_provenance(accepted_source_hash, acceptance_results, runtime)
    old = CompletionJournal(Path(prior_output) / "checkpoints", run_id)
    committed = old.require("archive", dependencies, contracts)
    if acceptance_gate(acceptance_results.get("stage3"), acceptance_results.get("stage4"),
                       acceptance_results.get("stage5"), acceptance_results.get("stage6"))["status"] != "PASS":
        raise DeliveryBoundaryError("Current delivery acceptance is not established")
    output = Path(output_dir).resolve()
    if Path(prior_output).resolve() == output or Path(prior_output).resolve() in output.parents:
        raise DeliveryBoundaryError("Restore continuation must preserve historical evidence")
    output.mkdir(parents=True, exist_ok=False)
    # Never write into the interrupted extraction. A new owned restore directory
    # is mandatory, and final evidence still references the exact original zip.
    return finish_restore(Path(committed["archive"]), accepted_source_hash, output, Path(restore_root),
        runtime, restore_verifier, run_id, committed["result"], committed["assets"], committed["audit"],
        time.time(), dependencies, contracts)


def finish_restore(archive_path, accepted_source_hash, output_dir, restore_root, runtime,
                   restore_verifier, run_id, result, assets, audit, started, dependencies, contracts):
    from resume_provenance import CompletionJournal, identity
    journal = CompletionJournal(output_dir / "checkpoints", run_id)
    journal.begin("restore", dict(dependencies, archiveHash=sha256_file(archive_path)), contracts)
    performance = result["performance"]
    result_path = output_dir / "portable-delivery-result.json"
    packaged_hash = result["packagedSourceHash"]

    restore_run = restore_root / run_id
    restore_root.mkdir(parents=True, exist_ok=True)
    if restore_run.exists():
        raise DeliveryBoundaryError("fresh restore directory already exists: %s" % restore_run)
    extraction_started = time.time()
    restored = safe_extract(archive_path, restore_run)
    performance["freshExtractionSeconds"] = round(time.time() - extraction_started, 3)
    restored_hash = functional_source_hash(restored)
    result["restoredSourceHash"] = restored_hash
    if restored_hash != accepted_source_hash:
        result.update({"status": "FAIL", "failureOwner": "BOUNDARY", "reason": "Restored source identity mismatch."})
        result["durationSeconds"] = round(time.time() - started, 3)
        write_json(result_path, result)
        return result

    verifier = restore_verifier or default_restore_verifier
    verification_started = time.time()
    verification = verifier(restored, run_id, runtime or {})
    verified_source_hash = functional_source_hash(restored)
    source_unchanged = verified_source_hash == restored_hash
    restored_hash = verified_source_hash
    result["restoredSourceHash"] = restored_hash
    result["restoredDemoAssets"] = check_assets(restored)
    expected_assets = {(a["publicPath"], a["contentHash"]) for a in assets.get("assets", [])}
    serving = (verification.get("runtime") or {}).get("demoAssets", {})
    served_assets = {(a.get("publicPath"), a.get("contentHash")) for a in serving.get("served", []) if a.get("httpStatus") == 200}
    asset_restore_passed = result["restoredDemoAssets"]["status"] in {"PASS", "NOT_PRESENT"} and (
        not expected_assets or (serving.get("status") == "PASS" and served_assets == expected_assets))
    performance["restoredBuildAndRuntimeSeconds"] = round(time.time() - verification_started, 3)
    result["restoredBackendBuild"] = verification.get("backendBuild")
    result["restoredFrontendBuild"] = verification.get("frontendBuild")
    result["restoredRuntimeStartup"] = verification.get("runtime")
    result["backendReachable"] = bool((verification.get("runtime") or {}).get("backendReachable"))
    result["frontendReachable"] = bool((verification.get("runtime") or {}).get("frontendReachable"))
    if not source_unchanged:
        result.update(status="FAIL", failureOwner="BOUNDARY", reason="Restore verification rewrote source inputs.")
    elif verification_passed(verification) and asset_restore_passed:
        result.update({"status": "PASS", "failureOwner": ""})
        result["deliveryVerdict"] = "VERIFIED"
    else:
        statuses = [item.get("status") for item in verification.values() if isinstance(item, dict)]
        owner = "ENVIRONMENT" if "BLOCKED" in statuses or "ENVIRONMENT_BLOCKED" in statuses else "CUSTOMER_DELIVERY"
        result.update({"status": "BLOCKED" if owner == "ENVIRONMENT" else "FAIL", "failureOwner": owner, "reason": "Fresh restored build/runtime verification failed."})

    manifest = {
        "schemaVersion": 1, "deliveryVersion": DELIVERY_VERSION,
        "customerSourceHash": packaged_hash, "acceptedSourceHash": accepted_source_hash,
        "deliveryArtifactHash": result["archiveHash"], "archiveFilename": archive_path.name,
        "archiveSize": result["archiveSize"], "includedTopLevelComponents": audit["includedTopLevelComponents"],
        "excludedInternalCategories": sorted(EXCLUDED_PARTS),
        "runtimeInstructionsIdentity": hashlib.sha256(json.dumps(runtime or {}, sort_keys=True).encode("utf-8")).hexdigest(),
        "validationStatus": result["status"], "createdAtEpochSeconds": int(time.time()),
    }
    manifest_path = output_dir / "delivery-manifest.json"
    write_json(manifest_path, manifest)
    result["manifestValidation"] = validate_delivery_manifest(manifest, archive_path, restored_hash)
    if result["manifestValidation"]["status"] != "PASS":
        result.update({"status": "FAIL", "failureOwner": "BOUNDARY", "reason": "Delivery manifest hash chain is invalid."})
    result["evidenceRefs"] = {
        "archive": str(archive_path), "manifest": str(manifest_path), "restoredWorkspace": str(restored),
    }
    result["durationSeconds"] = round(time.time() - started, 3)
    performance["totalDeliveryVerificationSeconds"] = result["durationSeconds"]
    write_json(result_path, result)
    journal.commit("restore", result, witnesses=identity([archive_path, manifest_path, result_path]))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description="Package and verify an accepted portable customer demo.")
    parser.add_argument("--customer-workspace", required=True)
    parser.add_argument("--accepted-source-hash", required=True)
    parser.add_argument("--acceptance-results", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--restore-root", default=str(RESTORE_ROOT))
    parser.add_argument("--backend-url")
    parser.add_argument("--frontend-url")
    parser.add_argument("--run-id")
    args = parser.parse_args(argv)
    result = create_portable_delivery(
        args.customer_workspace, args.accepted_source_hash, read_json(args.acceptance_results),
        args.output_dir, args.restore_root,
        {"backendUrl": args.backend_url, "frontendUrl": args.frontend_url}, run_id=args.run_id,
    )
    print("Delivery = %s" % result["status"])
    print("Accepted Source Hash = %s" % result["acceptedSourceHash"])
    print("Archive Hash = %s" % result.get("archiveHash", ""))
    print("Result Path = %s" % (Path(args.output_dir) / "portable-delivery-result.json"))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
