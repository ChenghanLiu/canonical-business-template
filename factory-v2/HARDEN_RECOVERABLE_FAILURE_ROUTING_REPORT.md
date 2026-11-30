# Recoverable Failure Routing V1

Status = PASS (framework implementation and provider-free verification only)
Real Provider Calls = 0
Real Customer Generations = 0

## Historical Failure

Inspected `runs/tea-culture-visual-first-20261015T050942Z-AA911CF3-216F-427D-9A01-AD4A09A5CCC4/result.json`, Builder receipts and generated frontend.

- Attempt 1: stream disconnect, receipt FAIL despite exit0. It is not accepted as completion.
- Attempt 2: receipt PASS. Then `CodexBuilder.build()` called `check_ui_floor()` and raised `ValueError` before the runner's existing bounded repair loop. Repair rounds0; builds/API/browser acceptance never started.
- The source has substantial Vue pages and actual global CSS rules for native buttons, inputs/selects/textareas and tables. The validator only recognizes attributes on the element, not global CSS selectors. Thus its flags are not proof that these controls were visually unstyled. This finding does not certify every UI control as correct.
- The historical `TeaCharts.vue` TypeScript issue is a separate customer compilation defect; no historical build result was manufactured and no old source was repaired in this task.

## Minimal Change

- Move the UI Floor invocation out of the Builder completion method into normal build/readiness acceptance. Provider invocation, completion checks, source anchors and reference validation still occur before repair eligibility.
- Known UI Floor diagnostics become the existing `SourceFailure` payload under `uiFloor`, with file/line messages and a persisted `ui-floor.json`. Unknown parser/input failures stop normally.
- Reuse the existing Functional Fixer and its existing failure prompt/evidence handling; UI failures select both suites, just like source build/startup/architecture failures. Recheck UI Floor, architecture, builds/readiness and required smoke/completeness gates after repair. Only all mandatory gates passing can produce PASS.
- Existing TypeScript/Java compiler and current Surefire assertion routing already worked. Add only narrow source-located Vite build diagnostics and prioritize recognized memory/disk/I/O/network errors over compiler-looking text. Unknown build/tooling failures, timeouts and abnormal exits remain fatal.
- Preserve targeted API/browser confirmation, remaining tests, final full smoke and test-identity protection. No separate agent, workflow engine, state machine, retry budget or UI repair loop. Maximum shared Functional Fixer rounds remains2.
- Fixer instructions explicitly preserve screenshot-derived design and required technology when correcting UI/build diagnostics.

UI Floor rules are unchanged. No global-selector whitelist, cascade analysis, rendering inference or heuristic CSS subsystem was added. This deliberately retains conservative false positives rather than weakening acceptance.

## Changed Files

- `factory/codex_agents.py`: remove premature UI acceptance call only.
- `factory/runner.py`: normal acceptance/repair routing and narrow build diagnostics.
- `prompts/fixer.md`: actionable diagnostics/design/technology preservation clarification.
- `tests/test_recoverable_routing.py`:10 provider-free routing/diagnostic cases.
- `tests/test_build_repair.py`: actual frontend build-to-Fixer-to-full-validation control-flow test.
- `tests/test_existing_source.py`: retain exact traversal scope while allowing the newly required scan of the isolated copied frontend.
- `RECOVERABLE_FAILURE_ROUTING.md`: behavior and limitations.
- This report and run-local verification receipts/logs.

## Verification

- New routing suite:10/10 PASS. Final existing-source/routing/build group:42/42 PASS. Cross-module Fixer/UI/Builder/Runner/Provider/Visual-First/Functional Floor/security group:186/186 PASS.
- Full Factory V2 regression:458 tests,0 failures/errors,1 skip,211.498s. The optional real MySQL integration requires an explicit environment opt-in; it was not run and is not reported PASS.
- Initial full gate found one fixture assumption: it permitted only an original-input `rglob`, rejecting the legitimate new copied-frontend scan. Corrected only those exact allowed paths; unrelated traversal remains prohibited. Initial failed receipts remain intact. Final full suite rerun passed.
- Standard skeleton gate: Maven offline test/package PASS; frontend build/typecheck PASS; starter UI PASS; Compose config PASS; diff-check PASS. These ran against the final production routing code; only the test fixture/docs changed afterward.
- Python AST syntax:51 files PASS. Touched-file whitespace, `git diff --check` and `git fsck --full`:PASS. Existing dirty worktree changes were not reverted.
- Runtime/Provider failures and invalid source integrity never reach Fixer in executable tests. Persistent customer failures stop after two rounds; failed final acceptance prevents PASS; success requires rebuilt/revalidated gates. Existing10-image native handoff/Visual-First and existing-source tests pass unchanged in behavior.
- No real Provider invocation, customer generation, benchmark or customer Docker runtime was started.

Authoritative final receipt: `validation/recoverable-failure-routing-20261015/final-verification.json`. The earlier `summary.json` intentionally retains the first failed test gate; do not confuse it with the successful final full rerun. Raw passing/failing logs are preserved together.

## Preservation And Limitations

No edits to UI Floor/Architecture Fidelity/Functional Floor/authorization rules, Provider/HTTPS/receipt code, Builder prompt, initial image mechanism, Factory V1, root template, requirements, reference images or historical customers. Latest tea customer136 source files match their previous Windows-task hashes. Completed charging/tendering customers and historical runs were not edited. The previously reported Windows ZIP is absent at its original path, so its current hash cannot be verified; this task did not write or delete delivery archives.

Failure classification is intentionally conservative, not an exhaustive infrastructure detector or universal compiler parser. Global CSS may still trigger native-control UI Floor findings; the bounded Fixer can correct explicit control attributes without replacing the design or changing validators. No real customer repair effectiveness or real Windows behavior was tested here.

Recommended next benchmark (not executed): one fresh tea-culture Visual-First Builder benchmark with the existing requirements/screenshots, existing model/transport and maximum two Functional Fixer rounds. Inspect both successful acceptance and any routed diagnostics; do not resume or overwrite the historical failed run.

STOP.
