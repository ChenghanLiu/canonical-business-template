"""Read-only source comparisons; all output stays beside this audit script."""
import difflib
import hashlib
import json
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CUSTOMERS = ROOT.parent / 'canonical-workflow-blackbox-customers'
SOURCES = {
    'canonical': ROOT / 'frontend/src',
    'pet-clinic-copy-conversion': ROOT / 'requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-clean-benchmark-acceptance/archived-target-before-clean-restore-20260826T222353Z/frontend/src',
    'a8-blackbox-accepted': CUSTOMERS / 'java-spring-boot-stable-track-benchmark-a8-20260905T072800Z/customer/frontend/src',
    'b14-blackbox-not-accepted': CUSTOMERS / 'java-spring-boot-stable-track-benchmark-b14-rich-demo-chinese-20260906T083258Z/customer/frontend/src',
    'factory-v2-starter': ROOT / 'factory-v2/starter/frontend/src',
    'factory-v2-canonical-reference': ROOT / 'factory-v2/starter/docs/ui-reference/frontend/src',
    'factory-v2-before-finisher': ROOT / 'factory-v2/runs/charging-gpt-61-sol-20260930T225754Z-CFE4F2BC-4DD1-4766-8AA1-63C1A72CC590/source/frontend/src',
    'factory-v2-finisher-v3-source-not-render-validated': ROOT / 'factory-v2/runs/product-finisher-charging-v3-20261001T045233Z/source/frontend/src',
}
FOCUS = ('styles.css', 'config/uiDna.ts', 'layouts/PublicLayout.vue', 'layouts/AdminLayout.vue',
         'components/ui/AppHeader.vue', 'components/ui/HeroSection.vue', 'components/ui/MegaMenu.vue',
         'views/HomeView.vue', 'views/user/ResourcesView.vue', 'views/user/ResourceDetailView.vue',
         'views/user/FeedbackView.vue', 'views/user/TaskWorkspaceView.vue',
         'views/admin/DashboardView.vue', 'views/admin/AdminTableView.vue', 'views/LoginView.vue')


def manifest(folder):
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): {'sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                                            'bytes': p.stat().st_size}
            for p in sorted(folder.rglob('*')) if p.is_file() and not p.is_symlink()}


def tree_digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def ratio(a, b):
    return round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 4)


before = {label: manifest(path) for label, path in SOURCES.items()}
canonical = before['canonical']
comparisons = {}
for label, rows in before.items():
    if label == 'canonical':
        continue
    shared = sorted(canonical.keys() & rows.keys())
    identical = [name for name in shared if canonical[name]['sha256'] == rows[name]['sha256']]
    focus = {}
    for name in FOCUS:
        if name not in rows or name not in canonical:
            focus[name] = {'present': name in rows}
            continue
        a, b = (SOURCES['canonical'] / name).read_text(), (SOURCES[label] / name).read_text()
        focus[name] = {
            'present': True, 'byteIdentical': name in identical,
            'lineSequenceRatio': ratio(a.splitlines(), b.splitlines()),
            'whitespaceTokenSequenceRatio': ratio(re.findall(r'\S+', a), re.findall(r'\S+', b)),
            'canonicalSha256': canonical[name]['sha256'], 'sampleSha256': rows[name]['sha256'],
        }
    comparisons[label] = {'sourceFiles': len(rows), 'sharedPaths': len(shared),
                          'identicalPaths': len(identical), 'identicalPathNames': identical,
                          'sampleOnlyPaths': sorted(rows.keys() - canonical.keys()),
                          'canonicalOnlyPaths': sorted(canonical.keys() - rows.keys()), 'focus': focus}

after = {label: manifest(path) for label, path in SOURCES.items()}
result = {
    'method': 'Same relative paths + SHA256 exact bytes; difflib line/token sequence ratios for changed focus files. Ratios are not visual quality scores.',
    'comparisonBaseline': 'CURRENT canonical source, not reconstructed historical version; subsequent canonical changes can reduce matches.',
    'sampleLimitations': 'Pet clinic snapshot predates final repairs; A8 accepted functionality is not proof of aesthetic quality; B14 is explicitly not accepted. No customer runtime executed.',
    'sources': {label: {'path': str(path), 'exists': path.is_dir(), 'fileCount': len(before[label]),
                         'manifestSha256': tree_digest(before[label]), 'unchangedDuringComparison': before[label] == after[label]}
                for label, path in SOURCES.items()},
    'manifests': before, 'comparisons': comparisons,
}
(OUT / 'source-comparison.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
lines = ['# Static Source Comparison', '', result['method'], '', result['comparisonBaseline'], '',
         result['sampleLimitations'], '', '| Sample | Source files | Shared canonical paths | Exact byte matches |',
         '| --- | ---: | ---: | ---: |']
for label, row in comparisons.items():
    lines.append(f"| {label} | {row['sourceFiles']} | {row['sharedPaths']} | {row['identicalPaths']} |")
for label, row in comparisons.items():
    lines += ['', '## ' + label, '', f"Source: `{SOURCES[label]}`", '',
              '| Focus file | Present | Exact bytes | Line sequence ratio |', '| --- | --- | --- | --- |']
    for name, detail in row['focus'].items():
        lines.append(f"| {name} | {detail['present']} | {detail.get('byteIdentical', '-')} | {detail.get('lineSequenceRatio', '-')} |")
(OUT / 'SOURCE_COMPARISON.md').write_text('\n'.join(lines) + '\n')
print(json.dumps({'sources': result['sources'], 'counts': {k: {f: v[f] for f in ('sourceFiles', 'sharedPaths', 'identicalPaths')} for k, v in comparisons.items()}}, indent=2))
