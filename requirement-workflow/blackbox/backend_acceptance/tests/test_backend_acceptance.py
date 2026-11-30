import importlib.util
import json
import tempfile
import textwrap
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
BLACKBOX = ROOT / "requirement-workflow" / "blackbox"
BACKEND_ACCEPTANCE_PATH = BLACKBOX / "backend_acceptance" / "backend_acceptance.py"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


backend_acceptance = load_module("backend_acceptance_impl", BACKEND_ACCEPTANCE_PATH)


def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def http_interaction(item_id, method="GET", path="/items", status=200, body=None, headers=None):
    return {
        "id": item_id,
        "method": method,
        "path": path,
        "status": status,
        "requestHeaders": headers or {},
        "responseBody": body if body is not None else {},
    }


def result_for(oid, status="PASS", interactions=None, evidence=None, owner=""):
    return {
        "obligationId": oid,
        "status": status,
        "failureOwner": owner,
        "actualResult": status,
        "httpInteractions": interactions if interactions is not None else [http_interaction("h1")],
        "evidence": evidence if evidence is not None else {"normalizedFacts": [{"name": "ok", "sourceInteraction": "h1"}]},
    }


def sample_plan():
    obligations = [
        {
            "obligationId": "ACC-001",
            "sourceRequirementIds": ["REQ-001"],
            "criticality": "REQUIRED",
            "expectedResult": "Employee submits request and it is persisted.",
            "evidenceRequirements": ["BACKEND_API", "PERSISTENCE"],
            "preconditions": [],
            "sideEffects": [],
            "negativeCase": False,
        },
        {
            "obligationId": "ACC-002",
            "sourceRequirementIds": ["REQ-002"],
            "criticality": "REQUIRED",
            "expectedResult": "Manager approval decreases stock.",
            "evidenceRequirements": ["BACKEND_API", "PERSISTENCE"],
            "preconditions": ["submitted request exists"],
            "sideEffects": ["stock decreases"],
            "negativeCase": False,
        },
        {
            "obligationId": "ACC-003",
            "sourceRequirementIds": ["REQ-003"],
            "criticality": "REQUIRED",
            "expectedResult": "Unauthorized user cannot approve.",
            "evidenceRequirements": ["BACKEND_API", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"],
            "preconditions": ["submitted request exists"],
            "sideEffects": [],
            "negativeCase": True,
            "negativeCaseType": "UNAUTHORIZED_ACTION",
        },
        {
            "obligationId": "ACC-004",
            "sourceRequirementIds": ["REQ-004"],
            "criticality": "REQUIRED",
            "expectedResult": "Insufficient stock is rejected.",
            "evidenceRequirements": ["BACKEND_API", "NEGATIVE_BEHAVIOR"],
            "preconditions": ["stock is insufficient"],
            "sideEffects": [],
            "negativeCase": True,
            "negativeCaseType": "INSUFFICIENT_RESOURCE",
        },
        {
            "obligationId": "ACC-005",
            "sourceRequirementIds": ["REQ-005"],
            "criticality": "REQUIRED",
            "expectedResult": "Visual catalog renders.",
            "evidenceRequirements": ["BROWSER", "VISUAL"],
            "preconditions": [],
            "sideEffects": [],
            "negativeCase": False,
        },
    ]
    return {
        "schemaVersion": 1,
        "acceptancePlanVersion": "black-box-acceptance-plan-v1",
        "status": "PASS",
        "source": {"requirementsHash": "req-hash"},
        "sourceRequirements": [
            {"requirementId": "REQ-001"},
            {"requirementId": "REQ-002"},
            {"requirementId": "REQ-003"},
            {"requirementId": "REQ-004"},
            {"requirementId": "REQ-005"},
        ],
        "acceptanceObligations": obligations,
    }


def sample_matrix():
    return {
        "schemaVersion": 1,
        "sourceToObligations": {
            "REQ-001": [{"obligationId": "ACC-001"}],
            "REQ-002": [{"obligationId": "ACC-002"}],
            "REQ-003": [{"obligationId": "ACC-003"}],
            "REQ-004": [{"obligationId": "ACC-004"}],
            "REQ-005": [{"obligationId": "ACC-005"}],
        },
        "unaccountedRequiredRequirementIds": [],
    }


class SyntheticHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"
    requests = {}
    next_id = 1
    stock = 5

    def log_message(self, *args):
        return

    def write_response(self, status, payload):
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def read_body(self):
        size = int(self.headers.get("Content-Length", "0"))
        if not size:
            return {}
        return json.loads(self.rfile.read(size).decode("utf-8"))

    def do_GET(self):
        if self.path.startswith("/requests/"):
            req_id = self.path.rsplit("/", 1)[1]
            record = self.requests.get(req_id)
            self.write_response(200 if record else 404, record or {"error": "missing"})
            return
        if self.path == "/resource":
            self.write_response(200, {"stock": self.stock})
            return
        self.write_response(404, {"error": "missing"})

    def do_POST(self):
        body = self.read_body()
        if self.path == "/requests":
            req_id = str(self.next_id)
            self.__class__.next_id += 1
            record = {"id": req_id, "status": "SUBMITTED", "quantity": int(body.get("quantity", 1))}
            self.requests[req_id] = record
            self.write_response(201, {"data": record})
            return
        if self.path.endswith("/approve") or self.path == "/approval-actions":
            actor = self.headers.get("X-Actor")
            if actor != "manager":
                self.write_response(403, {"error": "forbidden"})
                return
            req_id = body.get("requestId") or self.path.split("/")[2]
            self.requests[req_id]["status"] = "APPROVED"
            self.__class__.stock -= self.requests[req_id]["quantity"]
            self.write_response(200, {"result": {"request": self.requests[req_id], "stock": self.stock}})
            return
        if self.path == "/reserve":
            qty = int(body.get("quantity", 0))
            if qty > self.stock:
                self.write_response(409, {"error": "insufficient stock"})
                return
            self.__class__.stock -= qty
            self.write_response(201, {"remaining": self.stock})
            return
        self.write_response(404, {"error": "missing"})


class SyntheticServer:
    def __enter__(self):
        SyntheticHandler.requests = {}
        SyntheticHandler.next_id = 1
        SyntheticHandler.stock = 5
        self.server = HTTPServer(("127.0.0.1", 0), SyntheticHandler)
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.daemon = True
        self.thread.start()
        self.url = "http://127.0.0.1:%s" % self.server.server_address[1]
        return self

    def __exit__(self, exc_type, exc, tb):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)


