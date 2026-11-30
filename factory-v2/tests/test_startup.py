import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from factory.runner import ROOT, LocalEngineering, copy_starter, run
from factory.runtime import ComposeRuntime, SourceFailure
from test_contracts import REQUIREMENTS, suites
from test_runner import Engineering, Fixer, Runtime, Smoke


TRACE = ('HikariPool-1 - Start completed.\nSuccessfully applied 4 migrations\n'
         'Application run failed\nCaused by: org.hibernate.tool.schema.spi.SchemaManagementException: '
         'Schema-validation: wrong column type encountered in column [amount] in table [items]; '
         'found [decimal (Types#DECIMAL)], but expecting [float(53) (Types#FLOAT)]\n')


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.runtime = ComposeRuntime(ROOT / 'starter', self.folder)
        self.rows = [{'Service': 'backend', 'State': 'exited', 'ExitCode': 1},
                     {'Service': 'mysql', 'State': 'running', 'Health': 'healthy'},
                     {'Service': 'frontend', 'State': 'running'}]
        self.backend_log = TRACE
        self.calls = []
        self.port_ok = True
        def call(*args, **kwargs):
            self.calls.append(args)
            self.runtime.count += 1
            if args[0] == 'port':
                return {'ok': self.port_ok, 'stdout': '127.0.0.1:45678' if self.port_ok else '', 'stderr': ''}
            if args[0] == 'ps':
                return {'ok': True, 'stdout': '\n'.join(json.dumps(row) for row in self.rows)}
            return {'ok': True, 'stdout': self.backend_log if args[-1] == 'backend' else 'ready for connections', 'stderr': ''}
        self.runtime.call = call

    def test_exited_backend_has_concrete_logs_probe_and_status_before_fixer(self):
        with patch('factory.runtime.urlopen', side_effect=OSError('Connection refused')):
            with self.assertRaises(SourceFailure) as caught:
                self.runtime.ready()
        failure = caught.exception.failures['startup']
        evidence = json.loads(Path(failure['evidence']).read_text())
        self.assertEqual(evidence['containers']['backend']['ExitCode'], 1)
        self.assertEqual(evidence['containers']['mysql']['Health'], 'healthy')
        self.assertEqual(evidence['probes'], [{'error': 'Connection refused'}])
        self.assertIn('Schema-validation', failure['backendLog'])
        self.assertEqual(set(evidence['logs']), {'backend', 'mysql', 'frontend'})
        self.assertEqual(evidence['url'], 'http://127.0.0.1:45678/actuator/health')
        self.assertEqual(evidence['timeoutSeconds'], 90)

    def test_already_exited_before_port_lookup_still_captures_source_defect(self):
        self.port_ok = False
        with self.assertRaises(SourceFailure) as caught:
            self.runtime.ready()
        self.assertIn('Schema-validation', caught.exception.failures['startup']['backendLog'])

    def test_mysql_unavailable_unknown_exception_or_oom_is_not_repairable(self):
        for kind in ('mysql', 'unknown', 'oom'):
            with self.subTest(kind=kind):
                self.backend_log = TRACE if kind != 'unknown' else 'Application run failed: connection refused'
                self.rows[0]['ExitCode'] = 137 if kind == 'oom' else 1
                self.rows[1]['Health'] = 'unhealthy' if kind == 'mysql' else 'healthy'
                with patch('factory.runtime.urlopen', side_effect=OSError('refused')):
                    with self.assertRaises(RuntimeError) as caught:
                        self.runtime.ready()
                self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_docker_ps_failure_is_not_customer_failure(self):
        self.runtime.call = Mock(side_effect=[{'ok': True, 'stdout': '127.0.0.1:45678'},
                                              RuntimeError('Docker daemon unavailable')])
        with patch('factory.runtime.urlopen', side_effect=OSError('refused')):
            with self.assertRaisesRegex(RuntimeError, 'Docker daemon unavailable') as caught:
                self.runtime.ready()
        self.assertNotIsInstance(caught.exception, SourceFailure)

    def test_healthy_endpoints_succeed_with_exact_paths_and_no_fixer_signal(self):
        response = Mock()
        response.__enter__ = Mock(return_value=Mock(status=200))
        response.__exit__ = Mock(return_value=False)
        with patch('factory.runtime.urlopen', return_value=response) as request:
            self.runtime.ready()
        self.assertEqual([c.args[0] for c in request.call_args_list],
                         ['http://127.0.0.1:45678/actuator/health', 'http://127.0.0.1:45678/'])
        self.assertEqual(len(list(self.folder.glob('readiness-*.json'))), 2)
        self.assertFalse(any(c[0] == 'logs' for c in self.calls))

    def test_running_backend_timeout_with_schema_text_is_not_sent_to_fixer(self):
        self.rows[0]['State'] = 'running'
        with patch('factory.runtime.urlopen', side_effect=OSError('HTTP Error 503')), \
             patch('factory.runtime.time.monotonic', side_effect=[100, 101, 102, 191]):
            with self.assertRaises(RuntimeError) as caught:
                self.runtime.ready()
        self.assertNotIsInstance(caught.exception, SourceFailure)


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.engineering = LocalEngineering()
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def test_concrete_java_and_typescript_errors_have_evidence(self):
        for layer, text in (
            ('backend', '[ERROR] COMPILATION ERROR\n[ERROR] /copy/backend/src/main/java/App.java:[12,4] cannot find symbol\n'
             '[ERROR] Failed to execute goal org.apache.maven.plugins:maven-compiler-plugin:compile'),
            ('frontend', 'src/App.vue(12,4): error TS2339: Property missing')):
            def execute(argv, cwd, log):
                value = {'command': list(argv), 'ok': False, 'exitCode': 1, 'timeout': False, 'stdout': text, 'stderr': ''}
                log.write_text(json.dumps(value))
                return value
            with self.subTest(layer=layer), patch('factory.runner.command', side_effect=execute):
                with self.assertRaises(SourceFailure) as caught:
                    self.engineering.compile(['fixture'], self.folder, self.folder / 'receipt.json', layer)
                self.assertEqual(caught.exception.failures['build']['compilerLog'], text)

    def test_tool_dependency_and_timeout_failures_are_not_repairable(self):
        for text, timeout in (('release version 21 not supported', False), ('Could not resolve dependencies', False),
                              ('Java executable not found', False), ('Docker daemon unavailable', False),
                              ('src/App.vue(12,4): error TS2339: missing', True)):
            with self.subTest(text=text), patch('factory.runner.command', return_value={
                    'ok': False, 'exitCode': 1, 'timeout': timeout, 'stdout': text, 'stderr': ''}):
                with self.assertRaises(RuntimeError) as caught:
                    self.engineering.compile(['fixture'], ROOT, Path('receipt.json'), 'frontend')
                self.assertNotIsInstance(caught.exception, SourceFailure)


class StartupRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.input = copy_starter(self.folder / 'input')
        self.requirements = self.folder / 'requirements.md'
        self.requirements.write_text(REQUIREMENTS)
        self.engineering, self.runtime, self.smoke = Engineering(), Runtime(None, None), Smoke(None)
        self.fixer = Fixer()
        self.builder = Mock()
        self.builder.usage = []
        self.failures = {'startup': {'ok': False, 'error': 'proven schema mismatch', 'backendLog': TRACE}}

    def execute(self, **kwargs):
        with patch('factory.runner.preflight'):
            return run(self.requirements, self.folder / 'run', self.builder, existing_source=self.input,
                       fixer=self.fixer, engineering=self.engineering, runtime_factory=lambda *a: self.runtime,
                       smoke_factory=lambda *a: self.smoke, **kwargs)

    def broken_start(self):
        self.runtime.starts += 1
        raise SourceFailure('proven schema mismatch', self.failures)

    def test_proven_start_failure_repair_rebuild_reset_full_smoke_and_preservation(self):
        before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.input.rglob('*') if p.is_file()}
        self.runtime.start = self.broken_start
        result = self.execute(repair_limit=1)
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('PASS', 1, 1))
        self.assertEqual((self.runtime.starts, self.runtime.rebuilds, self.runtime.stops), (1, 1, 1))
        self.assertEqual((self.engineering.builds, self.runtime.resets), (2, 2))
        self.assertEqual([c[0] for c in self.smoke.calls], ['api', 'browser', 'api', 'browser'])
        self.assertEqual(json.loads((self.folder / 'run/repair-1/failures.json').read_text()), self.failures)
        self.assertEqual(before, {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in self.input.rglob('*') if p.is_file()})
        self.builder.build.assert_not_called()

    def test_source_build_failure_reaches_same_loop_before_first_runtime(self):
        self.engineering.build = Mock(side_effect=[SourceFailure('compiler error', {
            'build': {'ok': False, 'error': 'compiler error', 'compilerLog': 'file:line'}}),
            {'backend': True, 'frontend': True}])
        result = self.execute(repair_limit=1)
        self.assertEqual((result['status'], self.fixer.calls, self.runtime.starts, self.runtime.rebuilds), ('PASS', 1, 1, 0))

    def test_unrelated_smoke_failure_after_startup_repair_stops_at_one_round(self):
        self.runtime.start = self.broken_start
        self.smoke.api_failures = 1
        result = self.execute(repair_limit=1)
        self.assertEqual((result['status'], self.fixer.calls, result['repairRounds']), ('FAIL', 1, 1))
        self.assertFalse((self.folder / 'run/final-smoke').exists())
        self.assertEqual(self.runtime.stops, 1)

    def test_no_budget_no_fixer_and_no_false_smoke_completion(self):
        self.runtime.start = self.broken_start
        result = self.execute(repair_limit=0)
        self.assertEqual((result['status'], self.fixer.calls, result['apiSmoke'], result['browserSmoke']), ('FAIL', 0, None, None))
        self.assertEqual(result['error'], 'proven schema mismatch')

    def test_new_tool_failure_after_repair_does_not_trigger_another_fixer(self):
        self.runtime.start = self.broken_start
        self.runtime.rebuild = Mock(side_effect=RuntimeError('MySQL unavailable'))
        result = self.execute()
        self.assertEqual((result['status'], self.fixer.calls, self.runtime.stops), ('FAIL', 1, 1))
        self.assertIn('MySQL unavailable', result['error'])

    def test_repair_cannot_drop_tests_or_skip_final_smoke(self):
        self.runtime.start = self.broken_start
        self.smoke.discover = lambda output: suites() if self.fixer.calls == 0 else {'api': [], 'browser': []}
        result = self.execute(repair_limit=1)
        self.assertEqual((result['status'], self.fixer.calls, self.runtime.rebuilds), ('FAIL', 1, 0))
        self.assertEqual(self.runtime.stops, 1)
