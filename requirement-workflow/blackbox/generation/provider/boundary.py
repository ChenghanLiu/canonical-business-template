#!/usr/bin/env python3
"""Safe Codex customer generation boundary for Stage 2."""

import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import tempfile
from pathlib import Path

BLACKBOX_DIR = Path(__file__).resolve().parents[2]
if str(BLACKBOX_DIR) not in sys.path:
    sys.path.insert(0, str(BLACKBOX_DIR))

from freeze import file_hash
from findings import FINDING_CONTRACT_VERSION, FindingContractError, combine_evidence_refs, make_finding, validate_findings


CUSTOMER_ROOT = Path("/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers")
FORBIDDEN_DESKTOP_REPO = Path("/Users/liuchenghan/Desktop/canonical-business-template")
PROVIDER = "CODEX_CLI"
AUTH_MODE = "CODEX_MANAGED_CHATGPT_AUTH"
CODEX_CUSTOMER_SANDBOX = "workspace-write"
SELF_GRADING_FIELDS = {
    "requirementsPassed",
    "acceptancePassed",
    "businessValidation",
    "canonicalAcceptance",
    "acceptanceResults",
}


class BoundaryError(RuntimeError):
    pass


class ResultCaptureError(BoundaryError):
    pass


def realpath(path):
    return Path(path).expanduser().resolve()


def assert_under(child, parent, label):
    child_real = realpath(child)
    parent_real = realpath(parent)
    try:
        child_real.relative_to(parent_real)
    except ValueError as exc:
        raise BoundaryError("%s escapes approved root: %s" % (label, child_real)) from exc
    return child_real


def assert_safe_customer_workspace(workspace, customer_root=CUSTOMER_ROOT):
    workspace = Path(workspace)
    if ".." in workspace.parts:
        raise BoundaryError("Customer workspace path contains traversal.")
    root_real = realpath(customer_root)
    workspace_real = assert_under(workspace, root_real, "customer workspace")
    if workspace_real == root_real:
        raise BoundaryError("Customer workspace must be an isolated child, not the approved root itself.")
    if str(workspace_real).startswith(str(realpath(FORBIDDEN_DESKTOP_REPO))):
        raise BoundaryError("Desktop/iCloud repository path is forbidden.")
    return workspace_real


def assert_no_workspace_symlink_escape(workspace, customer_root=CUSTOMER_ROOT):
    workspace_real = assert_safe_customer_workspace(workspace, customer_root)
    escapes = []
    if workspace_real.exists():
        for path in workspace_real.rglob("*"):
            if not path.is_symlink():
                continue
            try:
                path.resolve().relative_to(workspace_real)
            except ValueError:
                escapes.append(str(path))
    if escapes:
        raise BoundaryError("Customer workspace contains symlink escape: %s" % ", ".join(sorted(escapes)))
    return workspace_real


def confined_codex_command(customer_workspace):
    workspace = realpath(customer_workspace)
    return [
        "codex", "--ask-for-approval", "never", "--sandbox", CODEX_CUSTOMER_SANDBOX,
        "exec", "--cd", str(workspace), "--skip-git-repo-check", "-",
    ]


def validate_codex_confinement(command, process_cwd, customer_workspace, customer_root=CUSTOMER_ROOT, result_path=None, framework_root=None):
    workspace = assert_no_workspace_symlink_escape(customer_workspace, customer_root)
    if realpath(process_cwd) != workspace:
        raise BoundaryError("Codex process cwd must equal the exact customer workspace.")
    if "danger-full-access" in command or CODEX_CUSTOMER_SANDBOX not in command:
        raise BoundaryError("Codex customer operation requires workspace-write confinement.")
    if "--add-dir" in command:
        raise BoundaryError("Codex customer operation must have one writable root.")
    try:
        cli_workspace = realpath(command[command.index("--cd") + 1])
    except (ValueError, IndexError):
        raise BoundaryError("Codex command must specify the exact --cd workspace.")
    if cli_workspace != workspace:
        raise BoundaryError("Codex --cd must equal the exact customer workspace.")
    if result_path is not None:
        assert_under(result_path, workspace, "canonical agent result")
    if framework_root is not None:
        framework = realpath(framework_root)
        if framework == workspace or workspace in framework.parents:
            raise BoundaryError("Framework repository cannot be inside the Codex writable root.")
    return {"status": "PASS", "sandbox": CODEX_CUSTOMER_SANDBOX, "writableRoots": [str(workspace)]}


