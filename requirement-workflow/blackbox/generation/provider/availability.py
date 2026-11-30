"""One bounded transport retry, with unchanged inputs and separate attempt evidence."""
import errno
import json
from pathlib import Path
import re
import shutil
import subprocess
import time
import uuid

MAX_ATTEMPTS = 2
TRANSPORT_ERROR = re.compile(
    r'stream disconnect(?:ed|ion)|stream (?:ended|closed) before|connection (?:reset|aborted|refused)|'
    r'failed to (?:connect|establish.*connection)|temporary failure in name resolution|'
    r'(?:transport|request|connection) timed out|error sending request|'
    r'(?:http|status(?: code)?)[ :]+(?:429|502|503|504)\b', re.I)


def text(value):
    return value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value or ''


def write(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def restore_source(workspace, baseline):
    from generation.provider.boundary import SOURCE_EXCLUDED_PARTS, tree_hash
    # This root is exclusively provider-writable. Failed output is preserved before
    # restoring its entry snapshot; no historical/customer sibling is touched.
    for path in workspace.iterdir():
        if path.name in SOURCE_EXCLUDED_PARTS:
            continue
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        else:
            path.unlink()
    shutil.copytree(baseline, workspace, dirs_exist_ok=True, symlinks=True)
    if tree_hash(workspace) != tree_hash(baseline):
        raise RuntimeError('Provider input snapshot restoration failed.')


def run(command, prompt_path, workspace, timeout_seconds, framework_root=None):
    from generation.provider.boundary import BoundaryError, SOURCE_EXCLUDED_PARTS, tree_hash, file_hash, assert_no_workspace_symlink_escape
    # Record the invocation's selection, not a later environment/configuration read.
    model = command[command.index('--model') + 1] if '--model' in command else None
    workspace, prompt_path = Path(workspace).resolve(), Path(prompt_path).resolve()
    prompt = prompt_path.read_text(encoding='utf-8')
    prompt_hash = file_hash(prompt_path)
    schema_path = Path(command[command.index('--output-schema') + 1]) if '--output-schema' in command else None
    schema_hash = file_hash(schema_path) if schema_path else None
    framework_hash = tree_hash(framework_root) if framework_root else None
    output = workspace.parent / ('provider-attempts-' + uuid.uuid4().hex)
    output.mkdir(exist_ok=False)
    baseline = output / 'input-source'
    shutil.copytree(workspace, baseline, symlinks=True, ignore=shutil.ignore_patterns(*SOURCE_EXCLUDED_PARTS))
    source_hash = tree_hash(workspace)
    attempts = []
    started = time.monotonic()
    for number in range(1, MAX_ATTEMPTS + 1):
        tick = time.monotonic()
        retryable, owner = False, 'PROVIDER'
        try:
            completed = subprocess.run(command, input=prompt, cwd=str(workspace),
                universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout_seconds)
            row = dict(status='PASS' if completed.returncode == 0 else 'FAIL', exitCode=completed.returncode,
                stdout=text(completed.stdout), stderr=text(completed.stderr))
            # Never infer availability from model-produced stdout or retry a valid
            # process response rejected later by the deterministic semantic judge.
            retryable = completed.returncode != 0 and bool(TRANSPORT_ERROR.search(row['stderr']))
        except subprocess.TimeoutExpired as exc:
            row = dict(status='TIMEOUT', exitCode=None, stdout=text(exc.stdout), stderr=text(exc.stderr))
            retryable = True
        except OSError as exc:
            row = dict(status='FAIL', exitCode=None, stdout='', stderr=str(exc))
            owner = 'ENVIRONMENT'
            retryable = exc.errno in {errno.ECONNRESET, errno.ECONNREFUSED, errno.ETIMEDOUT,
                                     errno.ECONNABORTED, errno.ENETUNREACH, errno.EHOSTUNREACH}
        except KeyboardInterrupt:
            row = dict(status='INTERRUPTED', exitCode=None, stdout='', stderr='interrupted')
        row.update(attempt=number, durationSeconds=round(time.monotonic()-tick, 3),
            promptHash=prompt_hash, command=command, model=model, inputSourceHash=source_hash,
            availabilityFailure=retryable, failureOwner='' if row['status'] == 'PASS' else owner)
        if schema_path:
            row['structuredOutput'] = dict(mode='JSON_SCHEMA', scope='FINAL_RESPONSE',
                schemaPath=str(schema_path), schemaSha256=schema_hash,
                finalResponsePath=command[command.index('--output-last-message') + 1])
        unchanged = file_hash(prompt_path) == prompt_hash and (
            not framework_root or tree_hash(framework_root) == framework_hash)
        unchanged = unchanged and (not schema_path or (schema_path.is_file() and not schema_path.is_symlink()
                                                      and file_hash(schema_path) == schema_hash))
        row['protectedInputsUnchanged'] = unchanged
        receipt = output / ('attempt-%s.json' % number)
        row['evidenceRef'] = str(receipt)
        if workspace.is_symlink() or not workspace.is_dir():
            row.update(status='BLOCKED', failureOwner='FRAMEWORK', availabilityFailure=False)
            write(receipt, row)
            raise BoundaryError('Provider changed its writable root; retry is forbidden: ' + str(receipt))
        try:
            assert_no_workspace_symlink_escape(workspace, workspace.parent)
        except BoundaryError:
            row.update(status='BLOCKED', failureOwner='FRAMEWORK', availabilityFailure=False)
            write(receipt, row)
            raise
        if not unchanged:
            row.update(status='BLOCKED', failureOwner='FRAMEWORK', availabilityFailure=False)
            write(receipt, row)
            raise BoundaryError('Provider changed protected inputs; retry is forbidden: ' + str(receipt))
        if row['status'] != 'PASS':
            failed_source = output / ('attempt-%s-source' % number)
            shutil.copytree(workspace, failed_source, symlinks=True, ignore=shutil.ignore_patterns(*SOURCE_EXCLUDED_PARTS))
            row.update(failedSourceRef=str(failed_source), failedSourceHash=tree_hash(workspace))
            restore_source(workspace, baseline)
            row['workspaceRestored'] = True
        assert_no_workspace_symlink_escape(workspace, workspace.parent)
        write(receipt, row)
        attempts.append(row)
        if not retryable or number == MAX_ATTEMPTS:
            break
    result = dict(attempts[-1], attempts=attempts, attemptsExecuted=len(attempts), maxAttempts=MAX_ATTEMPTS,
        durationSeconds=round(time.monotonic()-started, 3), availabilityEvidence=str(output),
        humanInterventionRequired=attempts[-1]['status'] != 'PASS',
        retryExhausted=attempts[-1]['availabilityFailure'] and len(attempts) == MAX_ATTEMPTS)
    write(output / 'provider-availability-result.json', result)
    return result
