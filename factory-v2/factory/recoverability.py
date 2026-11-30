"""Evidence/safety gates, independent of customer exception types."""
import json
import os
from pathlib import Path
import re
import stat
import xml.etree.ElementTree as ET


class RecoveryStop(RuntimeError):
    def __init__(self, message, category='UNKNOWN', trust='INSUFFICIENT'):
        super().__init__(message)
        self.category, self.executionTrust = category, trust


def read_only_file(root, path):
    """Kernel-enforced read-only, no symlink traversal outside the owned evidence root."""
    root, path = Path(root).absolute(), Path(path).absolute()
    relative = path.relative_to(root)
    if not relative.parts or '..' in relative.parts:
        raise ValueError('Evidence path is outside authorized scope')
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in relative.parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        result = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        if not stat.S_ISREG(os.fstat(result).st_mode):
            os.close(result)
            raise ValueError('Evidence must be a regular file')
    finally:
        os.close(fd)
    return os.fdopen(result, 'rb')


def unsafe(text):
    return bool(re.search(
        r'\b(?:ENOSPC|EACCES|EPERM|EIO|ECONN\w*|ETIMEDOUT|ENOTFOUND|EAI_AGAIN|ENET\w*|EHOST\w*|E401|E403|E429|E5\d\d|ENOTCACHED)\b|'
        r'no space left|input/output error|filesystem corruption|EXT4-fs error|'
        r'out\s*of\s*memory|\boom\b|oom-kill|permission denied|network is unreachable|connection refused|'
        r'containerd[^\n]*(?:error|failed)|command not found|executable (?:not found|unavailable)|docker daemon unavailable|not recognized as.*command|'
        r'repository unavailable|'
        r'release version \d+ not supported|unsupportedclassversionerror|could not self-attach|'
        r'forked VM terminated|java\.net\.ConnectException', text, re.I))


def command_failure(argv, cwd, log, receipt, *, started=None):
    """A completed owned command can be repairable without proving its root cause."""
    message = f'Customer command failed; see {log}'
    text = receipt.get('stdout', '') + '\n' + receipt.get('stderr', '')
    if unsafe(text) or receipt.get('exitCode') in (126, 127):
        raise RecoveryStop(message, 'ENVIRONMENT_FAILURE', 'UNSAFE')
    if receipt.get('timeout') or (type(receipt.get('exitCode')) is int and (
            receipt['exitCode'] < 0 or receipt['exitCode'] >= 128)):
        raise RecoveryStop(message + '; incomplete command execution; root cause remains UNKNOWN')
    if (receipt.get('command') != list(argv) or receipt.get('ok') is not False or
            receipt.get('timeout') is not False or type(receipt.get('exitCode')) is not int or
            receipt['exitCode'] == 0 or not text.strip()):
        raise RecoveryStop(message + '; no trustworthy completed command evidence; read-only Provider diagnosis unavailable')
    with read_only_file(Path(log).parent, log) as handle:
        raw = handle.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            raise RecoveryStop('Evidence exceeds bounded inspection size; read-only Provider diagnosis unavailable')
        if json.loads(raw) != receipt:
            raise RecoveryStop('Command receipt conflict', 'INTEGRITY_FAILURE', 'UNSAFE')
    reports = []
    test_failure = 'maven-surefire-plugin' in text and re.search(
        r'Failed to execute goal [^\n]*maven-surefire-plugin|There are test failures|'
        r'(?:Errors|Failures):\s*[1-9]|test failed', text, re.I)
    if test_failure:
        paths = sorted((Path(cwd) / 'target/surefire-reports').glob('TEST-*.xml'))
        if not paths:
            raise RecoveryStop(message + '; missing current test reports; read-only Provider diagnosis unavailable')
        try:
            for path in paths:
                if started is None or path.stat().st_mtime_ns < started:
                    raise ValueError('stale test evidence')
                with read_only_file(cwd, path) as handle:
                    if os.fstat(handle.fileno()).st_size > 8 * 1024 * 1024:
                        raise ValueError('oversized test evidence')
                    suite = ET.parse(handle).getroot()
                if suite.tag != 'testsuite':
                    raise ValueError('invalid test report')
                fault_nodes = suite.findall('.//failure') + suite.findall('.//error')
                if unsafe('\n'.join(ET.tostring(node, encoding='unicode') for node in fault_nodes)):
                    raise RecoveryStop(message, 'ENVIRONMENT_FAILURE', 'UNSAFE')
                cases = suite.findall('testcase')
                if (int(suite.get('tests', '-1')) != len(cases) or
                        int(suite.get('failures', '0')) != sum(len(case.findall('failure')) for case in cases) or
                        int(suite.get('errors', '0')) != sum(len(case.findall('error')) for case in cases)):
                    raise ValueError('inconsistent test counters')
                for case in cases:
                    for node in list(case.findall('failure')) + list(case.findall('error')):
                        if case.find('skipped') is not None:
                            raise ValueError('unexecuted test')
                        reports.append(f'{path}: {case.get("classname")}.{case.get("name")}\n'
                                       f'{node.get("type")}: {node.get("message")}\n'
                                       + '\n'.join((node.text or '').splitlines()[:24]))
        except (OSError, ET.ParseError, ValueError) as exc:
            raise RecoveryStop(message + '; incomplete test evidence; read-only Provider diagnosis unavailable') from exc
        if not reports:
            raise RecoveryStop(message + '; no executed failing test evidence; read-only Provider diagnosis unavailable')
        if unsafe('\n'.join(reports)):
            raise RecoveryStop(message, 'ENVIRONMENT_FAILURE', 'UNSAFE')
    lines = text.splitlines()
    selected = {j for i, line in enumerate(lines) if line.startswith('[ERROR]') or 'error TS' in line
                for j in range(i, min(i + 3, len(lines)))}
    diagnostic = '\n\n'.join(reports) if reports else ('\n'.join(lines[i] for i in sorted(selected)) if selected else text)
    return {'ok': False, 'error': message, 'command': list(argv), 'cwd': str(cwd),
            'exitCode': receipt['exitCode'], 'evidence': str(log), 'compilerLog': diagnostic[:12000],
            'failureCategory': 'UNKNOWN', 'executionTrust': 'TRUSTED', 'repairMode': 'repair'}


