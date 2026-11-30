# Acceptance Adapter Architecture Simplification

Status: COMPLETE. Date: 2026-09-06. Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`.

Scope of the architecture claims below: **the new authoring model**. Historical adapters and semantically valid command-mode fixtures remain unchanged. This was a framework implementation and fixture-verification task, not B15, customer generation, or a new customer benchmark.

## Summary

1. **Historical drivers:** B9 logout/session cascade and selector mismatch; B10 host/sandbox confusion; B11 transition replay and endpoint drift; B12 omitted side-effect serialization; B13 reset context and failure ownership.
2. **Previously generated:** clients/cookies, observer lifetime, HTTP traces, browser launch/capture, native evidence envelopes, runtime discovery/restart wrappers, bootstrap transport, harnesses and command manifests.
3. **Now deterministic:** nine responsibility groups listed below, executed by one fixed host runner and its authoritative Python runtime boundary.
4. **Still customer-specific:** obligation-to-function bindings, endpoints, request/response mappings, accounts/login meaning, exact selectors, setup/actions and expected business observations. These remain ordinary callbacks, not a new business IR.
5. **Session lifecycle:** fresh callback state per case, private case-local authenticated clients, invalidation on logout, and a fresh authorized observer for every readback. The explicit `afterLogout` capability tests revoked credentials only for negative assertions.
6. **Runtime context:** the live owner provides validation workspace, identity and current backend/frontend URLs. Bindings cannot override the transport origin or run inferred Docker orchestration through the SDK.
7. **Readback/side effects:** an action's declared observations execute immediately in order and are recorded by the runner. Native Stage 3/4 consumers validate the result before handoff. Required undeclared evidence BLOCKS; it cannot PASS. Observation values are snapshotted before callback mutation.
8. **Reset:** endpoint reset uses the same HTTP runtime; native script reset executes in the authoritative validation workspace with owned identity/Compose/URLs. Only customer-local script bindings are accepted. Customer failure reaches repair, while browser/visual execution remains gated.
9. **Restart:** bindings request a service-layer restart. `OwnedAcceptanceRuntime` validates ownership, restarts only its service, reacquires both endpoints and performs real readiness probes. A native Docker fixture proves stable URLs and persisted readback after restart.
10. **Host validation:** `freeze_bindings` performs pure structure checks, then fixed host Playwright validation, then writes hashed manifests. Pure inspection does not require Playwright. Authoring-sandbox browser launch is not a prerequisite. Missing host dependencies remain ENVIRONMENT blockers.
11. **Logged-out reuse:** ordinary bindings receive no session handles. Authorized observation cannot accidentally reuse a revoked session. Deliberate negative testing remains possible without exposing lifetime management.
12. **Evidence omission:** no generated native-result constructor is used. Declared completed side effects are automatically serialized. Missing required observations or callbacks without assertions cannot yield PASS.
13. **Path inference:** the new SDK exposes authoritative context snapshots and narrow lifecycle requests, not filesystem/process/Docker capabilities. Node VM is capability minimization, not a claimed malicious-code security sandbox.
14. **Sandbox restrictions:** cannot invalidate an otherwise valid artifact merely because Chromium could not launch in authoring. Actual host unavailability still truthfully blocks execution.
15. **Measured reduction:** equivalent permanent counter fixture: **3 executable files / 89 physical lines to 1 file / 25 lines**. The dedicated deterministic runtime adds **649 lines**. This is not a measured whole-customer generation reduction.
16. **Semantics:** frozen requirements, assumptions, plan, routing and denominator are unchanged. Executed customer violations FAIL; malformed bindings and missing valid execution BLOCK. Stage 3 independence, real Stage 4, objective Stage 5, two-round real Stage 6 and Stage 7 contracts remain intact.
17. **Final verification:** **486 regression PASS + 1 existing skip**, including 31 new focused tests. Maven test/package each pass 26 tests. Frontend build, Python/Node syntax, whitespace and repository integrity pass.
18. **Next phase:** `NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN`. Not executed.

## Design And Inventory

The [design artifact](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/acceptance-adapter-simplification-design.md) was created before production edits. It classifies API/browser programs, visual collectors, reset/runtime helpers, bootstrap checkers, harnesses, serializers, manifests and revalidation context into MUST_REMAIN_CUSTOMER_SPECIFIC, SHOULD_MOVE_TO_DETERMINISTIC_FRAMEWORK, ALREADY_FRAMEWORK_OWNED and REDUNDANT / DUPLICATED.

The inventory used the authoritative stabilization retrospective, Stage 2 resilience report, native executors, permanent counter fixture and retained B13 adapter artifacts. The [baseline](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/baseline.json) records exact paths, hashes and line counts. B13 contains 11 executable adapter/helper files totaling 691 physical lines. Several are densely formatted; physical LOC is descriptive, not a proxy for semantic difficulty. B13 was neither migrated nor rerun. Its 691 lines are **not** the denominator for the 25-line fixture comparison.

```text
Before: generated programs own transport/lifecycle/serialization
  -> generated harnesses/bridges -> native evidence consumers

