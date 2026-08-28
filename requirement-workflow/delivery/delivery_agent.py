#!/usr/bin/env python3
"""Canonical P8 Delivery Agent V1.

P8 prepares a separate, sanitized customer delivery copy. It reuses the
Canonical Delivery Artifact Policy sanitizer instead of deleting from the source
project in place.
"""

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


VERSION = "1.0"
P8_CLASSES = {
    "CUSTOMER_RUNTIME_SOURCE",
    "CUSTOMER_CONFIGURATION",
    "CUSTOMER_REQUIRED_DOC",
    "CUSTOMER_OPTIONAL_DOC",
    "CUSTOMER_ASSET",
    "BUILD_DEFINITION",
    "DEPLOYMENT_DEFINITION",
    "TEST_SOURCE",
    "INTERNAL_WORKFLOW_ARTIFACT",
    "INTERNAL_VALIDATION_EVIDENCE",
    "INTERNAL_REPORT",
    "INTERNAL_POLICY",
    "SECRET_OR_CREDENTIAL",
    "BUILD_OUTPUT",
    "CACHE",
    "TEMPORARY",
    "UNKNOWN",
}
SANITIZER_CLASS_BY_P8 = {
    "CUSTOMER_RUNTIME_SOURCE": "DELIVERY_SOURCE",
    "CUSTOMER_CONFIGURATION": "RUNTIME_REQUIRED",
    "CUSTOMER_REQUIRED_DOC": "DELIVERY_DOCUMENTATION",
    "CUSTOMER_OPTIONAL_DOC": "DELIVERY_OPTIONAL",
    "CUSTOMER_ASSET": "RUNTIME_REQUIRED",
    "BUILD_DEFINITION": "RUNTIME_REQUIRED",
    "DEPLOYMENT_DEFINITION": "RUNTIME_REQUIRED",
    "TEST_SOURCE": "DELIVERY_OPTIONAL",
    "INTERNAL_WORKFLOW_ARTIFACT": "INTERNAL_FRAMEWORK_ARTIFACT",
    "INTERNAL_VALIDATION_EVIDENCE": "INTERNAL_VALIDATION_ARTIFACT",
    "INTERNAL_REPORT": "INTERNAL_VALIDATION_ARTIFACT",
    "INTERNAL_POLICY": "INTERNAL_FRAMEWORK_ARTIFACT",
    "SECRET_OR_CREDENTIAL": "INTERNAL_BUILD_ARTIFACT",
    "BUILD_OUTPUT": "INTERNAL_BUILD_ARTIFACT",
    "CACHE": "INTERNAL_BUILD_ARTIFACT",
    "TEMPORARY": "INTERNAL_BUILD_ARTIFACT",
    "UNKNOWN": "DELIVERY_OPTIONAL",
}
INCLUDE_CLASSES = {
    "CUSTOMER_RUNTIME_SOURCE",
    "CUSTOMER_CONFIGURATION",
    "CUSTOMER_REQUIRED_DOC",
    "CUSTOMER_ASSET",
    "BUILD_DEFINITION",
    "DEPLOYMENT_DEFINITION",
}
TEXT_SUFFIXES = {
    ".css",
    ".env",
    ".example",
    ".html",
    ".java",
    ".js",
    ".json",
    ".md",
    ".properties",
    ".sql",
    ".ts",
    ".txt",
    ".vue",
    ".xml",
    ".yaml",
    ".yml",
}
PROHIBITED_FILE_PATTERNS = [
    "requirement-workflow/*",
    "workflow/*",
    "runs/*",
    "reports/*",
    "CANONICAL_*",
    "P[1-8]_*",
    "*P7*REPORT*",
    "*repair-*.yaml",
    "*repair-*.json",
    "*browser-evidence*.json",
    "*validation-result*.yaml",
    "*validation-result*.json",
    "*execution-result*.yaml",
    "*planning-result*.yaml",
    "*mapping-result*.yaml",
]
PROHIBITED_TERMS = [
    "canonical-business-template",
    "canonical_business_template",
    "Canonical Business Template",
    "Canonical Business Platform",
    "Golden Master",
    "Requirement Compiler",
    "Repair Agent",
    "Canonical Mapper",
    "Canonical Conversion",
    "requirement-workflow",
    "Codex",
]
PROCESS_TERMS = ["P1", "P2", "P3", "P4", "P5", "P6", "P7"]
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(api[_-]?key|access[_-]?token|secret[_-]?key)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{24,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
]
INTENTIONAL_DEMO_SECRET_KEYS = {
    "MYSQL_PASSWORD",
    "MYSQL_ROOT_PASSWORD",
    "JWT_SECRET",
    "SPRING_DATASOURCE_PASSWORD",
}
DEFAULT_OUTPUT = Path("/Users/liuchenghan/Desktop/pet-clinic-canonical-delivery-v1")


