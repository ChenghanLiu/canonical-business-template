"""Cheap provider-free V2 checks; never starts Docker or invokes V1 gates."""
import ast
import json
from pathlib import Path
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from factory.process import command, write_json


def main():
    started = time.monotonic()
    output = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'validation/checks'
    checks = [
        ('python-tests', [sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-v'], ROOT),
        ('maven', ['mvn', '-o', '-B', 'test', 'package'], ROOT / 'starter/backend'),
        ('frontend', ['npm', 'run', 'build'], ROOT / 'starter/frontend'),
        ('starter-ui', ['node', 'tools/check_starter_ui.mjs', output / 'starter-ui'], ROOT),
        ('compose-config', ['docker', 'compose', '-p', 'fv2_configcheck', '-f', 'starter/docker-compose.yml', 'config', '--format', 'json'], ROOT),
        ('diff-check', ['git', 'diff', '--check'], ROOT.parent),
    ]
    results = {}
    for name, args, cwd in checks:
        receipt = command(args, cwd, output / (name + '.json'), timeout=600 if name == 'python-tests' else 180)
        results[name] = {'ok': receipt['ok'], 'durationSeconds': receipt['durationSeconds']}
        print(name, json.dumps(results[name]), flush=True)
        if not receipt['ok']:
            print(receipt['stdout'][-6000:] + receipt['stderr'][-6000:], flush=True)
    terms = re.compile(r'artifact[_ ]state|artifact[_ ]readiness|producer.consumer|binding|adapter.{0,12}generat|acceptance[_ ]authority|repair[_ ]authority|ownership[_ ]class|evidence[_ ]authority|lineage|compatibility|resume[_ ]planner|state[_ ]transition|workflow[_ ]state|proof[_ ]graph|dependency.aware|historical[_ ]reuse', re.I)
    matches = []
    for path in sorted((ROOT / 'factory').glob('*.py')):
        source = path.read_text()
        ast.parse(source)
        for number, line in enumerate(source.splitlines(), 1):
            if terms.search(line):
                matches.append({'file': str(path.relative_to(ROOT)), 'line': number, 'text': line})
    write_json(output / 'architecture-search.json', {'matches': matches,
               'note': 'Review behavior, not documentation keywords; no V1 imports or workflow engines are implemented.'})
    files = []
    for path in sorted(ROOT.rglob('*')):
        rel = path.relative_to(ROOT)
        if path.is_file() and not any(p in {'node_modules', 'target', 'dist', '__pycache__', 'validation', 'runs', 'test-results'} for p in rel.parts):
            files.append(str(rel))
    write_json(output / 'source-files.json', files)
    summary = {'ok': all(row['ok'] for row in results.values()), 'checks': results,
               'durationSeconds': round(time.monotonic() - started, 3), 'realProviderCalls': 0,
               'realCustomerGenerations': 0, 'dockerRuntimeStarts': 0, 'sourceFiles': len(files)}
    write_json(output / 'summary.json', summary)
    return 0 if summary['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