def prepare_customer_workspace(run_id, customer_root=CUSTOMER_ROOT):
    if not str(run_id).strip() or any(part in str(run_id) for part in ["/", "\\", ".."]):
        raise BoundaryError("run_id must be a simple duplicate-safe name.")
    workspace = Path(customer_root) / run_id / "customer"
    workspace_real = assert_safe_customer_workspace(workspace, customer_root)
    workspace_real.mkdir(parents=True, exist_ok=False)
    return workspace_real


def planned_customer_workspace(run_id, customer_root=CUSTOMER_ROOT):
    if not str(run_id).strip() or any(part in str(run_id) for part in ["/", "\\", ".."]):
        raise BoundaryError("run_id must be a simple duplicate-safe name.")
    return assert_safe_customer_workspace(Path(customer_root) / run_id / "customer", customer_root)


def canonical_result_path_for_workspace(customer_workspace, customer_root=CUSTOMER_ROOT):
    workspace = assert_safe_customer_workspace(customer_workspace, customer_root)
    result_path = workspace / "generation-result.json"
    return assert_under(result_path, workspace, "generation result path")


def canonical_result_path_for_run(run_id, customer_root=CUSTOMER_ROOT):
    return canonical_result_path_for_workspace(planned_customer_workspace(run_id, customer_root), customer_root)


def list_source_files(root):
    root = realpath(root)
    ignored = {".git", "node_modules", "target", "dist", "build", "runs", ".DS_Store", "__pycache__"}
    files = []
    for path in root.rglob("*"):
        if any(part in ignored for part in path.parts):
            continue
        if path.is_file() and not path.is_symlink():
            files.append(path)
    return sorted(files)


def tree_hash(root):
    root = realpath(root)
    digest = hashlib.sha256()
    for path in list_source_files(root):
        rel = path.relative_to(root).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode("ascii"))
        digest.update(b"\0")
    return digest.hexdigest()


def snapshot_files(paths):
    return {str(realpath(path)): file_hash(path) for path in paths}


def verify_snapshot(snapshot, label):
    changed = []
    for path, old_hash in snapshot.items():
        current = Path(path)
        if not current.exists() or file_hash(current) != old_hash:
            changed.append(path)
    if changed:
        raise BoundaryError("%s mutated: %s" % (label, ", ".join(sorted(changed))))
    return 0


def provider_preflight():
    codex_path = shutil.which("codex")
    return {
        "provider": PROVIDER,
        "authenticationMode": AUTH_MODE,
        "openAiApiKeyRequired": False,
        "codexCliInstalled": bool(codex_path),
        "codexPath": codex_path or "",
        "managedAuthAssumed": bool(codex_path),
        "customerRootSafe": str(realpath(CUSTOMER_ROOT)).startswith("/Users/liuchenghan/Developer/"),
        "dockerInstalled": bool(shutil.which("docker")),
        "npmInstalled": bool(shutil.which("npm")),
        "mavenInstalled": bool(shutil.which("mvn")),
    }


class CodexCliProvider:
    def __init__(self, customer_root=CUSTOMER_ROOT, framework_root=None):
        self.customer_root = Path(customer_root)
        self.framework_root = Path(framework_root).resolve() if framework_root else None

    def command(self, customer_workspace):
        return confined_codex_command(customer_workspace)

    def run(self, prompt_path, customer_workspace, timeout_seconds):
        prompt = Path(prompt_path).read_text(encoding="utf-8")
        cmd = self.command(customer_workspace)
        validate_codex_confinement(
            cmd, customer_workspace, customer_workspace, self.customer_root,
            canonical_result_path_for_workspace(customer_workspace, self.customer_root), self.framework_root,
        )
        started = time.time()
        try:
            completed = subprocess.run(
                cmd,
                input=prompt,
                cwd=str(customer_workspace),
                universal_newlines=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=timeout_seconds,
            )
            return {
                "status": "PASS" if completed.returncode == 0 else "FAIL",
                "exitCode": completed.returncode,
                "stdout": completed.stdout,
                "stderr": completed.stderr,
                "durationSeconds": round(time.time() - started, 3),
            }
        except subprocess.TimeoutExpired as exc:
            return {"status": "TIMEOUT", "exitCode": None, "stdout": exc.stdout or "", "stderr": exc.stderr or "", "durationSeconds": round(time.time() - started, 3)}
        except KeyboardInterrupt:
            return {"status": "INTERRUPTED", "exitCode": None, "stdout": "", "stderr": "interrupted", "durationSeconds": round(time.time() - started, 3)}


