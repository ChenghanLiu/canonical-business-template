"""Frontend engineering/control floor; no product layout or palette requirements."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re


class TemplateTags(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs), self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def check_ui_floor(source):
    frontend = Path(source) / 'frontend'
    problems = []
    for name in ('src/main.ts', 'src/App.vue', 'src/router/index.ts', 'src/api/http.ts',
                 'src/stores/auth.ts', 'src/styles.css', 'vite.config.ts', 'tsconfig.json'):
        path = frontend / name
        if not path.is_file() or not path.read_text().strip():
            problems.append(f'{name}: missing/empty engineering foundation')
    package = json.loads((frontend / 'package.json').read_text())
    dependencies = package.get('dependencies', {}) | package.get('devDependencies', {})
    for name in ('vue', 'vue-router', 'pinia', 'element-plus', 'axios', 'vite', 'typescript'):
        if not dependencies.get(name):
            problems.append(f'package.json: missing established UI dependency {name}')
    main = (frontend / 'src/main.ts').read_text() if (frontend / 'src/main.ts').is_file() else ''
    main = re.sub(r'/\*.*?\*/|^[ \t]*//[^\n]*', '', main, flags=re.S | re.M)
    for imported in ('./styles.css', 'element-plus/dist/index.css'):
        if not re.search(r'''\bimport\s+(?:[^;\n]+?\s+from\s+)?['"]''' + re.escape(imported) + r'''['"]''', main):
            problems.append(f'src/main.ts: missing engineering import {imported}')
    if not re.search(r'\.use\(\s*ElementPlus\b', main):
        problems.append('src/main.ts: Element Plus must remain initialized')
    css = frontend / 'src/styles.css'
    if css.is_file() and not re.sub(r'/\*.*?\*/', '', css.read_text(), flags=re.S).strip():
        problems.append('styles.css: missing usable stylesheet')
    for path in sorted((frontend / 'src').rglob('*.vue')):
        if path.is_relative_to(frontend / 'src/components/ui'):
            continue
        for tag, attrs, line in TemplateTags(path.read_text()).tags:
            if tag not in ('input', 'textarea', 'select', 'button', 'table'):
                continue
            if tag == 'input' and attrs.get('type') in ('hidden', 'file'):
                continue
            if not any((attrs.get(k) or '').strip() for k in ('class', ':class', 'v-bind:class', 'style', ':style', 'v-bind:style')):
                problems.append(f'{path.relative_to(frontend)}:{line}: unstyled native <{tag}>; use a styled control')
    if problems:
        raise ValueError('UI floor regression:\n' + '\n'.join(problems))