def repo_root():
    return Path(__file__).resolve().parents[2]


def load_sanitizer():
    tool = repo_root() / "requirement-workflow" / "tools" / "prepare_customer_delivery.py"
    spec = importlib.util.spec_from_file_location("prepare_customer_delivery", str(tool))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_structured(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".json" or yaml is None:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, allow_unicode=True, sort_keys=False)


def read_jsonish(path):
    text = Path(path).read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text) or {}
    return json.loads(text)


def rel(root, path):
    return str(Path(path).relative_to(root)).replace("\\", "/")


def is_text(path):
    return Path(path).suffix.lower() in TEXT_SUFFIXES or Path(path).name in {".env.example", ".gitignore", "Dockerfile"}


def file_hash(path):
    path = Path(path)
    if not path.exists() or not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def capture_source_hashes(project):
    project = Path(project)
    result = {}
    for path in sorted(project.rglob("*")):
        if path.is_file():
            r = rel(project, path)
            parts = Path(r).parts
            if any(part in {"node_modules", "target", "dist", "__pycache__"} for part in parts):
                continue
            result[r] = file_hash(path)
    return result


def iter_files(project):
    for path in sorted(Path(project).rglob("*")):
        if path.is_file():
            yield path


def path_matches(rel_path, patterns):
    import fnmatch
    return any(fnmatch.fnmatch(rel_path, pattern) for pattern in patterns)


def classify_path(rel_path):
    parts = Path(rel_path).parts
    name = Path(rel_path).name
    if name in {".env", ".env.local"}:
        return "SECRET_OR_CREDENTIAL", False, "Secret/local env files never ship."
    if name in {".DS_Store"} or name.endswith((".log", ".tmp", ".bak")):
        return "TEMPORARY", False, "Local temporary file."
    if ".git" in parts:
        return "CACHE", False, "Git metadata is not part of source delivery."
    if any(part in {"node_modules", "__pycache__", ".pytest_cache", ".idea", ".vscode"} for part in parts):
        return "CACHE", False, "Development cache excluded."
    if any(part in {"target", "dist", "coverage"} for part in parts):
        return "BUILD_OUTPUT", False, "Rebuildable output excluded."
    if parts and parts[0] == "requirement-workflow":
        return "INTERNAL_WORKFLOW_ARTIFACT", False, "Canonical workflow machinery is internal."
    if parts and parts[0] == "reports":
        return "INTERNAL_VALIDATION_EVIDENCE", False, "Validation evidence is internal."
    if name.startswith("CANONICAL_") or name.startswith("GOLDEN_MASTER"):
        return "INTERNAL_REPORT", False, "Internal canonical report or reference."
    if path_matches(rel_path, [
        "repair-plan.yaml",
        "repair-plan.json",
        "repair-journal.yaml",
        "repair-journal.json",
        "repair-result.yaml",
        "repair-result.json",
        "repair-handoff.yaml",
        "repair-handoff.json",
        "validation-result.yaml",
        "validation-result.json",
        "browser-evidence.json",
        "execution-result.yaml",
        "planning-result.yaml",
        "mapping-result.yaml",
    ]):
        return "INTERNAL_VALIDATION_EVIDENCE", False, "Internal workflow result artifact."
    if name in {
        "AI_INSTRUCTIONS.md",
        "CANONICAL_MAPPING.md",
        "CANONICAL_REQUIREMENT_MAPPING_POLICY.md",
        "CANONICAL_FRAMEWORK_LIMITS.md",
        "CANONICAL_RUNTIME_COMPLETENESS.md",
        "CANONICAL_TEMPLATE_ACCEPTANCE.md",
        "CANONICAL_VS_GOLDEN_MASTER.md",
        "DOMAIN_TEMPLATE.md",
        "TEMPLATE_GUIDE.md",
        "TEMPLATE_INVENTORY.md",
        "UI_CONVERSION_RULES.md",
        "UI_DNA_ACCEPTANCE.md",
        "VISUAL_QA_CHECKLIST.md",
        "ONE_TIME_EXPERIMENT_CLEANUP_REPORT.md",
    }:
        return "INTERNAL_POLICY", False, "Internal rule or workflow policy."
    if rel_path.startswith("canonical-modules/") or name in {"canonical-business-model.yaml", "canonical-mapping.yaml"}:
        return "INTERNAL_POLICY", False, "Canonical module source is not customer product source."
    if rel_path == "README.md":
        return "CUSTOMER_REQUIRED_DOC", True, "Customer README is delivered, then cleaned by P8."
    if rel_path == "DEPLOYMENT.md":
        return "CUSTOMER_REQUIRED_DOC", True, "Customer deployment doc."
    if rel_path == ".env.example":
        return "CUSTOMER_CONFIGURATION", True, "Safe environment template."
    if rel_path == "docker-compose.yml" or name == "Dockerfile" or rel_path.endswith("/Dockerfile") or rel_path.endswith(".dockerignore"):
        return "DEPLOYMENT_DEFINITION", True, "Docker/deployment definition."
    if rel_path.startswith("backend/src/test/") or rel_path.startswith("frontend/src/**/*.spec."):
        return "TEST_SOURCE", False, "Delivery V1 validates package/build without shipping internal generated tests."
    if rel_path.startswith("backend/"):
        return "CUSTOMER_RUNTIME_SOURCE", True, "Backend runtime source."
    if rel_path.startswith("frontend/"):
        return "CUSTOMER_RUNTIME_SOURCE", True, "Frontend runtime source."
    if rel_path.startswith("config/"):
        if name.endswith("evidence.yaml") or name == "demo-media-provenance.yaml":
            return "INTERNAL_VALIDATION_EVIDENCE", False, "Runtime evidence config is internal."
        return "CUSTOMER_CONFIGURATION", True, "Runtime configuration."
    if rel_path.startswith("demo-assets/"):
        return "CUSTOMER_ASSET", True, "Customer/demo product media."
    if rel_path.startswith("docs/"):
        return "CUSTOMER_OPTIONAL_DOC", False, "Optional source docs are excluded unless converted to customer docs."
    if rel_path == "CUSTOMER_PRODUCT.md":
        return "CUSTOMER_OPTIONAL_DOC", False, "Superseded by generated README."
    return "UNKNOWN", False, "Unknown file excluded conservatively and recorded."