def decision(source, output, layer, value, remaining):
    """Trust host-produced evidence, never a provider's statement that a check passed."""
    source, output = Path(source), Path(output)
    if source != output / 'source' or source.is_symlink() or not source.is_dir() or source.resolve() != source:
        raise RecoveryStop('Unsafe recovery workspace', 'INTEGRITY_FAILURE', 'UNSAFE')
    from .codex_agents import customer_workspace
    try:
        customer_workspace(source)
    except ValueError as exc:
        raise RecoveryStop(str(exc), 'INTEGRITY_FAILURE', 'UNSAFE') from exc
    for current, dirs, files in os.walk(source, followlinks=False):
        excluded = ('.git', 'node_modules', 'target', 'dist', '__pycache__', 'test-results')
        dirs[:] = [d for d in dirs if d not in excluded]
        files = [name for name in files if name not in excluded]
        if any((Path(current) / name).is_symlink() for name in dirs + files):
            raise RecoveryStop('Source symlink violates recovery scope', 'INTEGRITY_FAILURE', 'UNSAFE')
        if any(not stat.S_ISREG((Path(current) / name).stat().st_mode) for name in files):
            raise RecoveryStop('Special file violates recovery scope', 'INTEGRITY_FAILURE', 'UNSAFE')
    evidence = None
    if value.get('evidence'):
        try:
            with read_only_file(output, value['evidence']) as handle:
                raw = handle.read(8 * 1024 * 1024 + 1)
                if len(raw) > 8 * 1024 * 1024:
                    raise ValueError('oversized evidence')
                evidence = json.loads(raw)
        except (OSError, ValueError) as exc:
            raise RecoveryStop('Unusable or out-of-scope recovery evidence; read-only Provider diagnosis unavailable') from exc
    text = '\n'.join(str(value.get(k, '')) for k in ('diagnostics', 'compilerLog', 'backendLog'))
    text += '\n' + json.dumps([t.get('errors', []) for t in value.get('tests', [])])
    if isinstance(evidence, dict):
        text += '\n' + evidence.get('stdout', '') + '\n' + evidence.get('stderr', '')
    if unsafe(text):
        raise RecoveryStop('Unsafe execution evidence; customer repair refused', 'ENVIRONMENT_FAILURE', 'UNSAFE')
    tests = value.get('tests', [])
    executed = any(t.get('status') == 'FAIL' and t.get('executed') is True for t in tests)
    usable = bool(any(value.get(k) for k in ('diagnostics', 'compilerLog', 'backendLog')) or executed or value.get('missing') or
                  isinstance(evidence, dict) and (evidence.get('stdout') or evidence.get('stderr')) or
                  layer == 'architecture' and isinstance(evidence, dict) and evidence.get('status') == 'FAIL' or
                  layer == 'uiFloor' and isinstance(evidence, dict) and evidence.get('ok') is False or
                  layer == 'completeness' and value.get('safety', {}).get('status') == 'FAIL')
    if not usable:
        raise RecoveryStop('Insufficient execution evidence; read-only Provider diagnosis unavailable')
    return {'executionTrust': 'TRUSTED', 'repairMode': 'repair', 'fixerEligible': remaining > 0}
