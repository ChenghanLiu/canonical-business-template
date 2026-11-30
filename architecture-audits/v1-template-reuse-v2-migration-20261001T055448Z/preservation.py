"""Audit-local read-only identity checks. Writes only into this audit directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
GENERATED = {'.git', 'node_modules', 'target', 'dist', '__pycache__', '.venv', 'venv'}


def manifest(root):
    rows = {}
    for folder, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in GENERATED and Path(folder) / d != OUT)
        for name in dirs + sorted(files):
            path = Path(folder) / name
            info = path.lstat()
            key = path.relative_to(root).as_posix()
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
    return {
        'HEAD': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'trackedDiffSha256': hashlib.sha256(subprocess.check_output(['git', 'diff', '--binary'], cwd=ROOT)).hexdigest(),
        'stagedDiffSha256': hashlib.sha256(subprocess.check_output(['git', 'diff', '--cached', '--binary'], cwd=ROOT)).hexdigest(),
    }


parser = argparse.ArgumentParser()
parser.add_argument('phase', choices=['before', 'after'])
args = parser.parse_args()
target = OUT / ('preservation-' + args.phase + '.json')
if target.exists():
    raise SystemExit('Existing audit identity evidence will not be overwritten')
started = time.monotonic()
data = {'root': str(ROOT), 'excludedGeneratedDirectories': sorted(GENERATED),
        'auditDirectoryExcluded': str(OUT), 'git': git_identity(), 'files': manifest(ROOT)}
data['durationSeconds'] = round(time.monotonic() - started, 3)
target.write_text(json.dumps(data, sort_keys=True, indent=2) + '\n')
summary = {'phase': args.phase, 'files': len(data['files']), 'durationSeconds': data['durationSeconds'], 'git': data['git']}
if args.phase == 'after':
    before = json.loads((OUT / 'preservation-before.json').read_text())
    changes = [p for p in sorted(before['files'].keys() | data['files'].keys())
               if before['files'].get(p) != data['files'].get(p)]
    summary.update({'protectedChanges': changes, 'gitUnchanged': before['git'] == data['git'],
                    'repositoryUnchangedOutsideAudit': not changes and before['git'] == data['git']})
    (OUT / 'preservation-result.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