def wait_for_result_path(path, settle_seconds=2.0, interval_seconds=0.1):
    deadline = time.time() + settle_seconds
    path = Path(path)
    while time.time() <= deadline:
        if path.exists() and path.stat().st_size > 0:
            return {"found": True, "settleSeconds": round(max(0, settle_seconds - (deadline - time.time())), 3)}
        time.sleep(interval_seconds)
    return {"found": path.exists(), "settleSeconds": settle_seconds}


def validate_generation_result_schema(result):
    findings = []
    required = ["schemaVersion", "status", "customerWorkspace", "compiledPromptHash", "backendBuild", "frontendBuild", "customerTests", "runtimeStartup", "generatedFilesSummary", "unresolvedGenerationIssues"]
    for key in required:
        if key not in result:
            findings.append("missing %s" % key)
    if result.get("schemaVersion") != 1:
        findings.append("schemaVersion must be 1")
    if result.get("status") not in {"GENERATED", "FAILED"}:
        findings.append("status must be GENERATED or FAILED")
    for key in ["backendBuild", "frontendBuild"]:
        if key in result and result.get(key) not in {"PASS", "FAIL", "NOT_PRESENT"}:
            findings.append("%s has invalid status" % key)
    if "runtimeStartup" in result and result.get("runtimeStartup") not in {"PASS", "FAIL", "NOT_RUN"}:
        findings.append("runtimeStartup has invalid status")
    tests = result.get("customerTests")
    if not isinstance(tests, dict):
        findings.append("customerTests must be an object")
    else:
        if tests.get("status") not in {"PASS", "FAIL", "NOT_PRESENT"}:
            findings.append("customerTests.status has invalid status")
        if not isinstance(tests.get("count"), int) or tests.get("count") < 0:
            findings.append("customerTests.count must be a nonnegative integer")
    for key in ["generatedFilesSummary", "unresolvedGenerationIssues"]:
        if key in result and not isinstance(result.get(key), list):
            findings.append("%s must be a list" % key)
    prompt_hash = result.get("compiledPromptHash")
    if not isinstance(prompt_hash, str) or not len(prompt_hash) == 64 or any(ch not in "0123456789abcdef" for ch in prompt_hash):
        findings.append("compiledPromptHash must be a lowercase sha256 hash")
    bad = sorted(SELF_GRADING_FIELDS.intersection(result.keys()))
    if bad:
        findings.append("self-grading fields present: %s" % ", ".join(bad))
    return {"status": "PASS" if not findings else "FAIL", "findings": findings}


def load_generation_result(result_path, expected_customer_workspace=None, expected_prompt_hash=None):
    path = Path(result_path)
    if not path.exists() or not path.is_file():
        raise ResultCaptureError("Structured generation result is missing.")
    if path.stat().st_size == 0:
        raise ResultCaptureError("Structured generation result is empty.")
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ResultCaptureError("Structured generation result is malformed.") from exc
    schema = validate_generation_result_schema(result)
    if schema["status"] != "PASS":
        raise ResultCaptureError("Structured generation result schema invalid: %s" % "; ".join(schema["findings"]))
    if expected_customer_workspace is not None and realpath(result.get("customerWorkspace")) != realpath(expected_customer_workspace):
        raise ResultCaptureError("Structured generation result customerWorkspace does not match canonical workspace.")
    if expected_prompt_hash is not None and result.get("compiledPromptHash") != expected_prompt_hash:
        raise ResultCaptureError("Structured result compiledPromptHash does not match compiled prompt.")
    return result


