"""Versioned integration contract for future generated Spring Boot/Vue apps.

This is structural eligibility, not a build or business-acceptance oracle.
Unversioned historical prompts retain their original contract.
"""

import json
from pathlib import Path
import re
import shlex
import xml.etree.ElementTree as ET

from freeze import data_hash
from generation.stage2_runtime import compose_bindings, RuntimeCoordinateError


CONTRACT = {
    "version": "canonical-spring-boot-vue-v1",
    "requiredFiles": ["backend/pom.xml", "backend/Dockerfile", "frontend/package.json",
                      "frontend/Dockerfile", "docker-compose.yml", "README.md"],
    "requiredDirectories": ["backend/src/main/java", "frontend/src"],
    "frontendOutput": "frontend/dist/index.html",
    "rules": [
        "MUST implement a Java/Spring Boot/Maven web backend rooted at backend/ and a Vue/Vite web frontend rooted at frontend/.",
        "MUST keep nonempty source-owned integration files and source directories listed below. backend/src/main/java must contain Java source; frontend/src must contain frontend source.",
        "MUST declare Spring Boot in backend/pom.xml and vue and vite in frontend/package.json dependencies or devDependencies. backend/ supports mvn clean package (including tests).",
        "MUST declare npm run build as a terminating production build, producing frontend/dist/index.html and deployable assets. A separate dev script may launch a server. Do not use a dev/serve/preview server or watch-mode build as scripts.build, including through npm-script aliases.",
        "MUST provide one source-owned docker-compose.yml, with exactly two source-built application services: one build context ./backend and one ./frontend, each using that root's Dockerfile. Image-only supporting services such as a database are allowed. Do not gate the application services behind Compose profiles.",
        "MUST declare exactly one unambiguous TCP target port per application service in Compose ports or expose (1-65535). Service names and numeric ports are not fixed; use the declared service name/port consistently. Dynamic host publishing is owned by the framework.",
        "MUST connect both application services on a shared Compose network. The production frontend Dockerfile serves its built dist, with frontend API requests routed/proxied to the backend's declared service/port, not a machine-local host port. Build/runtime verification checks actual connectivity and serving.",
        "MUST NOT move the Maven application to repository root, merge backend/frontend source roots, substitute Gradle or a Node/Python backend, invent another application topology, or omit the required integration files. Topology changes are not architectural improvements under this interface.",
        "MUST document portable startup, access and shutdown in README.md; preserve stable acceptance hooks and independently required delivery/asset contracts.",
        "MAY choose Java packages, persistence models, business routes, DTOs, Vue components, page composition and visual design inside these integration boundaries. No fixed business/UI composition is required.",
        "Structural PASS proves integration eligibility only. It does not prove successful builds/runtime, and engineering PASS does not prove customer acceptance. Engineering remains the authority for actual commands, artifacts and HTTP behavior.",
    ],
}


def contract_identity():
    return {"version": CONTRACT["version"], "sha256": data_hash(CONTRACT)}


def contract_prompt():
    return "\n".join([
        "# Canonical Application Generation Contract", json.dumps(contract_identity(), sort_keys=True),
        "The following MUST rules are normative for every configured generation model.",
        *["- " + rule for rule in CONTRACT["rules"]],
        "Required files: " + ", ".join("`" + p + "`" for p in CONTRACT["requiredFiles"]),
        "Required directories: " + ", ".join("`" + p + "`" for p in CONTRACT["requiredDirectories"]),
        "Required production entry: `" + CONTRACT["frontendOutput"] + "`.",
    ])


def validate_prompt_contract(prompt_text, identity):
    """Do not silently treat a damaged versioned prompt as a legacy prompt."""
    if identity is None:
        if "# Canonical Application Generation Contract" in prompt_text:
            raise ValueError("Versioned generation prompt is missing its contract identity")
    elif identity != contract_identity() or contract_prompt() not in prompt_text:
        raise ValueError("Generation prompt and frozen contract identity are inconsistent")