class BackendAcceptanceStage3Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.plan = sample_plan()
        self.matrix = sample_matrix()
        self.selected = backend_acceptance.select_backend_obligations(self.plan)

    def tearDown(self):
        self.tmp.cleanup()

    def write_inputs(self, adapter_script, covered=None):
        plan_path = self.root / "black-box-acceptance-plan-v1.json"
        matrix_path = self.root / "requirement-coverage-matrix.json"
        freeze_path = self.root / "acceptance-freeze-manifest.json"
        customer = self.root / "customer"
        adapter = self.root / "adapter"
        customer.mkdir()
        adapter.mkdir()
        write_json(plan_path, self.plan)
        write_json(matrix_path, self.matrix)
        write_json(freeze_path, {"schemaVersion": 1, "acceptancePlanHash": backend_acceptance.data_hash(self.plan)})
        (customer / "README.md").write_text("customer source\n", encoding="utf-8")
        (adapter / "adapter.py").write_text(textwrap.dedent(adapter_script), encoding="utf-8")
        manifest = {
            "schemaVersion": 1,
            "adapterType": "customer-specific-backend-api",
            "coveredObligationIds": covered or [item["obligationId"] for item in self.selected],
            "command": [str(Path(__import__("sys").executable)), "adapter.py"],
        }
        manifest_path = adapter / "adapter-manifest.json"
        write_json(manifest_path, manifest)
        return plan_path, matrix_path, freeze_path, customer, manifest_path

    def test_selector_keeps_backend_relevant_required_obligations_only(self):
        selected = backend_acceptance.select_backend_obligations(self.plan)
        self.assertEqual(["ACC-001", "ACC-002", "ACC-003", "ACC-004"], [item["obligationId"] for item in selected])

    def test_no_generic_endpoint_or_response_dsl_terms_are_defined(self):
        text = BACKEND_ACCEPTANCE_PATH.read_text(encoding="utf-8")
        for forbidden in ["collectionPath", "valuePath", "responsePath", "identifierPath", "responseKind", "roleMap", "dtoMap"]:
            self.assertNotIn(forbidden, text)

    def test_manifest_must_cover_every_required_backend_obligation(self):
        validation = backend_acceptance.validate_adapter_manifest({"schemaVersion": 1, "command": ["python"], "coveredObligationIds": ["ACC-001"]}, self.selected)
        self.assertEqual("FAIL", validation["status"])
        self.assertIn("manifest missing required backend obligations", "; ".join(validation["findings"]))

    def test_manifest_rejects_unknown_obligation_ids(self):
        validation = backend_acceptance.validate_adapter_manifest({"schemaVersion": 1, "command": ["python"], "coveredObligationIds": ["ACC-001", "ACC-999"]}, self.selected)
        self.assertEqual("FAIL", validation["status"])
        self.assertIn("manifest covers unknown obligations", "; ".join(validation["findings"]))

    def test_pass_requires_real_http_evidence(self):
        top, summary, results = backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [result_for("ACC-001", interactions=[])]})
        self.assertEqual("FAIL", top)
        self.assertEqual("ACCEPTANCE_ADAPTER", results[0]["failureOwner"])
        self.assertIn("missing real HTTP evidence", results[0]["findings"])

    def test_persistence_pass_requires_read_back_strength(self):
        bad = result_for("ACC-001", evidence={})
        top, _, results = backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing persistence/read-back evidence", results[0]["findings"])

    def test_authorization_pass_requires_allow_or_deny_evidence(self):
        bad = result_for("ACC-003", interactions=[http_interaction("h1", status=200)], evidence={"negative": True})
        top, _, results = backend_acceptance.aggregate_results([self.selected[2]], {"schemaVersion": 1, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing authorization evidence", results[0]["findings"])

    def test_legacy_error_status_cannot_invent_authorization_or_negative_proof(self):
        for status in [401, 403, 500]:
            raw = result_for("ACC-003", interactions=[http_interaction("unrelated", status=status)])
            checked = backend_acceptance.validate_result_for_obligation(raw, self.selected[2])
            self.assertNotEqual("PASS", checked["status"])
            self.assertIn("missing authorization evidence", checked["findings"])
            self.assertIn("missing negative behavior evidence", checked["findings"])

    def test_negative_pass_requires_negative_behavior_evidence(self):
        bad = result_for("ACC-004", interactions=[http_interaction("h1", status=200)], evidence={"normalizedFacts": [{"sourceInteraction": "h1"}]})
        top, _, results = backend_acceptance.aggregate_results([self.selected[3]], {"schemaVersion": 1, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing negative behavior evidence", results[0]["findings"])

    def test_cross_entity_pass_requires_side_effect_evidence(self):
        bad = result_for("ACC-002", evidence={"readBack": True})
        top, _, results = backend_acceptance.aggregate_results([self.selected[1]], {"schemaVersion": 1, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("missing cross-entity side-effect evidence", results[0]["findings"])

    def test_invalid_pass_surfaces_contract_rejection_not_success_claim(self):
        raw = result_for("ACC-002", evidence={"readBack": ["h1"]})
        raw["actualResult"] = "All explicit subcases passed with real HTTP assertions"
        original = json.dumps(raw, sort_keys=True)
        checked = backend_acceptance.validate_result_for_obligation(raw, self.selected[1])
        self.assertEqual("FAIL", checked["status"])
        self.assertEqual("ACCEPTANCE_ADAPTER", checked["failureOwner"])
        self.assertEqual("Adapter evidence invalid: missing cross-entity side-effect evidence", checked["actualResult"])
        self.assertEqual(original, json.dumps(raw, sort_keys=True))

    def test_unchanged_state_side_effect_requires_explicit_observations(self):
        obligation = dict(self.selected[1], sideEffects=["Record remains unchanged after rejection"], negativeCase=True)
        interactions = [http_interaction("before", body={"state": "FINAL"}), http_interaction("denied", method="POST", status=409), http_interaction("after", body={"state": "FINAL"})]
        raw = result_for("ACC-002", interactions=interactions, evidence={"readBack": ["before", "after"], "negative": {"sourceInteraction": "denied"}})
        checked = backend_acceptance.validate_result_for_obligation(raw, obligation)
        self.assertEqual("FAIL", checked["status"])
        self.assertIn("missing cross-entity side-effect evidence", checked["findings"])
        for field in ["sideEffects", "crossEntity"]:
            with self.subTest(field=field):
                evidence = dict(raw["evidence"], **{field: [{"beforeInteraction": "before", "afterInteraction": "after", "before": {"state": "FINAL"}, "after": {"state": "FINAL"}, "assertionPassed": True}]})
                valid = backend_acceptance.validate_result_for_obligation(dict(raw, evidence=evidence), obligation)
                self.assertEqual("PASS", valid["status"])

    def test_combined_strengths_retain_side_effect_and_fact_reference_gates(self):
        obligation = dict(self.selected[1], evidenceRequirements=["BACKEND_API", "PERSISTENCE", "AUTHORIZATION", "NEGATIVE_BEHAVIOR"])
        evidence = {"readBack": ["h1"], "authorization": ["denied"], "negative": ["denied"], "sideEffects": [{"sourceInteraction": "h1", "value": {"count": 2}}], "normalizedFacts": [{"sourceInteraction": "h1", "value": {"count": 2}}]}
        raw = result_for("ACC-002", interactions=[http_interaction("h1"), http_interaction("denied", method="POST", status=403)], evidence=evidence)
        self.assertEqual({"HTTP", "READ_BACK", "AUTHORIZATION", "NEGATIVE", "SIDE_EFFECT"}, backend_acceptance.required_evidence_strength(obligation))
        self.assertEqual("PASS", backend_acceptance.validate_result_for_obligation(raw, obligation)["status"])
        missing = dict(evidence, sideEffects=[])
        self.assertEqual("FAIL", backend_acceptance.validate_result_for_obligation(dict(raw, evidence=missing), obligation)["status"])
        broken = dict(evidence, normalizedFacts=[{"sourceInteraction": "absent"}])
        self.assertIn("normalized fact references missing HTTP evidence", backend_acceptance.validate_result_for_obligation(dict(raw, evidence=broken), obligation)["findings"])

    def test_customer_failure_diagnostic_is_not_replaced_by_contract_message(self):
        raw = result_for("ACC-002", status="FAIL", owner="CUSTOMER_CODE", evidence={})
        raw["actualResult"] = "Observed saved record changed despite rejected action"
        checked = backend_acceptance.validate_result_for_obligation(raw, self.selected[1])
        self.assertEqual("FAIL", checked["status"])
        self.assertEqual("CUSTOMER_CODE", checked["failureOwner"])
        self.assertEqual(raw["actualResult"], checked["actualResult"])

    def test_unaccounted_required_backend_obligation_is_blocked(self):
        top, summary, results = backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": []})
        self.assertEqual("BLOCKED", top)
        self.assertEqual(1, summary["requiredBackendObligationsUnaccounted"])
        self.assertEqual("ACCEPTANCE_ADAPTER", results[0]["failureOwner"])

    def test_customer_code_failure_owner_is_preserved(self):
        failure = result_for("ACC-001", status="FAIL", owner="CUSTOMER_CODE", evidence={"readBack": True})
        top, _, results = backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [failure]})
        self.assertEqual("FAIL", top)
        self.assertEqual("CUSTOMER_CODE", results[0]["failureOwner"])

    def test_adapter_failure_is_not_classified_as_customer_failure(self):
        script = "raise SystemExit(2)\n"
        inputs = self.write_inputs(script)
        result = backend_acceptance.run_backend_acceptance(*inputs, output_dir=self.root / "out", backend_base_url="http://127.0.0.1:1", timeout_seconds=5)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual({"ACCEPTANCE_ADAPTER"}, {item["failureOwner"] for item in result["obligationResults"]})

    def test_sensitive_authentication_material_is_redacted(self):
        redacted = backend_acceptance.redact({"Authorization": "Bearer secret", "nested": {"cookie": "abc"}, "safe": "ok"})
        self.assertEqual("[REDACTED]", redacted["Authorization"])
        self.assertEqual("[REDACTED]", redacted["nested"]["cookie"])
        self.assertEqual("ok", redacted["safe"])

    def test_normalized_facts_must_reference_existing_http_interactions(self):
        bad = result_for("ACC-001", evidence={"normalizedFacts": [{"sourceInteraction": "missing"}]})
        top, _, results = backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [bad]})
        self.assertEqual("FAIL", top)
        self.assertIn("normalized fact references missing HTTP evidence", results[0]["findings"])

    def test_real_http_adapter_can_pass_with_customer_specific_routes_auth_and_shapes(self):
        script = r'''
import json, os, urllib.request, urllib.error

base = os.environ["BACKEND_BASE_URL"]
out = os.environ["BACKEND_ACCEPTANCE_EVIDENCE_PATH"]

def call(i, method, path, body=None, headers=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(base + path, data=data, method=method, headers=headers or {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            text = resp.read().decode("utf-8")
            return {"id": i, "method": method, "path": path, "status": resp.status, "responseBody": json.loads(text or "{}"), "requestHeaders": headers or {}}
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8")
        return {"id": i, "method": method, "path": path, "status": err.code, "responseBody": json.loads(text or "{}"), "requestHeaders": headers or {}}

create = call("create", "POST", "/requests", {"quantity": 2})
req_id = create["responseBody"]["data"]["id"]
read = call("read", "GET", "/requests/" + req_id)
before = call("before", "GET", "/resource")
approve = call("approve", "POST", "/approval-actions", {"requestId": req_id}, {"Content-Type": "application/json", "X-Actor": "manager"})
after = call("after", "GET", "/resource")
deny = call("deny", "POST", "/requests/" + req_id + "/approve", {"requestId": req_id}, {"Content-Type": "application/json", "X-Actor": "employee"})
insufficient = call("insufficient", "POST", "/reserve", {"quantity": 999})

payload = {"schemaVersion": 1, "results": [
  {"obligationId": "ACC-001", "status": "PASS", "failureOwner": "", "actualResult": "created and read",
   "httpInteractions": [create, read], "evidence": {"readBack": {"sourceInteraction": "read"}, "normalizedFacts": [{"name": "status", "value": "SUBMITTED", "sourceInteraction": "read"}]}},
  {"obligationId": "ACC-002", "status": "PASS", "failureOwner": "", "actualResult": "approved and stock decreased",
   "httpInteractions": [before, approve, after], "evidence": {"readBack": {"sourceInteraction": "after"}, "sideEffects": [{"before": before["responseBody"]["stock"], "after": after["responseBody"]["stock"], "sourceInteraction": "after"}]}},
  {"obligationId": "ACC-003", "status": "PASS", "failureOwner": "", "actualResult": "employee denied",
   "httpInteractions": [deny], "evidence": {"authorization": {"deniedStatus": deny["status"]}, "negative": {"sourceInteraction": "deny"}}},
  {"obligationId": "ACC-004", "status": "PASS", "failureOwner": "", "actualResult": "insufficient stock rejected",
   "httpInteractions": [insufficient], "evidence": {"negative": {"sourceInteraction": "insufficient"}}}
] }
open(out, "w", encoding="utf-8").write(json.dumps(payload))
'''
        inputs = self.write_inputs(script)
        with SyntheticServer() as server:
            result = backend_acceptance.run_backend_acceptance(*inputs, output_dir=self.root / "out", backend_base_url=server.url, timeout_seconds=10)
        self.assertEqual("PASS", result["status"])
        self.assertEqual(4, result["summary"]["requiredBackendObligationsPlanned"])
        self.assertEqual(4, result["summary"]["requiredBackendObligationsPassed"])
        self.assertTrue((self.root / "out" / "backend-blackbox-acceptance-result.json").exists())
        self.assertTrue((self.root / "out" / "backend-acceptance-coverage.json").exists())

    def test_alternate_json_response_shapes_are_adapter_concerns(self):
        wrapped = result_for("ACC-001", evidence={"readBack": {"record": {"id": "1"}}, "normalizedFacts": [{"sourceInteraction": "h1", "path": "data.record.id"}]})
        flat = result_for("ACC-001", evidence={"readBack": {"id": "1"}, "normalizedFacts": [{"sourceInteraction": "h1", "path": "id"}]})
        self.assertEqual("PASS", backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [wrapped]})[0])
        self.assertEqual("PASS", backend_acceptance.aggregate_results([self.selected[0]], {"schemaVersion": 1, "results": [flat]})[0])

    def test_plan_mutation_during_adapter_execution_is_rejected(self):
        script = '''
import os
open(os.environ["ACCEPTANCE_PLAN_PATH"], "a", encoding="utf-8").write("mutated")
open(os.environ["BACKEND_ACCEPTANCE_EVIDENCE_PATH"], "w", encoding="utf-8").write('{"schemaVersion":1,"results":[]}')
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(backend_acceptance.BackendAcceptanceError):
            backend_acceptance.run_backend_acceptance(*inputs, output_dir=self.root / "out", backend_base_url="http://127.0.0.1:1", timeout_seconds=5)

    def test_customer_source_mutation_during_adapter_execution_is_rejected(self):
        script = '''