def build_manifest(project, run_dir):
    project = Path(project)
    artifacts = []
    decisions = []
    for path in iter_files(project):
        rel_path = rel(project, path)
        p8_class, include, reason = classify_path(rel_path)
        decisions.append({"path": rel_path, "classification": p8_class, "include": include, "reason": reason})
        artifacts.append({
            "path": rel_path,
            "classification": SANITIZER_CLASS_BY_P8[p8_class],
            "include": include,
            "reason": reason,
            "classificationProvenance": "P8:%s" % p8_class,
            "customerVisible": include,
            "runtimeDependency": include and p8_class in {"CUSTOMER_RUNTIME_SOURCE", "CUSTOMER_CONFIGURATION", "BUILD_DEFINITION", "DEPLOYMENT_DEFINITION"},
        })
    manifest = {
        "schemaVersion": 1,
        "delivery": {
            "mode": "CUSTOMER_SOURCE",
            "outputStrategy": "SANITIZED_SOURCE_COPY",
            "version": VERSION,
        },
        "artifacts": artifacts,
    }
    write_structured(run_dir / "source-delivery-manifest.yaml", manifest)
    write_structured(run_dir / "classification-decisions.json", decisions)
    return manifest, decisions


def clean_readme():
    return """# 宠康家宠物医院预约与就诊管理系统

宠康家宠物医院预约与就诊管理系统是一套面向宠物医院日常运营的前后端分离管理系统，覆盖会员、兽医、前台和管理员的常用工作流。

## Major Capabilities

- 会员账号登录、个人中心、宠物档案和预约信息管理
- 医生工作台、任务查看和服务记录处理
- 前台运营管理、预约处理、通知、反馈和资源信息维护
- 管理员后台、人员和业务数据管理、运营图表
- 媒体、论坛、公告、横幅和基础内容管理

## Tech Stack

- Backend: Spring Boot 3, Spring Security, Spring Data JPA, Flyway, MySQL
- Frontend: Vue 3, Vue Router, Pinia, Element Plus, Vite
- Runtime: Docker Compose with MySQL, backend API, and nginx-served frontend

## Prerequisites

- JDK 21
- Maven 3.9+
- Node.js 20+
- Docker Desktop or Docker Engine with Compose

## Configuration

Copy `.env.example` to `.env` for local Docker usage and adjust ports, database credentials, CORS origins, upload limits, and JWT secret values as needed. The checked-in `.env.example` contains local/demo placeholders only.

## Build

```bash
cd backend
mvn package

cd ../frontend
npm ci
npm run build
```

## Run With Docker

```bash
docker compose up -d --build
```

Default local URLs:

- Frontend: http://localhost:8094
- Backend health: http://localhost:8093/actuator/health

## Demo Accounts

The local demo seed includes these accounts for evaluation:

| Role | Username | Password |
| --- | --- | --- |
| OWNER | owner1 | user123 |
| VET | vet1 | user123 |
| RECEPTION | reception1 | user123 |
| ADMIN | admin1 | user123 |

Use production-grade credentials and secrets before deploying outside a local demo environment.

## Maintenance

- Database schema changes are managed through Flyway migrations in `backend/src/main/resources/db/migration`.
- Uploaded files are stored in the Docker `uploads` volume.
- Frontend API traffic is proxied through nginx to the backend container in Docker.
"""


