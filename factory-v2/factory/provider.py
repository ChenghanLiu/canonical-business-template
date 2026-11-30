"""Small Codex CLI subprocess boundary; no pipeline decisions."""
import json
import hashlib
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time
from .process import write_json

DEFAULT_MODEL = 'gpt-6.1-sol'
DEFAULT_TIMEOUTS = {'builder': 3600, 'fixer': 1800, 'finisher': 1800}
BUNDLED_CODEX = Path('/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex')
LEGACY_BUNDLED_CODEX = Path('/Applications/ChatGPT.app/Contents/Resources/codex')


class ImageHandoffUnsupported(RuntimeError):
    """No text-only fallback when native CLI image attachment is unavailable."""


def resolve_executable(configured=None):
    found = shutil.which(str(configured) if configured is not None else 'codex')
    if found:
        return str(Path(found).resolve())
    if configured is not None:
        raise FileNotFoundError(f'Configured Codex executable not found or not executable: {configured}')
    if sys.platform == 'darwin':
        for bundled in (BUNDLED_CODEX, LEGACY_BUNDLED_CODEX):
            if bundled.is_file() and os.access(bundled, os.X_OK):
                return str(bundled.resolve())
    raise FileNotFoundError('Codex executable not found or not executable on PATH or at the macOS ChatGPT bundle locations')


def redact(value):
    for key, secret in os.environ.items():
        if re.search(r'TOKEN|SECRET|PASSWORD|API_KEY', key, re.I) and len(secret) >= 6:
            value = value.replace(secret, '[REDACTED]')
    value = re.sub(r'(?i)(bearer\s+)[^\s"\x27]+', r'\1[REDACTED]', value)
    value = re.sub(r'\bsk-[A-Za-z0-9_-]{10,}', '[REDACTED]', value)
    return re.sub(r'(?i)(["\x27]?(?:password|api[_-]?key|access_token|refresh_token)["\x27]?\s*[:=]\s*["\x27]?)[^\s,"\x27}]+',
                  r'\1[REDACTED]', value)


def events_from(stdout):
    events = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def redact_capture(value):
    def clean(item):
        if isinstance(item, dict):
            return {key: '[REDACTED]' if re.search(r'password|api[_-]?key|(?:access|refresh)_token', key, re.I)
                    else clean(child) for key, child in item.items()}
        if isinstance(item, list):
            return [clean(child) for child in item]
        return redact_capture(item) if isinstance(item, str) else item
    lines = []
    for line in value.splitlines():
        try:
            parsed = json.loads(line)
        except ValueError:
            parsed = None
        # Walk event objects so escaped credentials inside message text are redacted too.
        lines.append(json.dumps(clean(parsed), ensure_ascii=False) if isinstance(parsed, (dict, list)) else redact(line))
    return '\n'.join(lines) + ('\n' if value.endswith('\n') else '')


def bounded(value, limit):
    value = redact_capture(value)
    if len(value) <= limit:
        return value
    marker = '\n...[truncated]...\n'
    half = (limit - len(marker)) // 2
    return value[:half] + marker + value[-half:]


