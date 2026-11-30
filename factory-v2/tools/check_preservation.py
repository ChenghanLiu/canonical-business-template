"""Task-local V1 source guard, not a pipeline identity/resume mechanism."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

V2 = Path(__file__).resolve().parents[1]
ROOT = V2.parent
SKIP = {'.git', 'node_modules', 'target', 'dist', '__pycache__', 'runs', 'baselines', 'factory-v2', '.venv', '.m2'}


def snapshot():
    result = {}
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP and not Path(folder, d).is_symlink()]
        for name in files:
            p = Path(folder, name)
            if p.is_file() and not p.is_symlink() and name != '.DS_Store':
                result[str(p.relative_to(ROOT))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


out = V2 / 'validation'
out.mkdir(exist_ok=True)
if sys.argv[1] == 'before':
    with (out / 'v1-before.json').open('x') as f:
        json.dump({'head': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                   'files': snapshot()}, f, indent=2)
else:
    before = json.loads((out / 'v1-before.json').read_text())
    now = snapshot()
    changes = sorted(p for p in set(now) | set(before['files']) if now.get(p) != before['files'].get(p))
    result = {'unchanged': not changes, 'files': len(now), 'changes': changes,
              'scope': 'V1 source/config/docs, excluding dependency/build/run/baseline directories'}
    (out / 'v1-preservation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))
    raise SystemExit(bool(changes))