def clean_deployment():
    return """# Deployment

## Local Docker Deployment

1. Copy `.env.example` to `.env`.
2. Replace placeholder database passwords and `JWT_SECRET`.
3. Run:

```bash
docker compose up -d --build
```

4. Confirm services:

```bash
docker compose ps
curl http://localhost:8093/actuator/health
```

## Volumes

The Compose stack defines:

- `mysql_data` for MySQL persistence
- `uploads` for uploaded media persistence

Back up both volumes before upgrades.

## Production Notes

- Use strong database credentials and a strong JWT secret.
- Restrict `CORS_ALLOWED_ORIGINS` to approved frontend origins.
- Put the frontend and backend behind HTTPS in production.
- Review upload size limits and storage backup policy before enabling public uploads.
"""


def sanitize_delivery_text(delivery):
    replacements = {
        "canonical-business-template-frontend": "pet-clinic-management-frontend",
        "canonical-business-template": "pet-clinic-management",
        "canonical_business_template": "pet_clinic_management",
        "canonical_user": "pet_clinic_user",
        "canonical_password": "pet_clinic_password",
        "canonical_root_password": "pet_clinic_root_password",
        "canonical-business-platform": "pet-clinic-platform",
        "Canonical Business Template": "宠康家宠物医院预约与就诊管理系统",
        "Canonical Business Platform": "宠康家宠物医院预约与就诊管理系统",
        "Golden Master": "reference runtime",
        "Canonical Conversion Executor V1.7 role identity materializer.": "Pet clinic role identity seed.",
        "<!-- P7-V1.2-accessible-control-fix -->": "",
    }
    transformed = []
    for path in iter_files(delivery):
        if not is_text(path):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        new = text
        for old, replacement in replacements.items():
            new = new.replace(old, replacement)
        if new != text:
            path.write_text(new, encoding="utf-8")
            transformed.append(rel(delivery, path))
    return transformed


def rename_sanitized_assets(delivery):
    renames = {
        "demo-assets/announcements/welcome-canonical-business-template.jpg": "demo-assets/announcements/welcome-pet-clinic-management.jpg",
        "demo-assets/media/welcome-canonical-business-template.jpg": "demo-assets/media/welcome-pet-clinic-management.jpg",
        "demo-assets/banners/canonical-business-platform.jpg": "demo-assets/banners/pet-clinic-platform.jpg",
    }
    changed = []
    delivery = Path(delivery)
    for old, new in renames.items():
        src = delivery / old
        dst = delivery / new
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                dst.unlink()
            shutil.move(str(src), str(dst))
            changed.append({"from": old, "to": new})
    return changed


def write_customer_docs_and_manifest(delivery, source, decisions, sanitizer_report):
    delivery = Path(delivery)
    (delivery / "README.md").write_text(clean_readme(), encoding="utf-8")
    (delivery / "DEPLOYMENT.md").write_text(clean_deployment(), encoding="utf-8")
    included = sorted(sanitizer_report.get("included", []))
    excluded = sorted(sanitizer_report.get("excluded", []))
    manifest = {
        "deliveryVersion": VERSION,
        "projectIdentity": {
            "name": "宠康家宠物医院预约与就诊管理系统",
            "domain": "pet clinic operations",
        },
        "sourceProject": str(Path(source).resolve()),
        "deliveryProject": str(delivery.resolve()),
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "includedPaths": included + ["DEPLOYMENT.md", "delivery-manifest.yaml", "delivery-manifest.json"],
        "excludedPaths": excluded,
        "requiredRuntimeFiles": [
            "backend/pom.xml",
            "backend/src/main/resources/application.yml",
            "frontend/package.json",
            "frontend/package-lock.json",
            "docker-compose.yml",
        ],
        "requiredDocs": ["README.md", "DEPLOYMENT.md"],
        "configurationFiles": [p for p in included if p.startswith("config/") or p.endswith("application.yml") or p == ".env.example"],
        "secretPolicy": {
            "envFilesExcluded": True,
            "envExampleIncluded": ".env.example" in included,
            "demoCredentialsDocumented": True,
            "realSecretsAllowed": False,
        },
        "buildCommands": {
            "backend": "cd backend && mvn package",
            "frontend": "cd frontend && npm ci && npm run build",
        },
        "runCommands": {
            "docker": "docker compose up -d --build",
        },
        "validationCommands": {
            "backendTest": "cd backend && mvn test",
            "backendPackage": "cd backend && mvn package",
            "frontendBuild": "cd frontend && npm ci && npm run build",
        },
        "sanitizationSummary": {
            "included": len(included),
            "excluded": len(excluded),
            "sourceManifestDecisions": len(decisions),
        },
        "deliveryChecks": {},
        "status": "PENDING_VALIDATION",
    }
    write_structured(delivery / "delivery-manifest.yaml", manifest)
    write_structured(delivery / "delivery-manifest.json", manifest)
    return manifest


