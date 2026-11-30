"""Read-only audit identity guard; writes exclusively beside this script."""
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GENERATED = {'.git', 'node_modules', 'target', 'dist', '__pycache__', '.venv', 'venv', '.vite'}


def manifest():
    rows = {}
    for folder, dirs, files in os.walk(ROOT, followlinks=False):
        dirs[:] = sorted(name for name in dirs if name not in GENERATED and Path(folder) / name != OUT)
        for name in dirs + sorted(files):
            path = Path(folder) / name
            key = path.relative_to(ROOT).as_posix()
            info = path.lstat()
            if path.is_symlink():
                rows[key] = {'symlink': os.readlink(path), 'mode': stat.S_IMODE(info.st_mode)}
            elif path.is_file():
                digest = hashlib.sha256()
                with path.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(chunk)
                rows[key] = {'sha256': digest.hexdigest(), 'mode': stat.S_IMODE(info.st_mode), 'bytes': info.st_size}
    return rows


def git_identity():
    return {'HEAD': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            'trackedDiffSha256': hashlib.sha256(subprocess.check_output(['git', 'diff', '--binary'], cwd=ROOT)).hexdigest(),
            'stagedDiffSha256': hashlib.sha256(subprocess.check_output(['git', 'diff', '--cached', '--binary'], cwd=ROOT)).hexdigest()}


if __name__ == '__main__':
    phase = sys.argv[1]
    if phase not in {'before', 'after'}:
        raise SystemExit('Use before or after')
    target = OUT / f'preservation-{phase}.json'
    if target.exists():
        raise SystemExit('Refusing to overwrite audit evidence')
    started = time.monotonic()
    data = {'root': str(ROOT), 'excludedGeneratedDirectories': sorted(GENERATED),
            'git': git_identity(), 'files': manifest()}
    target.write_text(json.dumps(data, sort_keys=True, indent=2) + '\n')
    summary = {'phase': phase, 'files': len(data['files']), 'seconds': round(time.monotonic() - started, 3)}
    if phase == 'after':
        before = json.loads((OUT / 'preservation-before.json').read_text())
        changes = [key for key in sorted(before['files'].keys() | data['files'].keys())
                   if before['files'].get(key) != data['files'].get(key)]
        summary.update(protectedChanges=changes, gitUnchanged=before['git'] == data['git'])
        (OUT / 'preservation-result.json').write_text(json.dumps(summary, indent=2) + '\n')
        if changes or not summary['gitUnchanged']:
            raise SystemExit(json.dumps(summary))
    print(json.dumps(summary))
