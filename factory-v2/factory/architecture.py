"""Bounded source evidence for explicit technologies; not semantic/runtime proof."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from .ui_floor import TemplateTags

# Recognize explicit selections, not arbitrary mentions in business prose/examples.
TECHNOLOGIES = {'mybatis-plus': r'mybatis[\s-]*plus', 'mysql': r'(?<![A-Za-z0-9_])mysql(?![A-Za-z0-9_])',
                'spring-boot': r'spring[\s-]*boot', 'vue': r'(?<![A-Za-z0-9_])vue(?:\s*[23])?(?![A-Za-z0-9_])',
                'element-ui': r'element[\s-]*(?:ui|plus)'}
SELECTION = re.compile(r'采用|使用|选用|依托|基于|必须|要求|\b(?:use|using|require[ds]?|must|implement|built with)\b', re.I)


def constraints(requirements):
    required, unverified = set(), []
    for clause in re.split(r'[。；;\n]', requirements.replace('**', '')):
        mentioned = {key for key, pattern in TECHNOLOGIES.items() if re.search(pattern, clause, re.I)}
        if not mentioned and SELECTION.search(clause) and re.search(
                r'框架|数据库|架构|\b(?:framework|database|architecture|persistence|orm|backend|frontend)\b|后端|前端', clause, re.I):
            unverified.append(clause.strip())
        if not mentioned or not SELECTION.search(clause):
            continue
        for key in mentioned:
            segment = next(p for p in re.split(r'[,，]', clause) if re.search(TECHNOLOGIES[key], p, re.I))
            uncertain = re.search(r'不使用|不得|禁止|不要|\b(?:not|without|optional|may|recommend)\b|可选|建议', segment, re.I)
            alternative = re.search(r'\b(?:either|or)\b|或者', clause, re.I)
            if uncertain or alternative:
                unverified.append(segment.strip())
            else:
                required.add(key)
    relational = any(re.search(r'关系型|关系模型|关系数据库|外键|对应关系|\brelational\b|foreign key', clause, re.I)
                     and not re.search(r'不需要|不要|无需|\b(?:not|optional)\b', clause, re.I)
                     for clause in re.split(r'[。；;\n]', requirements))
    if relational:
        required.add('relational')
    for clause in requirements.splitlines():
        if re.search(r'\b(?:kubernetes|microservices?|hibernate|mongodb|postgresql|3nf)\b|微服务|第三范式|高可用', clause, re.I):
            unverified.append(clause.strip())
    return {'required': sorted(required), 'notVerified': sorted(set(unverified))}


def tokens(text, sql=False):
    """Lex comments/strings before inspecting bounded declaration shapes."""
    pattern = (r'/\*.*?\*/|--[^\n]*|#[^\n]*' if sql else r'/\*.*?\*/|//[^\n]*')
    pattern += r'|""".*?"""|"(?:\\.|[^"\\])*"|\x27(?:\x27\x27|\\.|[^\x27\\])*\x27|`[^`]*`|[A-Za-z_$][\w$]*|\d+|[^\s]'
    return [m.group() for m in re.finditer(pattern, text, re.S)
            if not m.group().startswith(('/*', '//', '--', '#'))]


def enclosed(items, start, opening='(', closing=')'):
    depth = 0
    for end in range(start, len(items)):
        depth += items[end] == opening
        depth -= items[end] == closing
        if depth == 0:
            return items[start + 1:end], end
    raise ValueError('Unclosed source declaration')


def schema(source):
    tables, unsupported = {}, []
    paths = sorted((source / 'backend/src/main/resources/db/migration').glob('*.sql'),
                   key=lambda p: [int(n) for n in re.findall(r'\d+', p.name.split('__')[0])])
    for path in paths:
        items = tokens(path.read_text(), sql=True)
        i = 0
        while i < len(items):
            if [v.lower() for v in items[i:i + 2]] == ['create', 'table']:
                at = i + 2
                if [v.lower() for v in items[at:at + 3]] == ['if', 'not', 'exists']:
                    at += 3
                name = items[at].strip('`').lower()
                if items[at + 1] != '(':
                    unsupported.append({'table': name, 'path': str(path.relative_to(source))})
                    i = at + 1
                    continue
                body, end = enclosed(items, at + 1)
                columns, relations, part, depth = {}, [], [], 0
                for word in body + [',']:
                    depth += word == '('
                    depth -= word == ')'
                    if word != ',' or depth:
                        part.append(word)
                        continue
                    lower = [v.strip('`').lower() for v in part]
                    if len(lower) > 1 and lower[0] not in ('primary', 'foreign', 'unique', 'index', 'key', 'constraint', 'check'):
                        columns[lower[0]] = lower[1]
                    if 'references' in lower:
                        relations.append(lower[lower.index('references') + 1])
                    part = []
                tables[name] = {'columns': columns, 'references': relations, 'path': str(path.relative_to(source))}
                i = end
            elif [v.lower() for v in items[i:i + 2]] == ['drop', 'table']:
                at = i + 2
                if [v.lower() for v in items[at:at + 2]] == ['if', 'exists']:
                    at += 2
                tables.pop(items[at].strip('`').lower(), None)
            elif [v.lower() for v in items[i:i + 2]] == ['alter', 'table']:
                # ALTER can change persistence shape; do not guess its final columns.
                end = items.index(';', i) if ';' in items[i:] else len(items)
                if any(v.lower() in ('add', 'drop', 'rename', 'modify', 'change') for v in items[i:end]):
                    unsupported.append({'table': items[i + 2].strip('`').lower(), 'path': str(path.relative_to(source))})
            i += 1
    return tables, unsupported


def java_facts(source):
    entities, mappers, calls, substitutions, mp_paths = {}, {}, [], [], []
    for path in sorted((source / 'backend/src/main/java').rglob('*.java')):
        items = tokens(path.read_text())
        # Literal contents are data, never imports/declarations/CRUD evidence.
        code = ' '.join('__literal__' if v.startswith(('"', "'")) else v for v in items)
        rel = str(path.relative_to(source))
        imported = re.findall(r'\bimport\s+([\w\s.*]+?)\s*;', code)
        imports = {v.replace(' ', '') for v in imported}
        if any(v.startswith('com.baomidou.mybatisplus.') for v in imports):
            mp_paths.append(rel)
        elif re.search(r'\bcom\s*\.\s*baomidou\s*\.\s*mybatisplus\s*\.', code):
            mp_paths.append(rel)  # Valid qualified/custom forms are unverified, not absent.
        mp = 'com.baomidou.mybatisplus.core.mapper.BaseMapper' in imports
        annotation = bool(imports & {'com.baomidou.mybatisplus.annotation.*', 'com.baomidou.mybatisplus.annotation.TableName'})
        for i, value in enumerate(items):
            if not annotation or value != '@' or items[i + 1:i + 3] != ['TableName', '(']:
                continue
            args, end = enclosed(items, i + 2)
            literal = args[0] if args and args[0].startswith('"') else (
                args[2] if args[:2] == ['value', '='] and len(args) > 2 else '')
            declaration = re.match(r'(?:public\s+)?class\s+(\w+)\b', ' '.join(items[end + 1:end + 5]))
            if literal.startswith('"') and declaration:
                entities[declaration[1]] = {'table': json.loads(literal).lower(), 'path': rel}
        if mp:
            for match in re.finditer(r'interface\s+(\w+)\s+extends\s+BaseMapper\s*<\s*(\w+)\s*>', code):
                mappers[match[1]] = {'entity': match[2], 'path': rel}
        if any(v.startswith(('jakarta.persistence', 'javax.persistence', 'org.springframework.data.jpa')) for v in imports):
            if re.search(r'@\s*Entity\b|extends\s+JpaRepository\b', code):
                substitutions.append(rel)
        calls.append((rel, code, mp))
    used = set()
    evidence = []
    for rel, code, mp in calls:
        for mapper in mappers:
            variables = re.findall(r'\b' + re.escape(mapper) + r'\s+(\w+)\b', code)
            if any(re.search(r'\b' + re.escape(v) + r'\s*\.\s*(?:insert|updateById|deleteById|selectById|selectList)\s*\(', code) for v in variables):
                used.add(mapper)
                evidence.append(rel)
        if mp and re.search(r'\bBaseMapper(?:\s*<[^;{}()]+>)?\s+\w+\b', code) and re.search(
                r'\.\s*(?:insert|updateById|deleteById|selectById|selectList)\s*\(', code):
            # Supported registry form binds a typed mapper and its exact entity class.
            for mapper, data in mappers.items():
                variables = re.findall(r'\b' + re.escape(mapper) + r'\s+(\w+)\b', code)
                if any(re.search(r'\b' + re.escape(v) + r'\s*,\s*' + re.escape(data['entity']) + r'\s*\.\s*class\b', code) for v in variables):
                    used.add(mapper)
                    evidence.append(rel)
    documents = {}
    for rel, code, _ in calls:
        map_values = re.findall(r'\bMap\s*<\s*String\s*,\s*Object\s*>\s+(\w+)\b', code)
        for entity in entities:
            variables = re.findall(r'\b' + re.escape(entity) + r'\s+(\w+)\b', code)
            for variable in variables:
                assignments = re.findall(r'\b' + re.escape(variable) + r'\s*\.\s*(\w+)\s*=\s*(\w+)\s*;', code)
                selectors = [field for field, value in assignments if re.search(r'\bString\s+' + re.escape(value) + r'\b', code)]
                payloads = re.findall(r'\b' + re.escape(variable) + r'\s*\.\s*(\w+)\s*=\s*\w+\s*\.\s*writeValueAsString\s*\(\s*(\w+)\s*\)', code)
                if selectors and any(value in map_values for _, value in payloads):
                    documents[entity] = {'path': rel, 'selectors': selectors,
                                         'payloads': [field for field, value in payloads if value in map_values]}
    return entities, mappers, used, sorted(set(evidence)), substitutions, mp_paths, documents


def inspect_architecture(source, requirements, runtime_config=None):
    source = Path(source)
    expected = constraints(requirements)
    checks = []

    def add(name, status, evidence):
        checks.append({'check': name, 'status': status, 'evidence': evidence})

    required = set(expected['required'])
    if required:
        pom = ET.parse(source / 'backend/pom.xml').getroot()
        ns = {'p': pom.tag.split('}')[0][1:] if pom.tag.startswith('{') else ''}
        dependencies = {(d.findtext('p:groupId', '', ns), d.findtext('p:artifactId', '', ns))
                        for d in pom.findall('p:dependencies/p:dependency', ns)
                        if d.findtext('p:scope', '', ns) != 'test'}
        uncertain_dependencies = bool(pom.findall('p:profiles/p:profile/p:dependencies', ns)) or any(
            '${' in value for dependency in dependencies for value in dependency)
        for key, predicate in (
            ('mybatis-plus', lambda g, a: g == 'com.baomidou' and a.startswith('mybatis-plus')),
            ('mysql', lambda g, a: (g, a) in {('com.mysql', 'mysql-connector-j'), ('mysql', 'mysql-connector-java')}),
            ('spring-boot', lambda g, a: g == 'org.springframework.boot' and a.startswith('spring-boot-starter'))):
            if key in required:
                add(key + '.dependency', 'PASS' if any(predicate(*d) for d in dependencies) else (
                    'NOT VERIFIED' if uncertain_dependencies else 'FAIL'),
                    {'path': 'backend/pom.xml', 'productionDependencies': sorted(dependencies)})
    if 'spring-boot' in required:
        bootstraps = []
        for path in sorted((source / 'backend/src/main/java').rglob('*.java')):
            code = ' '.join('__literal__' if v.startswith(('"', "'")) else v for v in tokens(path.read_text()))
            imports = {v.replace(' ', '') for v in re.findall(r'\bimport\s+([\w\s.*]+?)\s*;', code)}
            if not ({'org.springframework.boot.autoconfigure.SpringBootApplication',
                     'org.springframework.boot.autoconfigure.*'} & imports and
                    {'org.springframework.boot.SpringApplication', 'org.springframework.boot.*'} & imports):
                continue
            application = re.search(r'@\s*SpringBootApplication\s+(?:public\s+)?class\s+(\w+)\b', code)
            if application and re.search(
                    r'public\s+static\s+void\s+main\s*\(\s*String\s*\[\s*\]\s+(\w+)\s*\)\s*\{\s*'
                    r'SpringApplication\s*\.\s*run\s*\(\s*' + re.escape(application[1]) +
                    r'\s*\.\s*class\s*,\s*\1\s*\)', code):
                bootstraps.append(str(path.relative_to(source)))
        add('spring-boot.bootstrap', 'PASS' if bootstraps else 'NOT VERIFIED',
            {'paths': bootstraps, 'scope': 'bounded imported annotation and matching main/run source shape; not startup proof'})
    if required & {'mybatis-plus', 'relational'}:
        tables, unsupported = schema(source)
        entities, mappers, used, call_paths, substitutions, mp_paths, documents = java_facts(source)
        mapped = {data['entity']: entities[data['entity']] for name, data in mappers.items()
                  if name in used and data['entity'] in entities and entities[data['entity']]['table'] in tables}
        if 'mybatis-plus' in required:
            add('mybatis-plus.usage', 'PASS' if mapped else ('NOT VERIFIED' if mp_paths else 'FAIL'),
                {'mappedEntities': mapped, 'crudPaths': call_paths, 'scope': 'production source integration, not runtime execution'})
            if substitutions:
                add('mybatis-plus.no-jpa-substitution', 'FAIL', substitutions)
        if 'relational' in required:
            baseline, _ = schema(Path(__file__).resolve().parents[1] / 'starter')
            domain = {k: v for k, v in mapped.items() if v['table'] not in baseline}
            generic, proven = [], []
            for name, table in tables.items():
                columns = table['columns']
                selector = set(columns) & {'kind', 'type', 'entity_type', 'resource_type'}
                payload = {k for k, v in columns.items() if v in ('json', 'longtext', 'text')}
                overhead = {'id', 'created_at', 'updated_at', 'business_key'} | selector | payload
                attributes = set(columns) & {'attribute', 'attribute_name', 'attribute_key'}
                eav = attributes and 'entity_id' in columns and 'value' in columns and not (
                    set(columns) - overhead - attributes - {'entity_id', 'value'})
                if (selector and payload and not set(columns) - overhead) or eav:
                    if any(v['table'] == name for v in domain.values()):
                        generic.append(name)
                        if eav or any(v['table'] == name and entity in documents
                                     and selector & set(documents[entity]['selectors'])
                                     and payload & set(documents[entity]['payloads'])
                                     for entity, v in domain.items()):
                            proven.append(name)
            structured = {k: v for k, v in domain.items() if v['table'] not in generic}
            uncertain = any(row['table'] not in baseline for row in unsupported)
            evidence = {'entities': structured, 'genericMappedTables': generic,
                        'provenGenericTables': proven, 'documentWritePaths': documents, 'schema': tables,
                        'limitations': unsupported}
            # Fail only the proven all-domain shortcut, not legitimate metadata or
            # inactive legacy DDL. Hybrid/custom models remain honestly unverified.
            status = 'NOT VERIFIED' if uncertain else ('FAIL' if generic and set(generic) == set(proven) and not structured else (
                'PASS' if structured and not generic else 'NOT VERIFIED'))
            add('relational.domain-storage', status, evidence)
            relations = [name for name, table in tables.items() if name not in baseline and table['references']]
            add('relational.relationships', 'PASS' if structured and relations else 'NOT VERIFIED', relations)
    if required & {'vue', 'element-ui'}:
        package = json.loads((source / 'frontend/package.json').read_text())
        deps = package.get('dependencies', {})
        files = list((source / 'frontend/src').rglob('*.vue'))
        if 'vue' in required:
            add('vue.production', 'PASS' if deps.get('vue') and files else 'FAIL',
                {'package': 'frontend/package.json', 'vueComponents': len(files)})
        if 'element-ui' in required:
            installed = any(deps.get(k) for k in ('element-ui', 'element-plus'))
            usage = [str(p.relative_to(source)) for p in files if any(
                tag.startswith('el-') for tag, _, _ in TemplateTags(p.read_text()).tags)]
            add('element-ui.compatible-components', 'PASS' if installed and usage else 'FAIL', usage)
    if 'mysql' in required and runtime_config is not None:
        services = runtime_config.get('services', {})
        image = services.get('mysql', {}).get('image', '')
        env = services.get('backend', {}).get('environment', {})
        url = env.get('SPRING_DATASOURCE_URL') or ''
        mysql_image = bool(re.fullmatch(r'(?:docker\.io/library/)?mysql(?::[^\s]+|@sha256:[\da-f]+)', image))
        known_other = bool(re.match(r'(?:docker\.io/library/)?(?:postgres|mariadb)(?::|@)', image))
        status = 'FAIL' if known_other or url and not url.startswith('jdbc:mysql:') else (
            'PASS' if mysql_image and url.startswith('jdbc:mysql:') else 'NOT VERIFIED')
        add('mysql.runtime-configuration', status,
            {'mysqlImage': image, 'datasourceScheme': url.split('://')[0],
             'scope': 'resolved Compose configuration, not database execution proof'})
    for value in expected['notVerified']:
        add('unsupported-or-ambiguous-assertion', 'NOT VERIFIED', value)
    failures = [c for c in checks if c['status'] == 'FAIL']
    return {'ok': not failures, 'classification': 'CUSTOMER_SOURCE_ARCHITECTURE' if failures else None,
            'status': 'FAIL' if failures else ('NOT VERIFIED' if any(c['status'] == 'NOT VERIFIED' for c in checks) else 'PASS'),
            'constraints': expected, 'checks': checks, 'scope': 'bounded static architecture evidence; not full architecture, runtime or UX proof'}