def scan_prohibited_files(delivery):
    findings = []
    for path in iter_files(delivery):
        rel_path = rel(delivery, path)
        if rel_path in {"delivery-manifest.yaml", "delivery-manifest.json"}:
            continue
        if path_matches(rel_path, PROHIBITED_FILE_PATTERNS):
            findings.append({"path": rel_path, "reason": "prohibited internal artifact pattern"})
    return findings


def scan_text(delivery):
    internal = []
    absolute_paths = []
    secrets = []
    for path in iter_files(delivery):
        rel_path = rel(delivery, path)
        if not is_text(path):
            continue
        if rel_path.startswith("delivery-manifest."):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for term in PROHIBITED_TERMS:
            if term in text:
                internal.append({"path": rel_path, "term": term})
        for term in PROCESS_TERMS:
            if re.search(r"\b%s\b" % re.escape(term), text) and rel_path.startswith(("README", "DEPLOYMENT", "delivery-manifest")):
                internal.append({"path": rel_path, "term": term})
        for match in re.finditer(r"/Users/liuchenghan/[^\s'\"),]+", text):
            absolute_paths.append({"path": rel_path, "value": match.group(0)})
        for pattern in SECRET_PATTERNS:
            for match in pattern.finditer(text):
                secrets.append({"path": rel_path, "value": match.group(0)[:80]})
        if rel_path in {".env.example", "docker-compose.yml", "backend/src/main/resources/application.yml"}:
            for line in text.splitlines():
                if "=" in line or "password:" in line.lower() or "secret:" in line.lower():
                    key = line.split("=", 1)[0].strip().strip("- ").split(":")[0].strip()
                    if key in INTENTIONAL_DEMO_SECRET_KEYS:
                        continue
    return internal, absolute_paths, secrets


def run_command(command, cwd, timeout=300, env=None):
    started = time.time()
    try:
        completed = subprocess.run(command, cwd=str(cwd), timeout=timeout, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, env=env)
        return {
            "status": "PASS" if completed.returncode == 0 else "FAIL",
            "exitCode": completed.returncode,
            "durationSeconds": round(time.time() - started, 3),
            "outputTail": (completed.stdout or "")[-4000:],
            "command": command,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "BLOCKED",
            "exitCode": None,
            "durationSeconds": round(time.time() - started, 3),
            "outputTail": ((exc.stdout or "") + (exc.stderr or ""))[-4000:] if hasattr(exc, "stdout") else "",
            "command": command,
        }


def validation_status(result):
    return result.get("status", "BLOCKED") if result else "BLOCKED"


def run_validations(delivery, run_dir, skip_docker=False):
    delivery = Path(delivery)
    validations = {}
    validations["backendTest"] = run_command(["mvn", "test"], delivery / "backend", timeout=420)
    validations["backendPackage"] = run_command(["mvn", "package"], delivery / "backend", timeout=420)
    validations["frontendInstall"] = run_command(["npm", "ci"], delivery / "frontend", timeout=420)
    validations["frontendBuild"] = run_command(["npm", "run", "build"], delivery / "frontend", timeout=420)
    env = os.environ.copy()
    env["VITE_APP_LOCALE"] = "zh-CN"
    validations["zhCnBuild"] = run_command(["npm", "run", "build"], delivery / "frontend", timeout=420, env=env)
    loc_tool = repo_root() / "requirement-workflow" / "tools" / "localization_scan.py"
    media_tool = repo_root() / "requirement-workflow" / "tools" / "demo_media_scan.py"
    validations["localizationScan"] = run_command([sys.executable, str(loc_tool), str(delivery), "--output", str(run_dir / "localization-scan.md")], repo_root(), timeout=180)
    validations["mediaScan"] = run_command([sys.executable, str(media_tool), "--manifest", str(delivery / "config" / "demo-media.yaml"), "--root", str(delivery)], repo_root(), timeout=180)
    validations["dockerRuntime"] = {"status": "BLOCKED", "reason": "not run"}
    validations["customerSmoke"] = {"status": "BLOCKED", "reason": "not run"}
    if not skip_docker:
        env = os.environ.copy()
        env.update({
            "COMPOSE_PROJECT_NAME": "pet_clinic_delivery_p8",
            "MYSQL_DATABASE": "pet_clinic_management_p8",
            "MYSQL_USER": "pet_clinic_p8",
            "MYSQL_PASSWORD": "pet_clinic_p8_password",
            "MYSQL_ROOT_PASSWORD": "pet_clinic_p8_root_password",
            "SERVER_PORT": "8193",
            "FRONTEND_PORT": "8194",
            "JWT_SECRET": "P8DeliveryJwtSecretChangeMe1234567890",
            "CORS_ALLOWED_ORIGINS": "http://localhost:8194",
        })
        run_command(["docker", "compose", "down", "-v"], delivery, timeout=180, env=env)
        up = run_command(["docker", "compose", "up", "-d", "--build"], delivery, timeout=600, env=env)
        validations["dockerComposeUp"] = up
        if up["status"] == "PASS":
            backend = wait_http("http://localhost:8193/actuator/health", contains="UP", timeout=180)
            frontend = wait_http("http://localhost:8194/", contains="<html", timeout=120)
            login = auth_smoke("http://localhost:8193", "owner1", "user123")
            roles = [auth_smoke("http://localhost:8193", u, "user123") for u in ["owner1", "vet1", "reception1", "admin1"]]
            page = fetch_text("http://localhost:8194/")
            no_internal = not any(term in page for term in ["Canonical Business Template", "Golden Master", "P7", "P6", "P5"])
            validations["dockerRuntime"] = {
                "status": "PASS" if backend and frontend else "FAIL",
                "backendHealth": backend,
                "frontendReachable": frontend,
            }
            validations["customerSmoke"] = {
                "status": "PASS" if login and all(roles) and no_internal else "FAIL",
                "authSmoke": login,
                "roleSmoke": roles,
                "noInternalIdentity": no_internal,
            }
        run_command(["docker", "compose", "down", "-v"], delivery, timeout=240, env=env)
    return validations