def run_command(cmd, cwd, timeout_seconds=180):
    started = time.time()
    try:
        completed = subprocess.run(
            cmd,
            cwd=str(cwd),
            universal_newlines=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout_seconds,
        )
        return {"status": "PASS" if completed.returncode == 0 else "FAIL", "exitCode": completed.returncode, "stdout": completed.stdout, "stderr": completed.stderr, "durationSeconds": round(time.time() - started, 3)}
    except subprocess.TimeoutExpired as exc:
        return {"status": "TIMEOUT", "exitCode": None, "stdout": exc.stdout or "", "stderr": exc.stderr or "", "durationSeconds": round(time.time() - started, 3)}


def detect_backend_kind(backend):
    backend = Path(backend)
    if not backend.exists():
        return {"backendExists": False, "backendKind": "NONE", "detectedBuildSystem": "NONE"}
    if (backend / "pom.xml").exists():
        return {"backendExists": True, "backendKind": "JAVA", "detectedBuildSystem": "MAVEN"}
    if (backend / "package.json").exists():
        return {"backendExists": True, "backendKind": "NODE", "detectedBuildSystem": "NPM"}
    python_metadata = [
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "Pipfile",
        "poetry.lock",
        "uv.lock",
    ]
    detected = [name for name in python_metadata if (backend / name).exists()]
    if detected:
        return {"backendExists": True, "backendKind": "PYTHON", "detectedBuildSystem": "PYTHON_METADATA", "metadataFiles": detected}
    return {"backendExists": True, "backendKind": "UNKNOWN", "detectedBuildSystem": "UNSUPPORTED_BUILD_SYSTEM"}


def command_tail(result, limit=4000):
    trimmed = dict(result)
    for key in ["stdout", "stderr"]:
        value = trimmed.get(key) or ""
        if len(value) > limit:
            trimmed[key] = value[-limit:]
    return trimmed


def python_executable():
    return shutil.which("python3") or shutil.which("python") or sys.executable


def venv_python_path(venv_dir):
    if os.name == "nt":
        return Path(venv_dir) / "Scripts" / "python.exe"
    return Path(venv_dir) / "bin" / "python"


def has_python_tests(backend):
    tests_dir = Path(backend) / "tests"
    if not tests_dir.exists():
        return False
    return any(path.suffix == ".py" for path in tests_dir.rglob("*.py"))


def declared_pytest(backend):
    backend = Path(backend)
    metadata_names = ["requirements.txt", "requirements-dev.txt", "pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini"]
    for name in metadata_names:
        path = backend / name
        if path.exists() and "pytest" in path.read_text(encoding="utf-8", errors="ignore").lower():
            return True
    return False


def count_python_tests(backend):
    tests_dir = Path(backend) / "tests"
    if not tests_dir.exists():
        return 0
    return len([path for path in tests_dir.rglob("test*.py") if path.is_file()])


def python_compile_targets(backend, venv_dir):
    backend = Path(backend)
    venv_dir = Path(venv_dir).resolve()
    targets = []
    for path in sorted(backend.iterdir()):
        if path.resolve() == venv_dir:
            continue
        if path.name.startswith("."):
            continue
        if path.is_dir():
            if any(child.suffix == ".py" for child in path.rglob("*.py")):
                targets.append(path.name)
        elif path.suffix == ".py":
            targets.append(path.name)
    return targets or ["."]


