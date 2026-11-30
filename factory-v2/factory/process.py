"""Small command receipts. This module does not know pipeline concepts."""
import json
import os
from pathlib import Path
import signal
import subprocess
import time


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def command(argv, cwd, log, timeout=300, env=None, stdin=None):
    started = time.monotonic()
    process = subprocess.Popen([str(a) for a in argv], cwd=cwd, env=dict(os.environ, **(env or {})),
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(stdin, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGTERM)
        try:
            stdout, stderr = process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
    except BaseException:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        raise
    result = {'command': [str(a) for a in argv], 'exitCode': process.returncode, 'timeout': timed_out,
              'durationSeconds': round(time.monotonic() - started, 3), 'stdout': stdout, 'stderr': stderr,
              'ok': process.returncode == 0 and not timed_out}
    write_json(log, result)
    return result


def checked(argv, cwd, log, **kwargs):
    result = command(argv, cwd, log, **kwargs)
    if not result['ok']:
        raise RuntimeError(f'Command failed; see {log}: {result["stderr"][-1200:]}')
    return result
