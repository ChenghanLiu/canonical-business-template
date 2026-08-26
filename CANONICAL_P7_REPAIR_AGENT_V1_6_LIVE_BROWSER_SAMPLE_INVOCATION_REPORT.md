# Canonical P7 Repair Agent V1.6 Live BrowserSample Invocation Report

## V1.5 Gap

V1.5 correctly refused unsafe evidence but never invoked a live authoritative P6 BrowserSample collector. The acceptance artifact at `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.5-clean-benchmark-acceptance/` recorded:

- Full-Fidelity Samples Planned = 12
- Full-Fidelity Samples Collected = 0
- Single Checks Executed From Full-Fidelity Samples = 0
- P7_V1_5_FULL_FIDELITY_ACCEPTANCE = FAIL

The concrete missing edge was `requirement-workflow/repair/repair_agent.py::capture_fresh_evidence_for_context`: it generated `CURRENT_RUNTIME_SOURCE_COMPATIBILITY` diagnostic pages and rejected them with `FULL_FIDELITY_SAMPLE_REQUIRED`, but it had no call into a P6 live collector.

Root-cause artifact:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-v1.5-live-sample-invocation-gap.yaml`

## V1.6 Architecture

Authoritative P6 collector:

- `requirement-workflow/visual-validator/visual_qa_agent.py::collect_live_browser_sample`

P7 invocation point:

- `requirement-workflow/repair/repair_agent.py::capture_fresh_evidence_for_context`

The V1.6 flow is:

`P7 repair attempt -> P6 collect_live_browser_sample -> BrowserSample -> P6 single_check_replay -> KEEP / RETRY / ROLLBACK`

P7 resolves:

- base URL from `--base-url` or P4 runtime evidence (`frontendUrl`)
- backend URL from `--backend-url`, P4 runtime evidence, or the frontend URL port convention
- role accounts from P4 `role-materialization-evidence.yaml`
- route, viewport, checkId, and expected state from original P6 finding contexts
- attempt metadata from repair group, attempt number, and patch hash
- source/runtime asset identity from current customer source hashes

P7 does not duplicate browser launch, login, navigation, readiness, DOM, geometry, console, or network collection logic.

Dry invocation preview:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/p7-v1.6-dry-pet-clinic-invocation-preview.yaml`

Preview count: 12 original V1.5 contexts. P6-RG-004 includes RECEPTION `/admin` 390x844 and ADMIN `/admin` 390x844; the original V1.5 plan also contains a duplicate ADMIN mobile context, so V1.6 will invoke the collector for every listed original context unless the later clean benchmark deduplicates upstream evidence.

## Failure Semantics

The collector path fails closed for:

- browser unavailable
- base URL missing
- role account missing
- login/navigation/readiness/capture failure
- route/role/viewport context mismatch
- source-compatibility diagnostic evidence
- stale attempt/group/patch metadata

No diagnostic downgrade is allowed for KEEP. Historical evidence remains baseline context only.

## Tests

Focused tests:

- P6 collector returns a normalized BrowserSample from supplied authoritative evidence.
- P6 collector rejects `CURRENT_RUNTIME_SOURCE_COMPATIBILITY`.
- P7 invokes the authoritative P6 collector.
- Full-fidelity sample return drives requested P6 check execution.
- Multi-context groups require all contexts to collect and check.
- Failed context blocks KEEP.
- Retry collects a new sample.
- Stale previous-attempt sample is rejected.
- P6-RG-004-style admin/reception overflow contexts are covered by multi-context fixtures.
- OWNER `/resources` accessibility and OWNER `/account` accessibility fixtures remain covered.
- ANONYMOUS `/login` UX fixture remains covered.

Validation run:

- `python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/repair/tests/test_repair_agent.py`
- Result: 47 tests passed.

Broader bounded framework validation:

- Explicit phase/tool test command over compiler, mapper, planner, executor, validator, visual-validator, repair, and workflow tooling tests.
- Result: 367 tests passed.

## Live Smoke

Live smoke attempted: YES

Context:

- role: ANONYMOUS
- route: `/login`
- viewport: 390x844
- base URL: `http://localhost:8094`
- backend URL: `http://localhost:8093`

Runtime:

- frontend HTTP 200
- backend `/actuator/health` returned `{"status":"UP"}`

Smoke result:

- P7/P6 collector edge invoked once.
- Chrome headless fallback timed out after 45 seconds.
- Capture status: `BROWSER_UNAVAILABLE`
- Full-fidelity samples collected in live smoke: 0
- Single checks executed from full-fidelity samples in live smoke: 0
- Customer benchmark functional mutations: 0

Smoke artifact:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/live-smoke/live-smoke-result.json`

## Files Changed

Framework/tooling:

- `requirement-workflow/visual-validator/visual_qa_agent.py`
- `requirement-workflow/visual-validator/tests/test_visual_qa_agent.py`
- `requirement-workflow/visual-validator/README.md`
- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`

Evidence/report artifacts:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-v1.5-live-sample-invocation-gap.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/p7-v1.6-dry-pet-clinic-invocation-preview.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/live-smoke/live-smoke-result.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/live-smoke/live-smoke-result.yaml`
- `CANONICAL_P7_REPAIR_AGENT_V1_6_LIVE_BROWSER_SAMPLE_INVOCATION_REPORT.md`

Customer benchmark functional source changes:

- None.

## Required Lines

P7 Version = 1.6

Authoritative P6 Live BrowserSample Collector Exposed = YES

P7 Invokes Authoritative Live Collector = YES

Live BrowserSample Collector Invocations = 1

Live BrowserSample Collector Successes = 0

Live BrowserSample Collector Failures = 1

Full-Fidelity Samples Collected In Live Smoke = 0

Single Checks Executed From Full-Fidelity Samples In Live Smoke = 0

Diagnostic-Only Samples Used To Authorize KEEP = 0

Historical Evidence Used As Post-Patch Actual = 0

V1.5 Full-Fidelity Requirement Preserved = YES

V1.4 Freshness Policy Preserved = YES

V1.3 Fidelity Policy Preserved = YES

V1.2 Repair Strategy Preserved = YES

V1.1 Transactional Guard Preserved = YES

Customer Benchmark Mutations During Hardening = 0

Pet Clinic Full V1.6 Clean Benchmark Performed = NO

MANUAL_BYPASS = 0

Giant bespoke implementation prompt fallback count = 0
