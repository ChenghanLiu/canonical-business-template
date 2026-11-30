"""Source-order IDs and mechanical test coverage, without semantic interpretation."""
import re

NUMBERED = re.compile(r'^ {0,3}(?P<number>[0-9]+)(?:[.)](?:[ \t]+|$)|\u3001[ \t]*)(?P<body>.*)$')
HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
MALFORMED = re.compile(r'^ {0,3}(?:[0-9]+[.)](?=[^\s0-9])|[\uff08(]\d|[\uff10-\uff19]+[.)\u3001]|\d+[\uff0e\uff09]|[\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d\u5341]+\u3001)')
# Explicit document conventions, not inferred role or business classifications.
CONTEXT_HEADINGS = {'scope', 'implementation scope', 'implementation notes', 'examples',
                    '\u8303\u56f4\u8bf4\u660e', '\u5b9e\u73b0\u8303\u56f4\u8bf4\u660e',
                    '\u7cfb\u7edf\u5b9e\u73b0\u8303\u56f4\u8bf4\u660e', '\u793a\u4f8b'}


def extract_checklist(requirements):
    items = []
    lines = requirements.splitlines()
    fence, context_level, active = None, None, None
    for index, text in enumerate(lines):
        delimiter = FENCE.match(text)
        if fence:
            if delimiter and delimiter[1][0] == fence[0] and len(delimiter[1]) >= len(fence) and not delimiter[2].strip():
                fence = None
            continue
        if delimiter:
            fence, active = delimiter[1], None
            continue
        heading = HEADING.match(text)
        if heading:
            level = len(heading[1])
            title = re.sub(r'^(?:[0-9]+[.)\u3001]|[\u4e00\u4e8c\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d\u5341]+\u3001)\s*', '', heading[2].strip('*_ '))
            if context_level is not None and level <= context_level:
                context_level = None
            if context_level is None and title.strip('*_ ').casefold() in CONTEXT_HEADINGS:
                context_level = level
            active = None
            continue
        if context_level is not None:
            continue
        match = NUMBERED.match(text)
        previous = lines[index - 1] if index else ''
        # An ordered list starts at a block boundary; only 1 can interrupt prose.
        if match and (active is not None or not previous.strip() or HEADING.match(previous)
                      or FENCE.match(previous) or match['number'] == '1'):
            active = {'id': f'REQ-{len(items) + 1:03d}', 'line': index + 1, 'text': text.strip()}
            items.append(active)
        elif active is not None and text.startswith(('  ', '\t')) and text.strip():
            active['text'] += '\n' + text.rstrip()
        elif MALFORMED.match(text):
            raise ValueError(f'Invalid numbered requirement at line {index + 1}; use "1. Nonempty requirement"')
        elif text.strip():
            active = None
    if fence:
        raise ValueError('Unclosed code fence in requirements')
    for item in items:
        body = re.sub(r'^[0-9]+[.)\u3001][ \t]*', '', item['text'], count=1)
        if not body.strip(' \t\r\n*_`~\\'):
            raise ValueError(f'Empty numbered requirement at line {item["line"]}')
    if not items:
        raise ValueError('Requirements need numbered items (e.g. "1. Sign in"); prose-only/bulleted input is unsupported')
    return items


def check_coverage(checklist, suites):
    known = {row['id'] for row in checklist}
    if not known:
        raise ValueError('Requirement checklist must not be empty')
    if not suites.get('api') or not suites.get('browser'):
        raise ValueError('Both API and browser smoke suites are required')
    covered, titles = set(), set()
    for layer, tests in suites.items():
        if layer not in ('api', 'browser'):
            raise ValueError('Unknown smoke suite')
        for test in tests:
            title = test['title']
            if title in titles:
                raise ValueError('Smoke titles must be globally unique: ' + title)
            titles.add(title)
            ids = set(re.findall(r'(?<!\S)@(REQ-[A-Z0-9-]+)(?=\s|$)', title))
            if not ids or ids - known:
                raise ValueError('Missing/unknown requirement tags: ' + title)
            covered.update(ids)
    missing = sorted(known - covered)
    if missing:
        raise ValueError(f'Missing requirement coverage: {missing}')
    return {'required': len(known), 'covered': len(known & covered)}


def check_test_integrity(checklist, before, after):
    coverage = check_coverage(checklist, after)
    for layer in ('api', 'browser'):
        missing = {t['title'] for t in before[layer]} - {t['title'] for t in after[layer]}
        if missing:
            raise ValueError(f'Previously discovered {layer} tests removed/renamed: {sorted(missing)}')
    return coverage