import json, os, pathlib
pathlib.Path(os.environ["BACKEND_ACCEPTANCE_EVIDENCE_PATH"]).write_text(json.dumps({"schemaVersion":1,"results":[]}), encoding="utf-8")
pathlib.Path.cwd().parent.joinpath("customer", "new.txt").write_text("mutation", encoding="utf-8")
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(backend_acceptance.BackendAcceptanceError):
            backend_acceptance.run_backend_acceptance(*inputs, output_dir=self.root / "out", backend_base_url="http://127.0.0.1:1", timeout_seconds=5)

    def test_framework_source_mutation_during_adapter_execution_is_rejected(self):
        framework = self.root / "framework"
        framework.mkdir()
        (framework / "source.txt").write_text("before\n", encoding="utf-8")
        script = '''
import json, os, pathlib
pathlib.Path(os.environ["BACKEND_ACCEPTANCE_EVIDENCE_PATH"]).write_text(json.dumps({"schemaVersion":1,"results":[]}), encoding="utf-8")
pathlib.Path.cwd().parent.joinpath("framework", "source.txt").write_text("after\\n", encoding="utf-8")
'''
        inputs = self.write_inputs(script)
        with self.assertRaises(backend_acceptance.BackendAcceptanceError):
            backend_acceptance.run_backend_acceptance(*inputs, output_dir=self.root / "out", backend_base_url="http://127.0.0.1:1", framework_root=framework, timeout_seconds=5)


if __name__ == "__main__":
    unittest.main()
