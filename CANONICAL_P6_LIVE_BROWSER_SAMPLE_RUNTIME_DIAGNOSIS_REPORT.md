# Canonical P6 Live BrowserSample Runtime Diagnosis Report

## Original Failure

The P7 V1.6 hardening smoke invoked the P6 collector but returned `BROWSER_UNAVAILABLE`:

- collector invocations: 1
- collector successes: 0
- full-fidelity samples: 0
- single checks from full-fidelity samples: 0

The failed artifact was:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-hardening/live-smoke/live-smoke-result.json`

## Timeout Stage

The timeout was not a generic Chrome launch failure. A minimal `chrome --dump-dom about:blank` probe produced DOM on stdout, then failed to exit before the subprocess timeout.

Exact stage:

- `browserShutdownAfterDomProduced`

Original backend:

- `CHROME_DUMP_SUBPROCESS`

Original problem:

- `subprocess.run(... --dump-dom ..., timeout=45)` treated a non-exiting Chrome process as `BROWSER_UNAVAILABLE`.
- The dump backend also could not authenticate OWNER/VET/ADMIN/RECEPTION role contexts.

Diagnosis artifact:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/live-browser-collector-diagnosis.yaml`

## Browser Stack

Actual P6 implementation before this diagnosis:

- P6 consumed `browser-evidence.json` and normalized pages through `normalize_browser_sample`.
- P6 single-check replay used `single_check_replay`.
- Prior full P6 runs succeeded because browser evidence had already been collected externally and passed into P6; the framework did not have a reusable internal browser lifecycle helper until V1.6.

Current fixed collector backend:

- `CHROME_CDP`
- executable: `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`
- version: `Google Chrome 151.0.7922.174`
- Playwright: not installed
- Selenium: not installed

## Narrow Fix

Changed only P6 collector lifecycle plumbing in:

- `requirement-workflow/visual-validator/visual_qa_agent.py`

The collector now falls back to a P6-owned Chrome DevTools Protocol lifecycle helper when Playwright is unavailable:

- launches Chrome with an isolated temporary profile
- waits for `DevToolsActivePort`
- connects to the page target over CDP
- applies viewport via `Emulation.setDeviceMetricsOverride`
- resolves OWNER auth through the backend login API
- writes `ops_token` to same-origin localStorage
- navigates to the requested route
- waits for deterministic page readiness
- captures DOM, geometry, media, accessibility, chart, asset, and readiness data
- serializes a normal P6 BrowserSample
- closes the socket and terminates the Chrome process in `finally`

P6 check semantics did not change. P7 strategy and KEEP/rollback policy did not change.

## Smoke Results

Direct P6 collector smoke:

- role: OWNER
- route: `/resources`
- viewport: 390x844
- check: `P6-ACCESSIBILITY-BASIC`
- result: `PASS` for collection, `FAIL` for the accessibility check
- sample: `39d7bceefa0dea26`

The check failure is acceptable for this task. The objective was to prove real full-fidelity sample collection and check execution, not to repair the customer UI.

P7 integration smoke:

- path: `repair_agent.py::capture_fresh_evidence_for_context`
- collector invocation: 1
- collector success: 1
- full-fidelity samples: 1
- single checks from full-fidelity samples: 1
- replay status: `FAIL`

Artifacts:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/live-browser-sample.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/live-single-check-result.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/live-browser-smoke-summary.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/direct-p6/`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-live-browser-sample-diagnosis/p7-integration/`

Timing evidence from direct P6 smoke:

- browserLaunchMs: 6330
- browserConnectionMs: 1021
- contextCreateMs: 1450
- authMs: 6921
- navigationAndReadinessMs: 3964
- evidenceCaptureMs: 396
- totalMs: 21120

## Validation

Focused P6/P7 tests:

- `python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/repair/tests/test_repair_agent.py`
- Result: 48 tests passed.

Broader bounded framework tests:

- compiler, mapper, planner, executor, validator, visual-validator, repair, and workflow tooling tests
- Result: 368 tests passed.

Customer functional source changes:

- 0

P7 V1.6 clean benchmark:

- not performed

P8/final orchestrator:

- not implemented

## Required Lines

Browser Backend = CHROME_CDP

Original Timeout Stage = browserShutdownAfterDomProduced

Root Cause Identified = YES

P6 Check Semantics Changed = NO

Customer Functional Source Changes = 0

Direct P6 Live Collector Smoke = PASS

P7-to-P6 Live Collector Smoke = PASS

Live BrowserSample Collector Invocations = 1

Live BrowserSample Collector Successes = 1

Full-Fidelity Samples Collected = 1

Single Checks Executed From Full-Fidelity Samples = 1

Diagnostic-Only Samples Used To Authorize KEEP = 0

Historical Evidence Used As Post-Patch Actual = 0

P7 V1.6 Clean Benchmark Performed = NO

P8 Implemented = NO

Final Orchestrator Implemented = NO

## Readiness

The P6 live BrowserSample collector can now collect a real full-fidelity sample from the current pet-clinic runtime and P7 can invoke the same collector path. The next independent task can run the P7 V1.6 clean benchmark and full P5/P6 revalidation.
