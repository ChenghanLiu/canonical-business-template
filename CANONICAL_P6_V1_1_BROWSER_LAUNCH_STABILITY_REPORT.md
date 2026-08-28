# Canonical P6 V1.1 Browser Launch Stability Report

P6 Version = 1.1
Blocked Run = pet-clinic-orchestrated-p7-v1.7-acceptance
Original Browser Collector Failures = 6
Original Browser Failure = DevToolsActivePort was not created
Original Timeout Stage = browserLaunch
Root Cause Identified = YES
P6 Validation Semantics Changed = NO
P7 V1.7 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Required Multi-Page Samples = 6
Successful Multi-Page Samples = 6
Failed Multi-Page Samples = 0
Browser Launch Failures After Fix = 0
Owned Orphan Automation Chrome Processes After Test = 0
Full P6 Read-Only Status After Fix = REPAIR_REQUIRED
Full P6 Browser Evidence Pages After Fix = 6
Full P7 Acceptance Restarted From P1 = NO

## Diagnosis

The original blocked P6 evidence at `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.7-acceptance/p6-browser-launch-stability-diagnosis/original-blocked-p6-round-0/browser-evidence.blocked.json` recorded zero captured pages and six collector failures. Each failure was `BROWSER_UNAVAILABLE`, with `notes` set to `DevToolsActivePort was not created` and `timeoutStage` set to `browserLaunch`.

Direct launch reproduction showed that the system Google Chrome app bundle stayed alive but did not expose a usable CDP endpoint for the P6 collector. The old CDP fallback depended on `--remote-debugging-port=0` plus the `DevToolsActivePort` file, so the collector failed before any page evidence could be captured.

## Fix Implemented

The P6 V1.1 collector in `requirement-workflow/visual-validator/visual_qa_agent.py` now keeps the same validation semantics while hardening browser runtime lifecycle:

- discovers `P6_CHROME_BINARY` / `CHROME_BINARY` first, then Playwright cached Chrome for Testing / headless shell, then system Chrome fallbacks;
- reserves an explicit localhost debugging port per sample;
- waits for `http://127.0.0.1:<port>/json/version`, with `DevToolsActivePort` as fallback compatibility;
- uses a unique temporary user-data directory per BrowserSample;
- terminates only the owned automation Chrome process and removes the owned temporary profile after shutdown;
- records launch diagnostics including executable, port, PID, readiness strategy, profile path, and timing.

## Evidence

The diagnosis artifact at `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.7-acceptance/p6-browser-launch-stability-diagnosis/browser-launch-stability-diagnosis.json` records:

- `requestedSampleCount`: 6
- `successfulSampleCount`: 6
- `failedSampleCount`: 0
- `browserLaunchFailures`: 0
- `remoteDebuggingStrategy`: explicit free `127.0.0.1` port, `/json/version` readiness, `DevToolsActivePort` fallback
- `chromeExecutable`: `/Users/liuchenghan/Library/Caches/ms-playwright/chromium-1234/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing`
- all six attempts used `devToolsReadyStrategy=jsonVersion`
- all six attempts removed the temporary profile and left `ownedAutomationProcessesAfterSample=0`

The resumed orchestrator collected fresh full P6 browser evidence in rounds 0, 1, and 2. Each resumed P6 browser evidence file contains six pages, zero `collectorFailures`, six full-fidelity samples, and `devToolsReadyStrategy=jsonVersion`.

## Validation

Commands run from `/Users/liuchenghan/Desktop/canonical-business-template`:

- `python3 -m py_compile requirement-workflow/visual-validator/visual_qa_agent.py` passed
- `python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py` passed: 36 tests
- `python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py` passed: 29 tests
- `python3 -m unittest requirement-workflow/orchestrator/tests/test_workflow_orchestrator.py` passed: 14 tests

## Resume Outcome

The existing blocked run was resumed with `--resume`. P1, P2, P3, P4, and P5 round 0 were reused from checkpoints. P6 was re-executed and no longer blocked on browser launch. P7 V1.7 ran two repair rounds, both returned `PARTIAL`, and the orchestrated workflow ended `REPAIR_REQUIRED` because the repair budget was exhausted before visual convergence.

Remaining P6 findings after resume:

- `ACCESSIBLE_NAME|/account|AccountCenterView.vue|ACCOUNT_PET_UPLOAD_INPUT`
- `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_SEARCH_TEXT_INPUT`
- `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_FILTER_SELECT_INPUT`

These are customer repair convergence findings, not browser-launch environment blockers.