def verify_python_backend(backend, timeout_seconds=300):
    backend = Path(backend)
    started = time.time()
    interpreter = python_executable()
    evidence = {
        "status": "FAIL",
        "backendKind": "PYTHON",
        "detectedBuildSystem": "PYTHON_METADATA",
        "pythonExecutable": interpreter or "",
        "pythonVersion": "",
        "dependencyInstallStatus": "NOT_RUN",
        "syntaxValidationStatus": "NOT_RUN",
        "customerTestStatus": "NOT_PRESENT",
        "customerTestCount": 0,
        "commands": [],
    }
    if not interpreter:
        evidence.update({"status": "ENVIRONMENT_BLOCKED", "reason": "No Python interpreter found.", "durationSeconds": round(time.time() - started, 3)})
        return evidence
    with tempfile.TemporaryDirectory(prefix="bb-stage2-python-venv-", dir=str(backend)) as venv_dir:
        venv = run_command([interpreter, "-m", "venv", venv_dir], backend, timeout_seconds)
        evidence["commands"].append({"name": "venv", "result": command_tail(venv)})
        if venv["status"] != "PASS":
            evidence.update({"status": "ENVIRONMENT_BLOCKED", "reason": "Python virtual environment creation failed.", "durationSeconds": round(time.time() - started, 3)})
            return evidence
        py = str(venv_python_path(venv_dir))
        version = run_command([py, "--version"], backend, 30)
        evidence["commands"].append({"name": "python-version", "result": command_tail(version)})
        evidence["pythonVersion"] = ((version.get("stdout") or "") + (version.get("stderr") or "")).strip()

        install_results = []
        for req in ["requirements.txt", "requirements-dev.txt"]:
            req_path = backend / req
            if req_path.exists():
                result = run_command([py, "-m", "pip", "install", "-r", req], backend, timeout_seconds)
                install_results.append(result)
                evidence["commands"].append({"name": "pip-install-%s" % req, "result": command_tail(result)})
                if result["status"] != "PASS":
                    evidence.update({"status": "FAIL", "dependencyInstallStatus": "FAIL", "durationSeconds": round(time.time() - started, 3)})
                    return evidence
        evidence["dependencyInstallStatus"] = "PASS" if install_results else "NOT_PRESENT"

        compile_result = run_command([py, "-m", "compileall", "-q"] + python_compile_targets(backend, venv_dir), backend, timeout_seconds)
        evidence["commands"].append({"name": "compileall", "result": command_tail(compile_result)})
        evidence["syntaxValidationStatus"] = compile_result["status"]
        if compile_result["status"] != "PASS":
            evidence.update({"status": "FAIL", "durationSeconds": round(time.time() - started, 3)})
            return evidence

        evidence["customerTestCount"] = count_python_tests(backend)
        if has_python_tests(backend) and declared_pytest(backend):
            test_result = run_command([py, "-m", "pytest"], backend, timeout_seconds)
            evidence["commands"].append({"name": "pytest", "result": command_tail(test_result)})
            evidence["customerTestStatus"] = test_result["status"]
            if test_result["status"] != "PASS":
                evidence.update({"status": "FAIL", "durationSeconds": round(time.time() - started, 3)})
                return evidence
        elif has_python_tests(backend):
            evidence["customerTestStatus"] = "UNSUPPORTED_BUILD_SYSTEM"

    evidence.update({"status": "PASS", "durationSeconds": round(time.time() - started, 3)})
    return evidence


NPM_NO_TEST_PLACEHOLDER = 'echo "Error: no test specified" && exit 1'


def node_scripts(folder):
    package = json.loads((Path(folder) / "package.json").read_text(encoding="utf-8"))
    if not isinstance(package, dict) or not isinstance(package.get("scripts", {}), dict):
        raise ValueError("package.json and scripts must be objects.")
    return package.get("scripts", {})


def node_script(scripts, name):
    if name not in scripts:
        return None
    command = scripts[name]
    if not isinstance(command, str) or not command.strip():
        raise ValueError("scripts.%s must be a non-empty command string." % name)
    return command


def verify_node_backend(backend, timeout_seconds=300):
    backend = Path(backend)
    started = time.time()
    evidence = {
        "status": "FAIL", "backendKind": "NODE", "detectedBuildSystem": "NPM",
        "dependencyInstallStatus": "NOT_RUN", "buildStatus": "NOT_RUN",
        "syntaxValidationStatus": "NOT_RUN", "commands": [],
    }

    def finish(status, reason=""):
        evidence.update({"status": status, "durationSeconds": round(time.time() - started, 3)})
        if reason:
            evidence["reason"] = reason
        return evidence

    def check(name, command, status_key):
        try:
            result = run_command(command, backend, timeout_seconds)
        except OSError as exc:
            result = {"status": "ENVIRONMENT_BLOCKED", "exitCode": None, "stderr": str(exc)}
        evidence["commands"].append({"name": name, "command": command, "result": command_tail(result)})
        evidence[status_key] = result["status"]
        return result

    try:
        build = node_script(node_scripts(backend), "build")
    except (ValueError, OSError) as exc:
        return finish("FAIL", "Invalid Node build metadata: %s" % exc)

    locked = any((backend / name).is_file() for name in ["package-lock.json", "npm-shrinkwrap.json"])
    install = check("npm-install", ["npm", "ci" if locked else "install", "--no-audit", "--no-fund"], "dependencyInstallStatus")
    if install["status"] != "PASS":
        return finish(install["status"], "Node dependency installation failed.")
    if build is not None:
        result = check("npm-build", ["npm", "run", "build"], "buildStatus")
        return finish(result["status"], "Node build failed." if result["status"] != "PASS" else "")

    # No declared build: verify source syntax, without guessing a start command.
    targets = []
    for folder, dirs, files in os.walk(str(backend)):
        dirs[:] = sorted(name for name in dirs if name not in {"node_modules", ".git", ".cache", "coverage"})
        for name in sorted(files):
            path = Path(folder) / name
            if path.suffix in {".js", ".mjs", ".cjs"} and path.is_file() and not path.is_symlink():
                targets.append("./" + path.relative_to(backend).as_posix())
    if not targets:
        return finish("UNSUPPORTED_BUILD_SYSTEM", "No declared Node build script or JavaScript source for syntax verification.")
    evidence["buildStatus"] = "NOT_PRESENT"
    for target in targets:
        result = check("node-check", ["node", "--check", target], "syntaxValidationStatus")
        if result["status"] != "PASS":
            return finish(result["status"], "Node syntax verification failed: %s" % target)
    return finish("PASS")


