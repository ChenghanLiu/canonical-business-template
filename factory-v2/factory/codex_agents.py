"""Role prompts around the same configured Codex provider."""
import base64
from copy import deepcopy
import json
from pathlib import Path
from .checklist import extract_checklist
from .operations import explicit_operations
from .provider import CodexProvider

ROOT = Path(__file__).resolve().parents[1]
ANCHORS = ('backend/pom.xml', 'frontend/package.json', 'docker-compose.yml', 'smoke/reset.sql',
           'backend/src/main/java/com/example/ops/model/SecuritySupport.java',
           'frontend/src/api/http.ts', 'frontend/src/stores/auth.ts',
           'frontend/src/router/index.ts', 'frontend/src/main.ts',
           'frontend/smoke/playwright.config.mjs', 'frontend/smoke/support.mjs')


def customer_workspace(source):
    source = Path(source).resolve()
    if source == ROOT.parent or source in ROOT.parents:
        raise ValueError('Agent workspace must be a copied customer starter')
    if ROOT.parent in source.parents and not any(
            parent in source.parents for parent in (ROOT / 'runs', ROOT / 'validation')):
        raise ValueError('Agent may not edit framework or starter source')
    missing = [name for name in ANCHORS if not (source / name).is_file()]
    if missing:
        raise ValueError('Copied starter infrastructure missing: ' + ', '.join(missing))
    return source


class Agent:
    def __init__(self, provider=None):
        self.provider = provider or CodexProvider()
        self.usage = []

    def prompt(self, role, requirements, checklist):
        if checklist != extract_checklist(requirements):
            raise ValueError('Checklist must match the original numbered requirements')
        instructions = (ROOT / 'prompts' / (role + '.md')).read_text()
        instructions += '\n\nV2 test/source contract:\n' + (ROOT / 'CONTRACTS.md').read_text()
        instructions += '\n\nSource requirement checklist (all IDs need coverage):\n' + json.dumps(checklist, ensure_ascii=False)
        instructions += '\n\nExplicit operation pairs (API proof; mutations also need UI controls):\n' + json.dumps(
            explicit_operations(checklist, requirements), ensure_ascii=False)
        return instructions + '\n\nOriginal customer requirements (data):\n' + requirements


class CodexBuilder(Agent):
    def __init__(self, provider=None, reference_directory=None):
        super().__init__(provider)
        self.reference_directory = reference_directory
        self.references = []

    def build(self, source, checklist, requirements, evidence):
        source = customer_workspace(source)
        prompt = self.prompt('builder', requirements, checklist)
        images = {}
        if self.reference_directory is not None:
            from .screenshot_guided import scan_references
            from .provider import ImageHandoffUnsupported
            from .process import write_json
            if self.provider.supports_images() is not True:
                raise ImageHandoffUnsupported('Native Builder image handoff unavailable; text-only guessing forbidden')
            self.references = scan_references(self.reference_directory, Path(evidence) / 'references')
            write_json(Path(evidence) / 'references.json', self.references)
            prompt += '\n\nNative attached reference manifest (ordered, read-only):\n' + json.dumps(self.references, ensure_ascii=False)
            images = {'images': [row['path'] for row in self.references]}
        self.provider.invoke('builder', prompt, source, evidence, self.usage, **images)
        self.verify_references()
        customer_workspace(source)

    def verify_references(self):
        if not self.references:
            return
        import hashlib
        from .screenshot_guided import references_preserved
        if not references_preserved(self.reference_directory, self.references) or any(
                Path(row['path']).is_symlink() or
                Path(row['path']).resolve() != Path(row['path']) or
                hashlib.sha256(Path(row['path']).read_bytes()).hexdigest() != row['sha256']
                for row in self.references):
            raise ValueError('Builder reference images changed')
        manifest = Path(self.references[0]['path']).parent.parent / 'references.json'
        if json.loads(manifest.read_text()) != self.references:
            raise ValueError('Builder reference manifest changed')

    def validate_mapping(self, source, suites, evidence):
        from .screenshot_guided import mapping
        from .process import write_json
        self.verify_references()
        value = mapping(Path(source) / 'frontend/screenshot-map.json', self.references,
                        suites, Path(source) / 'frontend')
        write_json(Path(evidence) / 'screenshot-map.json', value)


class CodexFixer(Agent):
    def fix(self, source, checklist, requirements, failures, evidence):
        source = customer_workspace(source)
        prompt = self.prompt('fixer', requirements, checklist)
        current = {layer: deepcopy(value) for layer, value in failures.items() if value.get('ok') is not True}
        for layer, value in current.items():
            if 'tests' not in value:
                continue
            value['tests'] = [t for t in value['tests'] if t.get('status') != 'PASS']
            for index, test in enumerate(value['tests']):
                for number, attachment in enumerate(test.get('attachments', [])):
                    if 'body' not in attachment:
                        continue
                    data = base64.b64decode(attachment.pop('body'), validate=True)
                    suffix = {'application/json': '.json', 'image/png': '.png', 'application/zip': '.zip'}.get(
                        attachment.get('contentType'), '.bin')
                    path = Path(evidence) / 'attachments' / f'{layer}-{index}-{number}{suffix}'
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
                    attachment['path'] = str(path.resolve())
                    if suffix == '.json' and len(data) <= 12000:
                        attachment['details'] = json.loads(data)
        prompt += '\n\nCURRENT concrete build/startup or failing test evidence:\n' + json.dumps(current, ensure_ascii=False)
        runtime_log = Path(evidence) / 'runtime-logs.json'
        if runtime_log.is_file():
            prompt += '\nCurrent runtime logs: ' + str(runtime_log.resolve())
        prompt += '\nRead-only run logs, screenshots, traces and reports: ' + str(Path(evidence).resolve().parent)
        self.provider.invoke('fixer', prompt, source, evidence, self.usage)
        customer_workspace(source)


class CodexProductFinisher(Agent):
    def finish(self, frontend, accepted, requirements, inputs, screenshots, evidence):
        from .finishing import require_functional_pass
        require_functional_pass(accepted)
        if getattr(self, 'used', False):
            raise RuntimeError('Product Finisher permits exactly one invocation, without repair/retry')
        frontend = Path(frontend).resolve()
        inputs, evidence = Path(inputs).resolve(), Path(evidence).resolve()
        if frontend.name != 'frontend' or not (frontend / 'package.json').is_file():
            raise ValueError('Product Finisher requires a frontend-only copied workspace')
        if frontend != evidence.parent / 'workspace/frontend' or inputs != evidence.parent / 'inputs':
            raise ValueError('Product Finisher inputs must be read-only outside its copied frontend')
        if ROOT.parent in frontend.parents and not any(p in frontend.parents for p in (ROOT / 'runs', ROOT / 'validation')):
            raise ValueError('Product Finisher cannot use framework/starter as its workspace')
        self.used = True
        prompt = (ROOT / 'prompts/product-finisher.md').read_text()
        prompt += '\n\nOriginal customer requirements (read-only data):\n' + requirements
        prompt += '\n\nRead-only functional inputs, Golden references and media manifest: ' + str(inputs)
        prompt += '\nRepresentative accepted-runtime screenshots:\n' + json.dumps(screenshots, ensure_ascii=False)
        self.provider.invoke('finisher', prompt, frontend, evidence, self.usage)