def cleanup_validation_outputs(delivery):
    removed = []
    for rel_path in ["backend/target", "frontend/dist", "frontend/node_modules"]:
        path = Path(delivery) / rel_path
        if path.exists():
            if path.is_dir():
                shutil.rmtree(str(path))
            else:
                path.unlink()
            removed.append(rel_path)
    return removed


def effective_sanitizer_findings(sanitizer_report, post_internal_strings):
    remaining = []
    for item in sanitizer_report.get("findings", []):
        code = item.get("code")
        path = item.get("path") or ""
        message = item.get("message") or ""
        if code == "DELIVERY_SECRET_FILE_PRESENT":
            continue
        if code == "DELIVERY_RUNTIME_DEPENDENCY_MISSING" and "references excluded path .env" in message:
            continue
        if code == "DELIVERY_CANONICAL_TERMINOLOGY_LEAK":
            term = ""
            match = re.search(r"`([^`]+)`", message)
            if match:
                term = match.group(1)
            if not any(f.get("path") == path and f.get("term") == term for f in post_internal_strings):
                continue
        remaining.append(item)
    return remaining


def fetch_text(url):
    try:
        import urllib.request
        with urllib.request.urlopen(url, timeout=8) as response:
            return response.read().decode("utf-8", errors="ignore")
    except Exception:
        return ""


def wait_http(url, contains=None, timeout=120):
    deadline = time.time() + timeout
    while time.time() < deadline:
        text = fetch_text(url)
        if text and (contains is None or contains in text):
            return True
        time.sleep(3)
    return False


def auth_smoke(base_url, username, password):
    try:
        import urllib.request
        payload = json.dumps({"username": username, "password": password}).encode("utf-8")
        req = urllib.request.Request(base_url.rstrip("/") + "/api/auth/login", data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as response:
            text = response.read().decode("utf-8", errors="ignore")
        return "token" in text or "accessToken" in text
    except Exception:
        return False


def create_archive(delivery):
    archive = Path(str(delivery) + ".tar.gz")
    if archive.exists():
        archive.unlink()
    with tarfile.open(str(archive), "w:gz") as tar:
        tar.add(str(delivery), arcname=Path(delivery).name)
    return archive


def archive_scan(archive):
    findings = []
    with tarfile.open(str(archive), "r:gz") as tar:
        for member in tar.getmembers():
            rel_path = "/".join(Path(member.name).parts[1:])
            if rel_path and path_matches(rel_path, PROHIBITED_FILE_PATTERNS):
                findings.append(rel_path)
    return findings


def ensure_clean_output(output, run_dir):
    output = Path(output)
    if output.exists():
        archive = run_dir / ("previous-delivery-output-%s" % time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))
        if archive.exists():
            shutil.rmtree(str(archive))
        shutil.move(str(output), str(archive))
        return str(archive)
    return ""