def verify_backend_build(customer_workspace, timeout_seconds=300):
    backend = Path(customer_workspace) / "backend"
    detection = detect_backend_kind(backend)
    if not detection["backendExists"]:
        return {"status": "NOT_PRESENT", "backendKind": "NONE", "detectedBuildSystem": "NONE", "durationSeconds": 0}
    if detection["detectedBuildSystem"] == "MAVEN":
        result = run_command(["mvn", "test"], backend, timeout_seconds)
        result.update({"backendKind": "JAVA", "detectedBuildSystem": "MAVEN"})
        return result
    if detection["detectedBuildSystem"] == "NPM":
        return verify_node_backend(backend, timeout_seconds)
    if detection["backendKind"] == "PYTHON":
        result = verify_python_backend(backend, timeout_seconds)
        result.update(detection)
        return result
    return {"status": "UNSUPPORTED_BUILD_SYSTEM", "backendKind": detection["backendKind"], "detectedBuildSystem": detection["detectedBuildSystem"], "durationSeconds": 0}


def verify_frontend_build(customer_workspace):
    frontend = Path(customer_workspace) / "frontend"
    if not frontend.exists() or not (frontend / "package.json").exists():
        return {"status": "NOT_PRESENT", "durationSeconds": 0}
    if not (frontend / "node_modules").exists():
        install = run_command(["npm", "install"], frontend, 300)
        if install["status"] != "PASS":
            return install
    return run_command(["npm", "run", "build"], frontend, 300)


def run_customer_tests(customer_workspace):
    results = []
    for folder in [Path(customer_workspace) / "backend", Path(customer_workspace) / "frontend"]:
        if not folder.exists():
            continue
        if (folder / "pom.xml").exists():
            results.append(run_command(["mvn", "test"], folder, 300))
        elif (folder / "package.json").exists():
            try:
                test = node_script(node_scripts(folder), "test")
            except (ValueError, OSError) as exc:
                results.append({"status": "FAIL", "reason": "Invalid Node test metadata: %s" % exc})
                continue
            if test is not None and test != NPM_NO_TEST_PLACEHOLDER:
                results.append(run_command(["npm", "test"], folder, 300))
        elif detect_backend_kind(folder).get("backendKind") == "PYTHON" and has_python_tests(folder) and declared_pytest(folder):
            results.append(verify_python_backend(folder, 300))
    if not results:
        return {"status": "NOT_PRESENT", "count": 0}
    return {"status": "PASS" if all(item["status"] == "PASS" for item in results) else "FAIL", "count": len(results), "results": results}