After: one frozen customer callback module
  -> fixed host runner, isolated contexts and captured observations
  -> authoritative runtime for reset/restart
  -> existing native Stage 3/4/5 consumers and accounting
  -> same RealAcceptanceRevalidator for initial and Stage 6 execution
```

The primary handoff is documented in [ACCEPTANCE_BINDINGS.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ACCEPTANCE_BINDINGS.md). It creates fixed stage manifests from existing obligation IDs, rejects overwriting prior manifests, and binds host readiness to module and Acceptance Plan hashes. No additional model, dynamic harness generator, route/navigation/login DSL, business transition graph or concurrency layer was introduced.

## Responsibilities And Contracts

Nine moved responsibility groups:

1. Case, authentication and authorized-observer lifetime.
2. HTTP execution and immutable transport observations.
3. Ordered once-only action execution and completed-step state.
4. Readback, side-effect and canonical evidence construction.
5. Host browser lifecycle and exact selector operations.
6. Screenshots, network, console and objective geometry collection.
7. Owned restart, endpoint refresh and readiness verification.
8. Authoritative reset execution and failure-owner propagation.
9. Host validation and deterministic manifest/freeze construction.

Generated functions may still contain incorrect business mappings or assertions. The framework does not infer business truth from customer source. An independent exact required-control witness distinguishes a wrong implementation selector from a genuinely absent control. Explicit fallbacks are permitted; fuzzy discovery is not. Once-only action keys prevent replay of the same declared step, not every possible incorrectly authored business transition.

### Measured Contract Sites

Counting scope: independently authored **generic implementation sites in the equivalent fixture**, not the number of business obligations or every schema in the repository.

| Generic contract site | Before generated | After generated |
| --- | ---: | ---: |
| HTTP transport implementations | 2 | 0 |
| Native evidence producers | 2 | 0 |
| Browser launch implementation | 1 | 0 |
| Reset execution wrapper | 1 | 0 |
| Technical command-manifest authoring sites | 4 | 0 |
| Total independently authored generic sites | 10 | 0 |

After migration these five responsibility families each have a fixed framework owner; they are not ten customer-editable sites per generated system. Four technical manifests still exist, but one fixed factory constructs them. The existing native consumer contracts are retained, not counted as removed. One bounded sequential lifecycle request/response protocol is added between Node execution and the Python owner. Customer executable binding modules fall from three to one; their business assertions remain editable only before freeze.

This is not a claim that total repository LOC decreased. The two new deterministic runtime modules total 649 lines, excluding existing native consumers and `OwnedAcceptanceRuntime`. The reduction is in repeated generated degrees of freedom: no exposed session handle to reuse, no generated serializer to omit fields, no generated browser launcher to run in the wrong sandbox, no generated Docker/path discovery, and no independently authored command-manifest wiring. Permanent runtime tests replace regenerated mechanical harnesses. Legacy command mode remains narrowly for valid existing contracts and historical preservation, not as the new authoring target.

## Production Changes

Only these production/documentation files changed in this task:

| File under `requirement-workflow/blackbox` | Classification and change |
| --- | --- |
| `adapter_runtime.py` (new) | Deterministic execution boundary, binding manifest validation/freeze, authoritative runtime context, lifecycle dispatch, native evidence round-trip |
| `adapter_runner.cjs` (new) | Session lifecycle, fixed HTTP/browser execution, ordered actions, snapshots, evidence construction, objective visual collection |
| `acceptance_runtime.py` | Owned restart and refreshed reachable endpoints |
| `acceptance_revalidation.py` | Same live execution context supplied to initial and repair Stage 3/4/5; binding reset support; owner propagation |
| `backend_acceptance/backend_acceptance.py` | Binding-mode dispatch while preserving native API validation and legacy command mode |
| `browser_acceptance/browser_acceptance.py` | Binding-mode browser/reset dispatch and native ownership handoff |
| `visual_qa/visual_qa.py` | Fixed collector dispatch; truthful blocked/customer collection findings and consistent counts; objective rules retained |
| `ACCEPTANCE_BINDINGS.md` (new) | Authoring, freeze, SDK, boundaries, compatibility and limitations |

Permanent coverage and the equivalent fixture are in [test_binding_runtime.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/test_binding_runtime.py), [binding_fixture.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/binding_fixture.py), and [counter-bindings.cjs](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/fixtures/counter-bindings.cjs). The original permanent API/browser/reset fixtures were retained unchanged. Stage 1/compiler/resolver/actor rules, Stage 2 asset/provider/demo/image policy, repair budget and delivery format were not modified.

## Verification

The [final focused receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/focused-final-3/verification-result.json) is **31/31 PASS**. It covers every requested family: logout/fresh observer; cross-case authentication and module-state isolation; authoritative context; restart and refreshed real HTTP; automatic readback/side effects and read-only absence; customer versus adapter/framework ownership; customer reset failure reaching real repair while gating browser/visual; absent versus wrongly bound selectors; host validation without authoring-browser dependency; ordered state advancement/no replay; native serialization; frozen binding mutation; and the shared real revalidation path.

Additional tests prove normal scrolling is not clipping, actual ancestor clipping fails, broken browser images fail, self-reported PASS is ignored, timeout is bounded, request/readback mutation cannot rewrite captured evidence, missing host dependencies preserve ENVIRONMENT ownership, and visual collection failures have consistent counts. Three newly added edge tests first failed against the new implementation and then passed after narrow fixes; details are in the [boundary review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/review-edge-cases.md).

The [final full receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/full-final/verification-result.json) contains all 15 required gates, PASS in 212.217 seconds:

| Suite | Tests passed | Skipped |
| --- | ---: | ---: |
| Stage 1 | 83 | 0 |
| Generation/provider/assets | 205 | 0 |
| Stage 3 | 23 | 0 |
| Stage 4 | 28 | 0 |
| Stage 5 | 14 | 0 |
| Diversity | 8 | 0 |
| Stage 6 including new binding tests | 81 | 0 |
| Stage 7/delivery/fresh restore | 44 | 1 |
| Total | 486 | 1 |

The existing skip is the opt-in Stage 7 live smoke, not a newly skipped regression. Focused tests are included in the 486 total, not counted twice. Maven test and package each pass 26 tests; frontend production build, Python/Node syntax, `git diff --check`, and `git fsck --full` all pass.

### Retained Live Fixture Evidence

The [native Docker restart proof](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/native-restart-proof/result.json) executes the fixed binding runtime against actual owned containers: write state, request backend restart, reacquire/probe URLs, read persisted state, and clean up. Both URLs remained stable. Absence of fixture-owned containers, networks and volumes was verified by the exact project label. No global prune or unrelated container stop occurred.

The [retained equivalent-fixture proof](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/retained-equivalence-proof/result.json) performs actual builds, served API/Playwright acceptance, reset, screenshots/network/console capture and objective Visual QA. Initial customer-behavior fixture failures become PASS after **one controlled fixture repair and real rebuild/revalidation**, with frozen bindings and source identity verified. No model or customer-generation invocation occurred. Only framework test fixtures were created/repaired, not real benchmark customer source. Stage 7 preservation is established by the full unchanged delivery/restore suites, not claimed as a newly delivered customer benchmark.

## Preservation

The [preservation audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/adapter-simplification-20260906T095508Z/preservation-audit.json) compares 2,348 baseline files, including 1,617 historical files. Only the five listed pre-existing framework files changed. New runtime/documentation/test files are explicitly listed above. Historical A8/B/B2-B14 evidence, retained B13 adapters, prior reports, requirements, assumptions and frozen acceptance artifacts remain unchanged. The baseline is not a new exhaustive hash attestation of every external customer workspace; no real customer workspace was edited or rerun.

B9/B10/B11/B12/B13 Specific Production Rules = 0

Sports Reservation Specific Production Rules = 0

Chinese Specific Acceptance Runtime Rules = 0

New Business Workflow DSL = NO

No B15, fresh benchmark, Spark invocation, AI-generated image, delivery-format change or repair-budget increase occurred.

## Required Final Lines

```text
Acceptance Adapter Model = FROZEN_BINDINGS + DETERMINISTIC_HOST_RUNTIME
Customer-Specific Acceptance Bindings Remain Generated = YES
Generic Session Lifecycle Is Generated = NO
Generic Runtime Lifecycle Is Generated = NO
Generic Evidence Serialization Is Generated = NO
Generic Browser Execution Is Generated = NO
Generic Restart/Port Logic Is Generated = NO
Generic Validation Workspace Discovery Is Generated = NO
Logged-Out Session Reuse Structurally Prevented = YES
Runtime URL Drift Handled By Framework = YES
Missing Side-Effect Evidence From Adapter Serialization Structurally Prevented = YES
Browser Sandbox Launch Failure Can Invalidate Valid Binding = NO
Reset Uses Authoritative Validation Workspace = YES
Failure Ownership Propagates Through Deterministic Runtime = YES
Generated Executable Adapter Files Before = 3
Generated Executable Adapter Files After = 1
Generated Executable Adapter LOC Before = 89
Generated Executable Adapter LOC After = 25
Generic Responsibilities Moved To Framework = 9
New Business DSL Added = NO
New Domain-Specific Acceptance Logic Added = 0
New Chinese-Specific Acceptance Logic Added = 0
Immutable Acceptance Preserved = YES
Independent Stage 3 Preserved = YES
Real Playwright Stage 4 Preserved = YES
Objective Visual QA Preserved = YES
Stage 6 Repair Budget = 2
Synthetic Revalidation = NO
Portable Delivery/Fresh Restore Preserved = YES
Session Isolation Regression = PASS
Case Isolation Regression = PASS
Runtime Context Regression = PASS
Restart Regression = PASS
Side-Effect Evidence Regression = PASS
Read-Only Evidence Regression = PASS
Failure Ownership Regression = PASS
Reset Customer Failure Regression = PASS
Selector Customer Failure Regression = PASS
Selector Adapter Failure Regression = PASS
Host Browser Boundary Regression = PASS
State Advancement Regression = PASS
Evidence Serialization Regression = PASS
Real Revalidation Regression = PASS
Full Regression = PASS
Regression Tests Passed = 486
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

Recommended next phase: `NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN`. Not executed.

ACCEPTANCE ADAPTER ARCHITECTURE SIMPLIFICATION COMPLETE