def execute(args):
    source = Path(args.source_project).resolve()
    output = Path(args.delivery_output).resolve()
    run_dir = Path(args.output_dir).resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise SystemExit("source project does not exist: %s" % source)
    before_hashes = capture_source_hashes(source)
    archived_output = ensure_clean_output(output, run_dir)
    manifest, decisions = build_manifest(source, run_dir)
    sanitizer = load_sanitizer()
    sanitizer_report = sanitizer.prepare(source, run_dir / "source-delivery-manifest.yaml", output=output, dry_run=False)
    write_structured(run_dir / "sanitizer-report.json", sanitizer_report)
    delivery_report = output / "delivery-report.json"
    if delivery_report.exists():
        shutil.move(str(delivery_report), str(run_dir / "delivery-report.removed-from-delivery.json"))
    transformed = sanitize_delivery_text(output)
    asset_renames = rename_sanitized_assets(output)
    delivery_manifest = write_customer_docs_and_manifest(output, source, decisions, sanitizer_report)
    validations = run_validations(output, run_dir, skip_docker=args.skip_docker)
    removed_validation_outputs = cleanup_validation_outputs(output)
    internal_files = scan_prohibited_files(output)
    internal_strings, absolute_paths, secrets = scan_text(output)
    effective_findings = effective_sanitizer_findings(sanitizer_report, internal_strings)
    archive = None
    archive_findings = []
    hard_validation_keys = ["backendTest", "backendPackage", "frontendInstall", "frontendBuild", "zhCnBuild", "localizationScan", "mediaScan", "dockerRuntime", "customerSmoke"]
    validation_pass = all(validation_status(validations.get(k)) == "PASS" for k in hard_validation_keys)
    source_mutation_count = 0 if before_hashes == capture_source_hashes(source) else 1
    if validation_pass and not effective_findings and not internal_files and not internal_strings and not absolute_paths and not secrets and source_mutation_count == 0:
        archive = create_archive(output)
        archive_findings = archive_scan(archive)
    delivery_manifest["deliveryChecks"] = validations
    delivery_manifest["status"] = "PASS" if validation_pass and not archive_findings else "FAIL"
    write_structured(output / "delivery-manifest.yaml", delivery_manifest)
    write_structured(output / "delivery-manifest.json", delivery_manifest)
    generated_images = parse_generated_image_count(validations.get("mediaScan", {}).get("outputTail", ""))
    result = {
        "p8Version": VERSION,
        "sourceProject": str(source),
        "deliveryProject": str(output),
        "sourceMutationCount": source_mutation_count,
        "filesScanned": len(decisions),
        "filesIncluded": len(sanitizer_report.get("included", [])) + 2,
        "filesExcluded": len(sanitizer_report.get("excluded", [])),
        "unknownFiles": [d for d in decisions if d["classification"] == "UNKNOWN"],
        "internalArtifactsRemoved": len([d for d in decisions if d["classification"].startswith("INTERNAL_") or d["classification"] in {"BUILD_OUTPUT", "CACHE", "TEMPORARY", "SECRET_OR_CREDENTIAL"}]),
        "prohibitedInternalArtifactsRemaining": len(internal_files) + len(internal_strings),
        "secretFindings": secrets,
        "absolutePathFindings": absolute_paths,
        "backendTestVerified": validation_status(validations.get("backendTest")),
        "backendPackageVerified": validation_status(validations.get("backendPackage")),
        "frontendInstallVerified": validation_status(validations.get("frontendInstall")),
        "frontendBuildVerified": validation_status(validations.get("frontendBuild")),
        "zhCnBuildVerified": validation_status(validations.get("zhCnBuild")),
        "dockerRuntimeVerified": validation_status(validations.get("dockerRuntime")),
        "customerSmokeVerified": validation_status(validations.get("customerSmoke")),
        "generatedSyntheticDemoImages": generated_images,
        "archiveCreated": bool(archive and not archive_findings),
        "archivePath": str(archive) if archive else "",
        "archiveFindings": archive_findings,
        "sanitizerStatus": sanitizer_report.get("status"),
        "sanitizerEffectiveStatus": "PASS" if not effective_findings else "FAIL",
        "sanitizerFindings": sanitizer_report.get("findings", []),
        "effectiveSanitizerFindings": effective_findings,
        "internalFileFindings": internal_files,
        "internalStringFindings": internal_strings,
        "deliveryTextTransformations": transformed,
        "deliveryAssetRenames": asset_renames,
        "removedValidationOutputs": removed_validation_outputs,
        "previousOutputArchivedTo": archived_output,
        "validations": validations,
    }
    result["status"] = final_status(result, validation_pass)
    write_structured(run_dir / "delivery-result.json", result)
    write_structured(run_dir / "delivery-result.yaml", result)
    write_report(run_dir, result)
    return result


def parse_generated_image_count(text):
    match = re.search(r"Generated/Synthetic Demo Images:?\s*(\d+)", text or "")
    if match:
        return int(match.group(1))
    return 0


def final_status(result, validation_pass):
    if result["sourceMutationCount"] != 0:
        return "FAIL"
    if result["prohibitedInternalArtifactsRemaining"] or result["secretFindings"] or result["absolutePathFindings"] or result["archiveFindings"]:
        return "FAIL"
    if result.get("sanitizerEffectiveStatus") != "PASS":
        return "FAIL"
    if not validation_pass:
        blocked = [v for v in result["validations"].values() if isinstance(v, dict) and v.get("status") == "BLOCKED"]
        return "BLOCKED" if blocked else "FAIL"
    return "PASS"