def verify_runtime_startup(customer_workspace, run_id, timeout_seconds=180):
    compose = Path(customer_workspace) / "docker-compose.yml"
    if not compose.exists() or not shutil.which("docker"):
        return {"status": "NOT_RUN", "backendReachable": False, "frontendReachable": False, "durationSeconds": 0}
    project = "bb_stage2_%s_%s" % (os.getpid(), "".join(ch for ch in run_id.lower() if ch.isalnum())[:24])
    started = time.time()
    up = run_command(["docker", "compose", "-p", project, "up", "-d", "--build"], customer_workspace, timeout_seconds)
    evidence = {"status": "FAIL", "composeProject": project, "backendReachable": False, "frontendReachable": False, "up": up, "durationSeconds": round(time.time() - started, 3)}
    if up["status"] == "PASS":
        ps = run_command(["docker", "compose", "-p", project, "ps"], customer_workspace, 60)
        evidence["ps"] = ps
        evidence["status"] = "PASS" if ps["status"] == "PASS" else "FAIL"
        evidence["backendReachable"] = evidence["status"] == "PASS"
        evidence["frontendReachable"] = evidence["status"] == "PASS"
    down = run_command(["docker", "compose", "-p", project, "down", "-v"], customer_workspace, 120)
    evidence["cleanup"] = down
    evidence["durationSeconds"] = round(time.time() - started, 3)
    return evidence


def source_hash(customer_workspace):
    return tree_hash(customer_workspace)


def summarize_text(value, limit=2000):
    value = value or ""
    if len(value) <= limit:
        return value
    return value[:limit] + "...[truncated]"


def stage2_findings(result, evidence_path):
    """Emit repair findings from check outcomes, without interpreting customer code."""
    findings = []
    checks = [
        ("backendBuild", "Backend build verification passes."),
        ("frontendBuild", "Frontend build verification passes."),
        ("customerTests", "Declared customer tests pass."),
        ("runtimeStartup", "Customer runtime startup verification passes."),
    ]
    for key, expected in checks:
        check = result.get(key)
        if check is None:
            continue
        if not isinstance(check, dict):
            raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: %s result must be an object" % key)
        status = check.get("status")
        if status in {"PASS", "NOT_PRESENT", "NOT_RUN"}:
            continue
        if status not in {"FAIL", "TIMEOUT", "ENVIRONMENT_BLOCKED", "UNSUPPORTED_BUILD_SYSTEM"}:
            raise FindingContractError("FRAMEWORK_FINDING_CONTRACT_ERROR: invalid %s check status" % key)
        default_owner = "CUSTOMER_CODE"
        if status in {"ENVIRONMENT_BLOCKED", "TIMEOUT"}:
            default_owner = "ENVIRONMENT"
        elif status == "UNSUPPORTED_BUILD_SYSTEM":
            default_owner = "FRAMEWORK"
        detail = check.get("reason") or check.get("stderr") or check.get("stdout") or ""
        actual = "%s returned %s (exitCode=%s). %s" % (key, status, check.get("exitCode"), summarize_text(detail, 500))
        refs = combine_evidence_refs(
            [str(Path(evidence_path).resolve()) + "#/" + key], check.get("evidenceRefs", []),
        )
        findings.append(make_finding(
            "stage2:%s" % key, "STAGE_2_GENERATION", check.get("failureOwner", default_owner),
            expected, actual.strip(), evidence_refs=refs,
        ))
    return validate_findings(findings)


