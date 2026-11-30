"""Real Maven/HTTP verification; deterministic repair provider, no benchmark."""
import http.server
import json
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

BB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BB))
from generation.provider import boundary
from generation.revalidation import Stage2Revalidator, continue_stage2, verify_engineering
from generation.stage2_runtime import probe_http, classify_probe, RuntimeCoordinateError
from repair.bounded_repair import run_bounded_repair, route_findings
from findings import make_finding

POM = '''<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>
<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>3.4.2</version></parent>
<groupId>fixture</groupId><artifactId>early</artifactId><version>1</version><properties><java.version>21</java.version></properties>
<dependencies><dependency><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-web</artifactId></dependency></dependencies>
<build><plugins><plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin></plugins></build></project>'''
JAVA = '''package fixture;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.web.bind.annotation.*;
@SpringBootApplication @RestController
public class App {
 public static void main(String[] args) { SpringApplication.run(App.class,args); }
 @GetMapping("/") public String root() {
  if (Boolean.parseBoolean("BROKEN")) throw new IllegalStateException("customer fixture crash");
  return "ok";
 }
}'''


class FixtureRepair:
    calls = 0
    def repair(self, prompt, customer, result_path, timeout):
        self.calls += 1
        path = customer / "backend/src/main/java/fixture/App.java"
        path.write_text(JAVA.replace("BROKEN", "false"))
        number = int(result_path.name.split("-")[1])
        result_path.write_text(json.dumps({"schemaVersion": 1, "round": number, "status": "FIXED",
            "customerWorkspace": str(customer), "sourceFilesChanged": [str(path.relative_to(customer))],
            "summary": "Corrected deterministic fixture defect", "findingsAddressed": [],
            "findingsNotAddressed": [], "customerLocalChecks": [], "unresolvedIssues": []}))
        return {"status": "PASS"}


class EarlyRepairTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.customer = self.root / "customer"
        source = self.customer / "backend/src/main/java/fixture/App.java"
        source.parent.mkdir(parents=True)
        source.write_text(JAVA.replace("BROKEN", "true"))
        (self.customer / "backend/pom.xml").write_text(POM)
        front = self.customer / "frontend"
        front.mkdir()
        (front / "index.html").write_text('<html><link rel="stylesheet" href="app.css"><body>fixture</body></html>')
        (front / "app.css").write_text('body { color: black; }')
        (self.customer / "generation-result.json").write_text(json.dumps({
            "schemaVersion": 1, "status": "GENERATED", "customerWorkspace": str(self.customer),
            "compiledPromptHash": "a" * 64, "backendBuild": "PASS", "frontendBuild": "PASS",
            "runtimeStartup": "PASS", "customerTests": {"status": "NOT_PRESENT", "count": 0},
            "generatedFilesSummary": ["backend", "frontend"], "unresolvedGenerationIssues": [], "notes": "fixture"}))
        self.framework = self.root / "framework"
        self.framework.mkdir()
        self.plan = self.framework / "plan.json"
        self.plan.write_text('{"frozen": true}')
        self.context = {"stage2": {"compiledGenerationPromptHash": "a" * 64,
            "protectedPaths": [str(self.plan)], "timeoutSeconds": 30}}

    def runtime(self, workspace, run_id, timeout_seconds=30, assets=None):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
        with tempfile.TemporaryFile(mode='w+') as log:
            process = subprocess.Popen(['java', '-jar', str(workspace / 'backend/target/early-1.jar'),
                '--server.port=%s' % port], stdout=log, stderr=log)
            try:
                result = probe_http('http://127.0.0.1:%s' % port, timeout_seconds)
                log.seek(0)
                result = classify_probe(result, log.read(), workspace / 'backend')
                if result['status'] == 'FAIL':
                    self.assertTrue(result['stable500EarlyTermination'])
                    self.assertTrue(result['ownershipEvidence']['customerStackFrames'])
                # The served frontend is independently probed too.
                class Handler(http.server.SimpleHTTPRequestHandler):
                    def __init__(self, *args, **kwargs):
                        super().__init__(*args, directory=str(workspace / 'frontend'), **kwargs)
                    def log_message(self, *args): pass
                server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
                thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
                try:
                    front = probe_http('http://127.0.0.1:%s' % server.server_port, 5)
                finally:
                    server.shutdown(); server.server_close(); thread.join()
                self.assertEqual('PASS', front['status'])
                return dict(result, frontendProbe=front, cleanup={'status': 'PASS'})
            finally:
                process.terminate(); process.wait(timeout=10)

    def flow(self, defect):
        if defect == 'compile':
            (self.customer / 'backend/src/main/java/fixture/App.java').write_text('invalid Java')
        provider = FixtureRepair()
        with patch.object(boundary, 'verify_runtime_startup', side_effect=self.runtime):
            initial = Stage2Revalidator(self.context, self.framework)(self.customer, self.root / 'initial')
            self.assertEqual('FAIL', initial['status'], initial)
            self.assertEqual('REPAIR_REQUIRED', route_findings(initial['findings'])['status'])
            record = {'status': 'FAIL', 'invocation': {'status': 'PASS'}, 'structuredGenerationResultError': '',
                'customerSourceHash': initial['sourceHash'],
                'customerWorkspace': str(self.customer), 'findings': initial['findings']}
            repaired = continue_stage2(record, self.root / 'repair', self.context, self.framework, self.root, provider)
        self.assertEqual('PASS', repaired['status'], repaired)
        self.assertEqual(1, provider.calls)
        self.assertEqual(1, repaired['systemRepairRoundsUsed'])
        validation = repaired['rounds'][0]['revalidation']
        for key in ['backendBuild', 'frontendBuild', 'customerTests', 'runtimeStartup']:
            self.assertEqual('PASS', validation['stage2'][key]['status'])
        self.assertFalse(validation['businessAcceptanceExecuted'])
        self.assertEqual('FREEZE_BINDINGS_AND_RUN_STAGE3_4_5', validation['continuation'])

    def test_real_spring_http500_repaired_and_full_stage2_revalidated(self):
        self.flow('runtime')

    def test_real_maven_compile_failure_repaired_and_full_stage2_revalidated(self):
        self.flow('compile')

    def test_noncustomer_or_nonrepairable_never_invokes_provider(self):
        for owner, repairable in [('ENVIRONMENT', True), ('FRAMEWORK', True), ('ACCEPTANCE_BINDING', True), ('PROVIDER', True), ('CUSTOMER_CODE', False)]:
            with self.subTest(owner=owner):
                finding = make_finding('failure', 'STAGE_2_GENERATION', owner, 'ready', 'failed',
                                       evidence={'observed': True}, repairable=repairable)
                provider = FixtureRepair()
                result = run_bounded_repair(self.customer, [finding], self.root / ('blocked-' + owner),
                    customer_root=self.root, provider=provider)
                self.assertEqual('BLOCKED', result['status'])
                self.assertEqual(0, provider.calls)

    def test_shared_budget_across_early_and_later_entry(self):
        def validation(customer, output):
            return dict(status='PASS', findings=[], **{key: {'status':'PASS'} for key in ['build','runtime','stage3','stage4','stage5']})
        provider = FixtureRepair()
        for index, stage in enumerate(['STAGE_2_GENERATION', 'STAGE_4_BROWSER', 'STAGE_3_BACKEND']):
            finding = make_finding('failure', stage, 'CUSTOMER_CODE', 'ready', 'failed', evidence={'observed':True})
            result = run_bounded_repair(self.customer, [finding], self.root / ('repair-%s' % index),
                customer_root=self.root, provider=provider, revalidator=validation,
                initial_validation_result=dict(sourceHash=boundary.tree_hash(self.customer), sourceHashVerified=True, findings=[finding]))
            self.assertEqual('REPAIR_BUDGET_EXHAUSTED' if index == 2 else 'PASS', result['status'])
        self.assertEqual(2, provider.calls)
        self.assertEqual(2, result['systemRepairRoundsUsed'])
        blocker = make_finding('environment', 'STAGE_2_GENERATION', 'ENVIRONMENT', 'ready', 'unavailable', evidence={'observed':True})
        blocked = run_bounded_repair(self.customer, [blocker], self.root / 'after-budget',
            customer_root=self.root, provider=provider)
        self.assertEqual('BLOCKED', blocked['status'])
        self.assertEqual(2, blocked['systemRepairRoundsUsed'])
        self.assertEqual(2, provider.calls)

    def test_http500_without_customer_evidence_is_not_repairable(self):
        result = classify_probe({'status': 'FAIL'}, 'upstream unavailable', self.customer / 'backend')
        self.assertFalse(result['repairable'])
        self.assertEqual('FRAMEWORK', result['failureOwner'])

    def test_source_defined_exception_logger_proves_customer_handler_ownership(self):
        source = self.customer / 'backend/src/main/java/fixture/App.java'
        source.write_text('package fixture; class ErrorHandler { void log(Exception e) { '
                          'org.slf4j.LoggerFactory.getLogger(ErrorHandler.class).error("request failed", e); } }')
        logs = 'ERROR 1 --- [request-1] fixture.ErrorHandler : request failed\njava.lang.IllegalArgumentException: bad request'
        result = classify_probe({'status':'FAIL'}, logs, self.customer / 'backend')
        self.assertTrue(result['repairable'])
        self.assertTrue(result['ownershipEvidence']['customerErrorLogEvents'])
        unknown = classify_probe({'status':'FAIL'}, logs.replace('fixture.ErrorHandler', 'upstream.ErrorHandler'), self.customer / 'backend')
        self.assertFalse(unknown['repairable'])

    def test_mixed_early_and_later_findings_require_full_acceptance_dependencies(self):
        findings = [make_finding(stage, stage, 'CUSTOMER_CODE', 'ready', 'failed', evidence={'observed': True})
                    for stage in ['STAGE_2_GENERATION', 'STAGE_4_BROWSER']]
        provider = FixtureRepair()
        result = run_bounded_repair(self.customer, findings, self.root / 'mixed', customer_root=self.root,
            provider=provider, framework_root=self.framework, revalidation_context=self.context)
        self.assertEqual('BLOCKED', result['status'])
        self.assertEqual(0, provider.calls)

    def test_invalid_authoritative_runtime_url_is_framework_error(self):
        for url in ['http://example.invalid:1234', 'http://127.0.0.1:bad']:
            with self.subTest(url=url), self.assertRaises(RuntimeCoordinateError):
                probe_http(url, 1)

    def test_repeated500_ends_early_but_503_waits(self):
        class Handler(http.server.BaseHTTPRequestHandler):
            code = 500
            def do_GET(self):
                self.send_response(self.code); self.end_headers()
                self.wfile.write(json.dumps({'status': self.code, 'error': 'fixture', 'timestamp': time.time()}).encode())
            def log_message(self, *args): pass
        server = http.server.ThreadingHTTPServer(('127.0.0.1',0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            tick = time.monotonic(); result = probe_http('http://127.0.0.1:%s' % server.server_port, 10)
            self.assertTrue(result['stable500EarlyTermination'])
            self.assertLess(time.monotonic()-tick, 5)
            Handler.code = 503
            tick = time.monotonic(); result = probe_http('http://127.0.0.1:%s' % server.server_port, 2)
            self.assertFalse(result['stable500EarlyTermination'])
            self.assertGreaterEqual(time.monotonic()-tick, 2)
        finally:
            server.shutdown(); server.server_close(); thread.join()