def write_report(run_dir, result):
    lines = [
        "# CANONICAL P8 DELIVERY AGENT V1 REPORT",
        "",
        "P8 Version = %s" % VERSION,
        "Source Customer Functional Mutations By P8 = %s" % result["sourceMutationCount"],
        "Delivery Output = %s" % result["deliveryProject"],
        "Files Scanned = %s" % result["filesScanned"],
        "Files Included = %s" % result["filesIncluded"],
        "Files Excluded = %s" % result["filesExcluded"],
        "Internal Workflow/Rule Artifacts Removed = %s" % result["internalArtifactsRemoved"],
        "Prohibited Internal Artifacts Remaining = %s" % result["prohibitedInternalArtifactsRemaining"],
        "Real Secret Findings Remaining = %s" % len(result["secretFindings"]),
        "Developer Absolute Path Findings Remaining = %s" % len(result["absolutePathFindings"]),
        "Backend Tests On Delivery Copy = %s" % result["backendTestVerified"],
        "Backend Package On Delivery Copy = %s" % result["backendPackageVerified"],
        "Frontend Build On Delivery Copy = %s" % result["frontendBuildVerified"],
        "zh-CN Build On Delivery Copy = %s" % result["zhCnBuildVerified"],
        "Docker Runtime From Delivery Copy = %s" % result["dockerRuntimeVerified"],
        "Customer Smoke From Delivery Copy = %s" % result["customerSmokeVerified"],
        "Generated/Synthetic Demo Images: %s" % result["generatedSyntheticDemoImages"],
        "Delivery Archive Created = %s" % ("YES" if result["archiveCreated"] else "NO"),
        "P8 Overall Status = %s" % result["status"],
        "",
        "## Architecture",
        "",
        "P8 creates a sanitized delivery copy from a validated customer project. P7 remains the frozen repair engine; P8 does not run another repair loop and does not mutate the benchmark source. The implementation reuses `requirement-workflow/tools/prepare_customer_delivery.py` and its Delivery Artifact Policy V1 classification contract.",
        "",
        "The delivery copy is separate from the source project. File classification is deterministic and every scanned file is recorded in `classification-decisions.json`. Unknown files are excluded conservatively and listed in the internal P8 evidence.",
        "",
        "## Sanitization",
        "",
        "Internal workflow directories, repair artifacts, validator evidence, canonical reports, rule documents, QA screenshots, `.git`, build outputs, caches, and `.env` files are excluded. P8 also performs copy-time text sanitization on the delivery copy to remove internal product-generation terminology and local development defaults without changing the benchmark source.",
        "",
        "## Customer Content",
        "",
        "The delivery artifact keeps backend source, frontend source, Docker definitions, Flyway migrations, runtime configuration, safe `.env.example`, and customer/demo media. P8 generates clean customer-facing `README.md`, `DEPLOYMENT.md`, `delivery-manifest.yaml`, and `delivery-manifest.json` in the delivery copy.",
        "",
        "## Validation",
        "",
        "Validation runs against the delivery copy only: backend tests, backend package, frontend dependency install, frontend build, zh-CN build, localization scan, media scan, isolated Docker runtime, role/auth smoke, internal artifact scan, secret scan, absolute path scan, and archive listing scan.",
        "",
        "## Pet Clinic",
        "",
        "Source path: `%s`" % result["sourceProject"],
        "Delivery path: `%s`" % result["deliveryProject"],
        "Source mutation count: `%s`" % result["sourceMutationCount"],
        "Files scanned/included/excluded: `%s/%s/%s`" % (result["filesScanned"], result["filesIncluded"], result["filesExcluded"]),
        "Delivery runtime result: `%s`" % result["dockerRuntimeVerified"],
        "Archive result: `%s`" % ("created" if result["archiveCreated"] else "not created"),
        "Final P8 status: `%s`" % result["status"],
    ]
    (repo_root() / "CANONICAL_P8_DELIVERY_AGENT_V1_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (Path(run_dir) / "CANONICAL_P8_DELIVERY_AGENT_V1_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser():
    parser = argparse.ArgumentParser(description="Canonical P8 Delivery Agent V1")
    parser.add_argument("--source-project", required=True)
    parser.add_argument("--delivery-output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--skip-docker", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    result = execute(args)
    if args.json:
        print(json.dumps({
            "status": result["status"],
            "sourceMutationCount": result["sourceMutationCount"],
            "filesScanned": result["filesScanned"],
            "filesIncluded": result["filesIncluded"],
            "filesExcluded": result["filesExcluded"],
            "deliveryProject": result["deliveryProject"],
        }, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