def execute_stage2_generation(framework_root, compiled_prompt_path, prompt_manifest_path, frozen_input_paths, run_id, provider=None, timeout_seconds=180, customer_root=CUSTOMER_ROOT):
    framework_root = realpath(framework_root)
    if framework_root == realpath(FORBIDDEN_DESKTOP_REPO) or str(framework_root).startswith(str(realpath(FORBIDDEN_DESKTOP_REPO))):
        raise BoundaryError("Forbidden Desktop/iCloud framework repository.")
    compiled_prompt_path = require_existing(compiled_prompt_path, "compiled prompt")
    prompt_manifest_path = require_existing(prompt_manifest_path, "prompt manifest")
    frozen_input_paths = [require_existing(path, "frozen input") for path in frozen_input_paths]
    customer_workspace = prepare_customer_workspace(run_id, customer_root)
    result_path = canonical_result_path_for_workspace(customer_workspace, customer_root)

    framework_before = tree_hash(framework_root)
    frozen_before = snapshot_files([compiled_prompt_path, prompt_manifest_path] + frozen_input_paths)
    provider = provider or CodexCliProvider()
    timings = {}

    start = time.time()
    invocation = provider.run(compiled_prompt_path, customer_workspace, timeout_seconds)
    timings["codexGenerationSeconds"] = invocation.get("durationSeconds", round(time.time() - start, 3))
    verify_snapshot(frozen_before, "frozen inputs and prompt artifacts")
    framework_after = tree_hash(framework_root)
    if framework_before != framework_after:
        raise BoundaryError("framework customer-generation agent modifications = nonzero")

    prompt_manifest = json.loads(prompt_manifest_path.read_text(encoding="utf-8"))
    prompt_hash = prompt_manifest.get("hashes", {}).get("compiledGenerationPromptHash") or file_hash(compiled_prompt_path)
    capture_start = time.time()
    settle = wait_for_result_path(result_path)
    timings["resultEmissionCaptureSeconds"] = round(time.time() - capture_start, 3)
    try:
        structured = load_generation_result(result_path, customer_workspace, prompt_hash)
        structured_error = ""
    except ResultCaptureError as exc:
        structured = {}
        structured_error = str(exc)
    wrong_path = customer_workspace.parent / "generation-result.json"
    wrong_path_evidence = str(wrong_path) if wrong_path.exists() else ""

    if structured_error:
        backend = {"status": "NOT_RUN", "reason": structured_error, "durationSeconds": 0}
        frontend = {"status": "NOT_RUN", "reason": structured_error, "durationSeconds": 0}
        tests = {"status": "NOT_RUN", "count": 0, "reason": structured_error}
        runtime = {"status": "NOT_RUN", "backendReachable": False, "frontendReachable": False, "reason": structured_error, "durationSeconds": 0}
    else:
        build_start = time.time()
        backend = verify_backend_build(customer_workspace)
        timings["backendBuildSeconds"] = backend.get("durationSeconds", round(time.time() - build_start, 3))
        frontend = verify_frontend_build(customer_workspace)
        timings["frontendBuildSeconds"] = frontend.get("durationSeconds", 0)
        tests = run_customer_tests(customer_workspace)
        runtime = verify_runtime_startup(customer_workspace, run_id, timeout_seconds)
        timings["runtimeStartupSeconds"] = runtime.get("durationSeconds", 0)
    timings["totalStage2Seconds"] = round(time.time() - start, 3)

    stage2_status = "PASS_TO_BLACK_BOX_VALIDATION" if (
        invocation.get("status") == "PASS"
        and not structured_error
        and backend.get("status") in {"PASS", "NOT_PRESENT"}
        and frontend.get("status") in {"PASS", "NOT_PRESENT"}
        and tests.get("status") in {"PASS", "NOT_PRESENT"}
        and runtime.get("status") in {"PASS", "NOT_RUN"}
    ) else "FAIL"
    result = {
        "schemaVersion": 1,
        "stage": "BLACK_BOX_AGENTIC_STAGE_2_GENERATION",
        "status": stage2_status,
        "provider": PROVIDER,
        "authenticationMode": AUTH_MODE,
        "businessAcceptanceExecuted": False,
        "compiledGenerationPromptHash": prompt_hash,
        "customerWorkspace": str(customer_workspace),
        "canonicalGenerationResultPath": str(result_path),
        "customerSourceHash": source_hash(customer_workspace),
        "invocation": {
            "status": invocation.get("status"),
            "exitCode": invocation.get("exitCode"),
            "durationSeconds": invocation.get("durationSeconds"),
            "stdoutSummary": summarize_text(invocation.get("stdout")),
            "stderrSummary": summarize_text(invocation.get("stderr")),
        },
        "structuredGenerationResult": structured,
        "structuredGenerationResultError": structured_error,
        "wrongPathResultEvidence": wrong_path_evidence,
        "resultSettle": settle,
        "backendBuild": backend,
        "frontendBuild": frontend,
        "customerTests": tests,
        "runtimeStartup": runtime,
        "frameworkChangesDuringGeneration": 0,
        "frozenInputChangesDuringGeneration": 0,
        "timings": timings,
    }
    evidence_path = customer_workspace.parent / "stage2-generation-result.json"
    result["findingContractVersion"] = FINDING_CONTRACT_VERSION
    result["findings"] = stage2_findings(result, evidence_path)
    evidence_path.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def require_existing(path, label):
    path = Path(path)
    if not path.exists():
        raise BoundaryError("%s does not exist: %s" % (label, path))
    return realpath(path)


def install_interrupt_handler():
    previous = signal.getsignal(signal.SIGINT)

    def handler(signum, frame):
        raise KeyboardInterrupt()

    signal.signal(signal.SIGINT, handler)
    return previous