def stop(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        return process.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        return process.communicate()


class CodexProvider:
    def __init__(self, *, executable=None, model=None, timeout=None, max_attempts=2, transport='auto'):
        self.executable = str(executable) if executable is not None else None
        self.model = os.environ.get('CODEX_MODEL', DEFAULT_MODEL) if model is None else model
        if not isinstance(self.model, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', self.model):
            raise ValueError('CODEX_MODEL must be an explicit nonempty model identifier')
        if max_attempts not in (1, 2) or (timeout is not None and timeout <= 0):
            raise ValueError('Provider needs a positive timeout and at most two attempts')
        if transport not in ('auto', 'https'):
            raise ValueError('Provider transport must be auto or https')
        self.timeout, self.max_attempts = timeout, max_attempts
        self.transport = transport

    def supports_images(self):
        if not hasattr(self, 'image_support_receipt'):
            try:
                executable = resolve_executable(self.executable)
                probe = subprocess.run([executable, 'exec', '--help'], capture_output=True,
                                       text=True, timeout=10)
                supported = probe.returncode == 0 and bool(re.search(r'(?m)^\s+-i, --image\b', probe.stdout))
                self.image_support_receipt = {'supported': supported, 'executable': executable,
                                              'method': 'local exec --help; no inference'}
            except (OSError, subprocess.TimeoutExpired) as exc:
                self.image_support_receipt = {'supported': False, 'error': str(exc)}
        return self.image_support_receipt['supported']

    def invoke(self, role, prompt, workspace, evidence, receipts, *, schema=None, images=None):
        if role not in DEFAULT_TIMEOUTS:
            raise ValueError('Unknown provider role')
        image_inputs = []
        if images is not None:
            if role not in ('builder', 'finisher') or not 1 <= len(images) <= 12 or self.supports_images() is not True:
                raise ImageHandoffUnsupported('Native Codex --image handoff unsupported; no text-only invocation')
            for value in images:
                path = Path(value).absolute()
                if path.resolve() != path or not path.is_file() or not 0 < path.stat().st_size <= 8 * 1024 * 1024:
                    raise ImageHandoffUnsupported('Unsafe/missing/oversized native image attachment')
                data = path.read_bytes()
                image_inputs.append({'path': str(path), 'sha256': hashlib.sha256(data).hexdigest(),
                                     'byteLength': len(data), 'handoff': 'native --image'})
            if sum(row['byteLength'] for row in image_inputs) > 32 * 1024 * 1024:
                raise ImageHandoffUnsupported('Native image attachment set exceeds 32 MiB')
        timeout = DEFAULT_TIMEOUTS[role] if self.timeout is None else self.timeout
        workspace, evidence = Path(workspace).resolve(), Path(evidence).resolve()
        if not workspace.is_dir() or evidence == workspace or workspace in evidence.parents:
            raise ValueError('Evidence must be outside the existing agent workspace')
        evidence.mkdir(parents=True, exist_ok=True)
        attempts = 1 if role == 'finisher' else self.max_attempts
        for attempt in range(1, attempts + 1):
            folder = evidence / f'attempt-{attempt}'
            folder.mkdir(exist_ok=False)
            sandbox = 'workspace-write'
            args = [self.executable or 'codex', 'exec', '--model', self.model, '--cd', str(workspace),
                    '--sandbox', sandbox, '--ignore-user-config', '--ignore-rules',
                    '--skip-git-repo-check', '--ephemeral', '--json']
            # Built-in provider IDs are reserved; do not redefine model_providers.openai.
            # V2 bounds CLI invocation attempts, not the CLI's internal HTTP reconnects.
            config = {'approval_policy': 'never', 'project_root_markers': [], 'project_doc_max_bytes': 0,
                      f'projects.{json.dumps(str(workspace))}.trust_level': 'untrusted',
                      'sandbox_workspace_write.writable_roots': [],
                      'sandbox_workspace_write.exclude_slash_tmp': True,
                      'sandbox_workspace_write.exclude_tmpdir_env_var': True,
                      'sandbox_workspace_write.network_access': False}
            if self.transport == 'https':
                # Built-in IDs are reserved. Keep native auth/endpoint defaults,
                # selecting only the documented HTTP capability on a local alias.
                config['model_provider'] = 'factory_openai_https'
                config['model_providers.factory_openai_https.name'] = 'OpenAI'
                config['model_providers.factory_openai_https.wire_api'] = 'responses'
                config['model_providers.factory_openai_https.requires_openai_auth'] = True
                config['model_providers.factory_openai_https.supports_websockets'] = False
            for key, value in config.items():
                args.extend(['-c', key + '=' + json.dumps(value)])
            if schema is not None:
                args.extend(['--output-schema', str(Path(schema).resolve())])
            for image in image_inputs:
                args.extend(['--image', image['path']])
            args.append('-')
            env = {key: value for key, value in os.environ.items()
                   if not re.search(r'TOKEN|SECRET|PASSWORD|API_KEY', key, re.I)}
            tick = time.monotonic()
            stdout = stderr = ''
            resolved, spawn_error = None, None
            exit_code, timed_out, interrupted = None, False, False
            try:
                resolved = resolve_executable(self.executable)
                args[0] = resolved
                process = subprocess.Popen(args, cwd=workspace, env=env, stdin=subprocess.PIPE,
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                           text=True, errors='replace', start_new_session=True)
                try:
                    stdout, stderr = process.communicate(prompt, timeout=timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    stdout, stderr = stop(process)
                except KeyboardInterrupt:
                    interrupted = True
                    stdout, stderr = stop(process)
                exit_code = process.returncode
            except OSError as exc:
                stderr = str(exc)
                spawn_error = {'type': type(exc).__name__, 'message': bounded(str(exc), 2000)}
            events = events_from(stdout)
            completed = [e for e in events if e.get('type') == 'turn.completed']
            errors = [e for e in events if e.get('type') in ('turn.failed', 'error')]
            # Only provider error events/stderr count, not agent prose or tool output.
            diagnosis = (stderr + '\n' + json.dumps(errors)).lower()
            retryable = bool(re.search(r'stream disconnected|connection reset|connection refused|'
                                      r'temporarily unavailable|service unavailable|http (?:502|503|504)', diagnosis))
            permanent = bool(re.search(r'unsupported model|model.{0,50}(?:not found|not available|not supported)|'
                                      r'unauthorized|authentication|invalid api key|quota|rate limit|schema|invalid json', diagnosis))
            ok = exit_code == 0 and bool(completed) and not errors and not timed_out and not interrupted
            availability = not ok and retryable and not permanent and not timed_out and not interrupted and spawn_error is None
            usages = [e['usage'] for e in completed if isinstance(e.get('usage'), dict)]
            tokens = None
            if usages:
                keys = {k for u in usages for k, v in u.items() if type(v) is int}
                tokens = {k: sum(u.get(k, 0) for u in usages) for k in keys}
            messages = [e['item'].get('text', '') for e in events
                        if e.get('type') == 'item.completed' and isinstance(e.get('item'), dict)
                        and e['item'].get('type') == 'agent_message']
            response = messages[-1] if messages else ''
            reason = None
            if not ok:
                if spawn_error:
                    reason = spawn_error['message']
                elif timed_out:
                    reason = f'Codex {role} timed out after {timeout}s'
                elif interrupted:
                    reason = f'Codex {role} interrupted'
                else:
                    detail = json.dumps(errors, ensure_ascii=False) if errors else stderr.strip()
                    reason = f'Codex CLI exited {exit_code}: {detail or "no completed turn reported"}'
                reason = ' '.join(bounded(reason, 1000).split())
            receipt = {'role': role, 'model': self.model, 'attempt': attempt, 'transport': self.transport,
                       'durationSeconds': round(time.monotonic() - tick, 3), 'tokens': tokens,
                       'exitCode': exit_code, 'status': 'PASS' if ok else 'FAIL',
                       'availabilityFailure': availability, 'timeout': timed_out, 'interrupted': interrupted,
                       'command': args, 'workspace': str(workspace), 'sandbox': sandbox,
                       'resolvedExecutable': resolved, 'spawnException': spawn_error, 'failureReason': reason,
                       'stderr': bounded(stderr, 4000), 'stdoutExcerpt': bounded(stdout, 4000),
                       'finalResponseExcerpt': bounded(response, 4000),
                       'captureTruncated': {'stdout': False, 'stderr': False},
                       'previewTruncated': {'stdout': len(redact_capture(stdout)) > 4000,
                                            'stderr': len(redact_capture(stderr)) > 4000},
                       'stdoutFile': str(folder / 'stdout.jsonl'), 'stderrFile': str(folder / 'stderr.txt')}
            if images is not None:
                receipt['imageInputs'] = image_inputs
            (folder / 'stdout.jsonl').write_text(redact_capture(stdout))
            (folder / 'stderr.txt').write_text(redact_capture(stderr))
            write_json(folder / 'receipt.json', receipt)
            receipts.append(receipt)
            if interrupted:
                raise KeyboardInterrupt
            if ok:
                return response
            if availability and attempt < attempts:
                continue
            raise RuntimeError(f'Codex {role} failed ({self.model}, attempt {attempt}): {reason}; see {folder / "receipt.json"}')