def build_script_problem(scripts, name="build", seen=()):
    """Recognize known persistent commands/aliases; never infer arbitrary shell code."""
    if not isinstance(scripts, dict) or not isinstance(scripts.get(name), str) or not scripts[name].strip():
        return "Missing nonempty npm script: " + name
    if name in seen:
        return "Recursive npm build script: " + name
    try:
        lexer = shlex.shlex(scripts[name], posix=True, punctuation_chars=";&|()")
        lexer.whitespace_split = True
        tokens = list(lexer)
    except ValueError:
        return "Malformed shell quoting in npm build script"
    segments = [[]]
    for token in tokens:
        if token and all(c in ";&|()" for c in token):
            segments.append([])
        else:
            segments[-1].append(token)
    for args in segments:
        while args and (re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*=.*", args[0]) or args[0] in {"env", "cross-env"}):
            args = args[1:]
        if not args:
            continue
        command = Path(args[0]).name
        if command == "npm" and len(args) > 1:
            rest = args[2:]
            alias = rest[0] if args[1] in {"run", "run-script"} and rest else ("start" if args[1] == "start" else None)
            if alias:
                problem = build_script_problem(scripts, alias, (*seen, name))
                if problem:
                    return problem
            if args[1] == "exec":
                args = rest
            else:
                continue
        elif command == "npx":
            args = args[1:]
        while args and args[0] in {"--", "--no-install", "--yes"}:
            args = args[1:]
        if args and Path(args[0]).name == "vite":
            if any(a in {"--help", "-h", "--version", "-v"} for a in args[1:]):
                continue  # Terminating, but engineering must still require artifacts.
            server = len(args) < 2 or args[1] in {"serve", "dev", "preview"} or "build" not in args[1:]
            watch = any(a in {"--watch", "-w", "--watch=true"} for a in args[1:])
            if server or watch:
                return "Persistent Vite server/watch command is not a production build: " + " ".join(args)
    return ""


def structural_preflight(workspace, identity, run_command):
    if identity is None:
        return {"status": "NOT_PRESENT", "reason": "Unversioned historical generation contract; not retroactively enforced."}
    result = {"contract": identity, "status": "FAIL", "failureOwner": "CUSTOMER_CODE", "repairable": True, "violations": []}
    if identity != contract_identity():
        return dict(result, failureOwner="FRAMEWORK", repairable=False, reason="Unknown or changed generation contract identity")
    root = Path(workspace).resolve()
    errors = result["violations"]
    for name in CONTRACT["requiredFiles"]:
        p = root / name
        if not p.is_file() or p.is_symlink() or not p.stat().st_size:
            errors.append("Missing regular nonempty integration file: " + name)
    for name in CONTRACT["requiredDirectories"]:
        p = root / name
        if not p.is_dir() or any((root / Path(*Path(name).parts[:i])).is_symlink() for i in range(1, len(Path(name).parts) + 1)):
            errors.append("Missing regular source directory: " + name)
    if (root / "pom.xml").exists() or (root / "src").exists():
        errors.append("Root Maven/source layout is outside the canonical backend/ root")
    if any((root / "backend" / name).exists() for name in ("build.gradle", "build.gradle.kts", "package.json", "pyproject.toml")):
        errors.append("Alternative backend build entry is outside the Maven contract")
    if not list((root / "backend/src/main/java").rglob("*.java")):
        errors.append("backend/src/main/java must contain Java source")
    if not any(p.is_file() for p in (root / "frontend/src").rglob("*")):
        errors.append("frontend/src must contain source")
    try:
        pom = ET.parse(root / "backend/pom.xml").getroot()
        if not any(node.tag.split("}")[-1] == "groupId" and (node.text or "").strip() == "org.springframework.boot" for node in pom.iter()):
            errors.append("backend/pom.xml must declare Spring Boot")
    except (OSError, ET.ParseError) as exc:
        errors.append("Invalid backend Maven metadata: " + str(exc))
    try:
        package = json.loads((root / "frontend/package.json").read_text(encoding="utf-8"))
        dependencies = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
        if not all(dependencies.get(name) for name in ("vue", "vite")):
            errors.append("Frontend must declare vue and vite dependencies")
        problem = build_script_problem(package.get("scripts"))
        if problem:
            errors.append(problem)
        for hook in ("prebuild", "postbuild"):
            if isinstance(package.get("scripts"), dict) and hook in package["scripts"]:
                problem = build_script_problem(package["scripts"], hook)
                if problem:
                    errors.append(problem)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        errors.append("Invalid frontend metadata: " + str(exc))
    extra_compose = [name for name in ("compose.yaml", "compose.yml", "docker-compose.yaml") if (root / name).exists()]
    if extra_compose:
        errors.append("Ambiguous Compose entry files: " + ", ".join(extra_compose))
    if not errors:
        # Compose's own parser handles YAML, merges and interpolation; no runtime is started.
        try:
            config = run_command(["docker", "compose", "-f", str(root / "docker-compose.yml"), "config", "--format", "json"], root, 30)
        except OSError as exc:
            config = {"status": "ENVIRONMENT_BLOCKED", "reason": str(exc)}
        result["composeInspection"] = config
        if config["status"] != "PASS":
            environmental = config["status"] in {"TIMEOUT", "ENVIRONMENT_BLOCKED"} or "not a docker command" in config.get("stderr", "")
            return dict(result, status="ENVIRONMENT_BLOCKED" if environmental else "FAIL",
                        failureOwner="ENVIRONMENT" if environmental else "CUSTOMER_CODE", repairable=not environmental,
                        reason="Compose structural inspection did not complete: " + (config.get("reason") or config.get("stderr", "")))
        try:
            normalized = json.loads(config["stdout"])
            runtime = compose_bindings(normalized, root)
            services = normalized["services"]
            if sum(bool(s.get("build")) for s in services.values()) != 2 or runtime["backendService"] == runtime["frontendService"]:
                errors.append("Exactly two distinct source-built application services are required")
            for layer in ("backend", "frontend"):
                service = services[runtime[layer + "Service"]]
                build = service["build"]
                context = Path(build["context"]).resolve()
                if context != root / layer or (context / build.get("dockerfile", "Dockerfile")).resolve() != root / layer / "Dockerfile":
                    errors.append(layer + " service must build its canonical source root/Dockerfile")
                if service.get("profiles") or service.get("network_mode"):
                    errors.append(layer + " service must start without profiles or network_mode overrides")
                declared_tcp = {int(port["target"]) for port in service.get("ports", []) if port.get("protocol", "tcp") == "tcp"}
                declared_tcp.update(int(str(port).split("/")[0]) for port in service.get("expose", [])
                                    if "/" not in str(port) or str(port).split("/")[1] == "tcp")
                if declared_tcp != {runtime[layer + "Port"]}:
                    errors.append(layer + " service must declare its single TCP target port in Compose ports or expose")
            network_sets = [set(services[runtime[layer + "Service"]].get("networks") or {"default": None}) for layer in ("backend", "frontend")]
            if not network_sets[0].intersection(network_sets[1]):
                errors.append("Application services must share a Compose network")
            result["runtimeCoordinates"] = runtime
        except (ValueError, KeyError, TypeError, AttributeError, RuntimeCoordinateError) as exc:
            errors.append("Invalid canonical Compose mapping: " + str(exc))
    result.update(status="FAIL" if errors else "PASS", reason="; ".join(errors))
    return result
