"""Provider-free Builder completion guidance and unchanged execution boundaries."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.codex_agents import CodexBuilder, CodexFixer
from factory.finishing import snapshot
from factory.provider import CodexProvider, DEFAULT_TIMEOUTS
from factory.runner import ROOT, copy_starter, run
from test_contracts import REQUIREMENTS, checklist
from test_product_media import png_bytes
from test_runner import Engineering, Runtime, Smoke
import test_screenshot_guided as image_tests
from factory.screenshot_guided import scan_references


class PreparedBuilder(CodexBuilder):
    """Prepare a local protocol subprocess fixture, never a model invocation."""
    modes = ('ok',)

    def build(self, source, items, requirements, evidence):
        (source/'fake-settings.json').write_text(json.dumps({'modes':list(self.modes),
            'text':'Implementation summary; host acceptance remains unverified.'}))
        (source/'fixture-partial-source.txt').write_text('preserved controlled implementation fixture')
        return super().build(source, items, requirements, evidence)


class BuilderExecutionTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=ROOT/'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder=Path(self.temp.name).resolve()
        self.input=self.folder/'requirements.md'
        self.input.write_text(REQUIREMENTS)
        self.executable=self.folder/'fake-codex'
        self.executable.write_text('#!'+sys.executable+'\n'+(ROOT/'tests/fixtures/fake_codex.py').read_text())
        self.executable.chmod(0o755)
        self.provider=CodexProvider(executable=self.executable,model='gpt-6.1-sol',transport='https',max_attempts=1)
        self.agent=PreparedBuilder(self.provider)
        self.engineering=Engineering()
        self.runtime=Runtime(None,None)
        self.smoke=Smoke(None)

    def execute(self,**kwargs):
        with patch('factory.runner.preflight'):
            return run(self.input,self.folder/'run',self.agent,engineering=self.engineering,
                runtime_factory=lambda *a:self.runtime,smoke_factory=lambda *a:self.smoke,**kwargs)

    def test_effective_prompt_reaches_native_stdin_without_extra_role_or_call(self):
        source=copy_starter(self.folder/'source')
        self.agent.build(source,checklist(),REQUIREMENTS,self.folder/'builder')
        calls=json.loads((source/'fake-calls.json').read_text())
        self.assertEqual(len(calls),1)
        self.assertEqual(len(self.agent.usage),1)
        prompt=calls[0]['prompt']
        section=prompt.split('BUILDER EXECUTION AND COMPLETION CONTRACT:\n',1)[1].split('\nAUTHORIZATION CONTRACT',1)[0]
        for obligation in ('complete required application first','executable customer API/browser tests',
            'missing workflow, placeholder or decorative action is not completion',
            'do not repeat a successful check with unchanged relevant inputs',
            'do not reconstruct\nglobal caches','remaining acceptance-owned findings',
            'Required screenshot fidelity is implementation','genuine completed provider turn'):
            self.assertIn(obligation,section)
        self.assertTrue(prompt.endswith(REQUIREMENTS))
        self.assertIn(json.dumps(checklist(),ensure_ascii=False),prompt)
        self.assertIn('FUNCTIONAL FLOOR',prompt)
        self.assertIn('model_provider="factory_openai_https"',calls[0]['args'])
        self.assertEqual(self.agent.usage[0]['status'],'PASS')

    def test_builder_summary_cannot_skip_independent_build_or_final_acceptance(self):
        result=self.execute()
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(self.engineering.builds,1)
        self.assertEqual([c[0] for c in self.smoke.calls],['api','browser','api','browser'])
        self.assertEqual((self.runtime.starts,self.runtime.resets,self.runtime.stops),(1,2,1))
        self.assertEqual([r['role'] for r in result['provider']],['builder'])

    def test_concrete_host_failure_still_uses_existing_fixer_and_real_rebuild_hook(self):
        self.smoke.api_failures=1
        fixer=CodexFixer(self.provider)
        result=self.execute(fixer=fixer)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['repairRounds'],1)
        self.assertEqual(self.runtime.rebuilds,1)
        self.assertEqual([r['role'] for r in result['provider']],['builder','fixer'])
        self.assertEqual(len(fixer.usage),1)
        source=self.folder/'run/source'
        calls=json.loads((source/'fake-calls.json').read_text())
        self.assertEqual(len(calls),2)
        self.assertNotIn('BUILDER EXECUTION AND COMPLETION CONTRACT',calls[1]['prompt'])
        self.assertEqual([c[0] for c in self.smoke.calls][-2:],['api','browser'])

    def test_timeout_never_promotes_partial_source_or_starts_host_validation(self):
        self.agent.modes=('timeout',)
        self.provider.timeout=0.3
        result=self.execute()
        self.assertEqual(DEFAULT_TIMEOUTS['builder'],3600)
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(self.engineering.builds,0)
        self.assertEqual(self.runtime.starts,0)
        self.assertEqual(len(result['provider']),1)
        self.assertTrue(result['provider'][0]['timeout'])
        self.assertTrue((self.folder/'run/source/fixture-partial-source.txt').is_file())
        self.assertTrue((self.folder/'run/builder/attempt-1/stdout.jsonl').is_file())

    def test_exit_zero_and_summary_without_completed_turn_still_fail_closed(self):
        self.agent.modes=('no-completion',)
        result=self.execute()
        self.assertEqual(result['status'],'FAIL')
        self.assertEqual(self.engineering.builds,0)
        self.assertEqual(result['provider'][0]['exitCode'],0)
        self.assertEqual(result['provider'][0]['status'],'FAIL')

    def test_ten_initial_images_use_same_https_invocation_and_remain_read_only(self):
        source=copy_starter(self.folder/'source')
        refs=self.folder/'references'
        refs.mkdir()
        for i in range(10):
            (refs/f'{i:02}.png').write_bytes(png_bytes())
        before=snapshot(refs)
        agent=PreparedBuilder(self.provider,refs)
        with patch.object(CodexProvider,'supports_images',return_value=True), \
            patch('factory.screenshot_guided.scan_references',
                side_effect=lambda d,o:scan_references(d,o,image_tests.fast_decoder)):
            agent.build(source,checklist(),REQUIREMENTS,self.folder/'builder')
        self.assertEqual(len(agent.usage),1)
        command=agent.usage[0]['command']
        self.assertEqual([command[i+1] for i,arg in enumerate(command) if arg=='--image'],
            [row['path'] for row in agent.references])
        self.assertEqual(len(agent.references),10)
        self.assertEqual(snapshot(refs),before)
        prompt=json.loads((source/'fake-calls.json').read_text())[0]['prompt']
        for mode in ('DIRECT_REPRODUCTION','GUIDED_ADAPTATION','DESIGN_LANGUAGE_EXTENSION'):
            self.assertIn(mode,prompt)
        for legacy in ('UI DNA','DIRECTORY','DISCOVERY','ui-profile.json'):
            self.assertNotIn(legacy,prompt)

    def test_existing_source_does_not_regenerate_and_preserves_original_inputs(self):
        source=copy_starter(self.folder/'accepted')
        before=snapshot(source)
        with patch('factory.runner.preflight'):
            result=run(self.input,self.folder/'reuse',existing_source=source,engineering=self.engineering,
                runtime_factory=lambda *a:self.runtime,smoke_factory=lambda *a:self.smoke)
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['provider'],[])
        self.assertEqual(snapshot(source),before)
        self.assertFalse((self.folder/'reuse/builder').exists())


if __name__=='__main__':
    unittest.main()
