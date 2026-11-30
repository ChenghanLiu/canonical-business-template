# Bounded Behavior-First Acceptance Redesign

Status = COMPLETE
Implemented Architecture Direction = OPTION_B_BOUNDED_BEHAVIOR_FIRST_ACCEPTANCE_REDESIGN
New Customer Benchmark Started = NO

## Scope And Decision

Implemented the Option B decision from the unchanged [architecture review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/BLACK_BOX_AGENTIC_V1_ACCEPTANCE_ARCHITECTURE_RELIABILITY_REVIEW.md) and [machine decision](/Users/liuchenghan/Developer/canonical-business-template-blackbox/acceptance-architecture-reliability-review-result.json). This is a bounded acceptance-subsystem implementation, not a new customer benchmark or a rewrite of generation and delivery.

The repository already contained unrelated changes when this task began. This report attributes only the acceptance changes, regression updates, documentation and new verification artifacts made in this task. No existing work was reverted.

## Implemented Flow

Frozen requirement and predicate -> frozen technical binding -> actual host execution -> normalized scoped receipt -> one deterministic functional judgment -> dependency-based continuation -> bounded customer repair -> existing truthful delivery/restore.

### Receipt And Judgment

[case_receipt.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/case_receipt.py:13) defines the versioned functional judgment contract. The fixed host records source/plan/binding identity, owned runtime/scope, unique observations, principal/session associations, assertion correlations, typed evidence claims and secondary diagnostics. Session association uses host-generated identifiers, not credentials.

Execution and judgment are separate. An executed case can be UNVERIFIED; it is not falsely described as an unexecuted customer failure. The existing exported BLOCKED status is a compatibility projection of UNVERIFIED. Invalid receipt identity cannot become a customer repair oracle.

[execute_binding](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runtime.py:193) invokes the shared judge exactly once. Stage 3 and Stage 4 verify the sealed handoff and aggregate it. The old wrapper completeness call followed by an invalid-PASS rewrite and another completeness call is removed for native bindings.

The host still executes frozen assertions and records counterexamples. That observation responsibility is distinct from interpreting evidence requirements. Stage 5's objective visual evaluator remains independent; it is not a substitute functional judge.

### Authorization And Preservation

[host authorization](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runner.cjs:247) associates an explicitly observed authenticated subject/role with the intended actor, session and target operation. Technical login keys can map explicitly to frozen semantic actor labels in the binding; there is no role-name alias table or language parser.

ALLOW requires successful target execution plus its frozen assertion. DENY requires the intended principal, target 401/403, a no-disclosure assertion and before/after protected-state observations for mutations. Unrelated 401/403/500 responses cannot substitute. Logout denial deliberately reuses the revoked session rather than logging in again.

Browser authorization uses a real browser context associated with that session and requires new UI observations/assertions. Session headers are limited to owned origins. The fixture executes a real served UI request to its backend and checks the observed result.

[preserve](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runner.cjs:274) compares actual before/after state around an observed operation. Restart/no-duplication does not require an error response. Non-authorization rejection is a separate claim correlated to the actual rejected operation. The existing typed UNAUTHORIZED_ACTION obligation cannot borrow an ALLOW or unrelated preservation claim.

Readback/side-effect assertions must correlate to their own observations. A new unrelated request inside a callback cannot satisfy the target proof merely because the callback contains an assertion.

### Evidence Composition And Compatibility

Only declared current-instance lifecycle producers can import nested case observations. Source/plan/binding and runtime/scope identities are checked. Imported HTTP retains unique observation IDs and is counted once, without a redundant fetch. Arbitrary nested HTTP/document JSON is not treated as a trusted receipt.

The existing evidence resolver and Docker ownership implementation remain intact. Reset receipts retain the frozen plan identity at the state-isolation boundary.

Version-1 command fixtures/result readers remain a compatibility path, not the authoring target for new native bindings. Their automatic HTTP-error authorization/negative shortcuts were removed too. Historical reports were not rerun, rewritten or retroactively upgraded to the new proof contract.

## Independent Continuation

[RealAcceptanceRevalidator](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:118) checks actual source/freeze/runtime prerequisites. It no longer uses finding ownership to veto later capabilities.

- A local API adapter/evidence failure or validator exception leaves every API obligation accounted for and still allows real reset/browser/visual execution.
- Browser workflows require verified clean state. Failed reset leaves those workflows BLOCKED.
- Visual inspection can use a new owned deployment after an unsafe/failed business reset. The prior deployment is cleaned up first. The browser result is not promoted.
- Corrupted source/frozen evidence, failed owned cleanup or unavailable runtime still blocks dependent work.
- Source, frozen-artifact and runtime cleanup checks remain in the real validation path.

## Findings And Repair

[finding collection](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_findings.py:16) groups shared producer/dependency causes while preserving affected obligation IDs and complete per-obligation accounting. It does not collapse the required denominator.

Host readiness is limited by the binding contract to navigation, actor context and technical witnesses. Customer counterexamples observed there enter canonical HOST_READINESS findings, not a competing business acceptance score. A prior host finding is resolved only by executing the same frozen callback on current source, not by unrelated Stage 3/4/5 PASS.

Secondary capture diagnostics do not overwrite a customer assertion FAIL. A completed browser case without required screenshots remains EXECUTED/UNVERIFIED.

[repair routing](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:117) sends only independently repairable CUSTOMER findings to repair while preserving other findings. Mixed owners no longer impose a global veto. Missing real revalidation or untrustworthy source/frozen evidence still prevents repair. The durable shared maximum remains two rounds, with actual file changes, rebuild, reset and acceptance revalidation.

## Composition Evidence

New primary coverage is in [test_behavior_first.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/test_behavior_first.py): 25 cases using real local HTTP and Playwright, plus controlled negative inputs and fixture-owned processes.

| Required scenario | Evidence |
| --- | --- |
| Positive role action and scoped read | Authenticated identity, real target response, exact permitted result set, sealed judgment |
| Forbidden mutation | Actual denial, no-disclosure assertion and independent unchanged-state reads |
| Forbidden mutation with side effects | Real state change after 403 remains CUSTOMER FAIL |
| Wrong-role login | Observed identity mismatch fails before target execution |
| Unrelated error/success | Missing principal or unrelated 401/500/target-callback assertion remains UNVERIFIED |
| Nested bootstrap HTTP | One actual read imported once despite repeated consumption |
| Stale/cross-binding/source/runtime evidence | Identity and handoff rejection; existing retained-handle lifecycle regressions also pass |
| Deployment before/after | Existing real A/B deployment and bootstrap tests now traverse the normalized native path |
| Restart preservation | Actual HTTP server restart, changed endpoint/scope, edited state retained, no duplicate seed or error-shaped proof |
| Assertion failure plus capture fault | Real Stage 4 browser assertion remains FAIL after controlled screenshot failure; final targeted recheck PASS |
| API uncertainty/framework exception | Native receipt/finding and complete accounting followed by real independent Stage 4/5 execution |
| Failed reset | Workflow remains BLOCKED; visual runs on another fresh owned runtime |
| Mixed-owner repair | Customer source change followed by real builds/API/browser revalidation; unrelated visual adapter issue stays BLOCKED |
| Host finding lifecycle | Same callback remains OPEN despite unrelated visual PASS, then resolves after real customer repair/revalidation |
| Delivery/restore with findings | Existing real archive/extraction and source-identity tests preserve WITH_FINDINGS rather than inventing acceptance PASS; real Java/asset restore suite also passes |

Controlled bad receipts and fault injection are negative test inputs, not invented customer acceptance evidence. No new real-customer success is claimed.

## Verification

Final complete run: [verification-3/verification-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/behavior-first-acceptance-redesign-20260908/verification-3/verification-result.json).

| Suite | Passed | Skipped | Result |
| --- | ---: | ---: | --- |
| stage1 | 131 | 0 | PASS |
| stage2 | 220 | 0 | PASS |
| stage3 | 24 | 0 | PASS |
| stage4 | 28 | 0 | PASS |
| stage5 | 14 | 0 | PASS |
| diversity | 8 | 0 | PASS |
| stage6 | 176 | 0 | PASS |
| stage7 | 56 | 1 | PASS |

Total = 657 PASS, 1 existing opt-in skip (658 tests run).
Baseline = 631 PASS, 1 skip. New regression cases = 26.

- Maven test: PASS, 26 tests, zero failures/errors/skips.
- Maven package: PASS.
- Frontend production build: PASS.
- Python AST and Node syntax checks: PASS.
- git diff --check: PASS.
- git fsck --full: PASS.
- Final targeted real Stage 4 assertion-plus-capture-failure recheck: PASS.

Maven emits non-blocking native-access/dynamic-agent warnings from installed dependencies. No dependency upgrade was required.

The one skip remains the existing opt-in live Docker restore smoke. The suite still runs real fixture HTTP/browser execution, real Java/Maven bootstrap/local-asset restore verification and safe archive restoration. This is not a new live customer benchmark or a new live Docker ownership proof.

### Verification History

The earlier receipts remain available rather than being overwritten:

1. [Initial verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/behavior-first-acceptance-redesign-20260908/verification-result.json): one retired regression expectation still required a mixed-owner global repair veto. The fixture was updated to the requested independent repair policy.
2. [Second verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/behavior-first-acceptance-redesign-20260908/verification-2/verification-result.json): two subcases of one legacy rejection fixture relied on an automatic HTTP 409 negative marker. That fixture now explicitly references its intended rejected operation. No status-code shortcut was restored.
3. [Final full verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/behavior-first-acceptance-redesign-20260908/verification-3/verification-result.json): every required suite/build/health gate PASS.

## Simplicity Review

| Question | Finding |
| --- | --- |
| Did native functional judging authorities decrease? | YES. API/browser use one shared judge, then read-only sealed aggregation. |
| Did duplicated verdict rewriting decrease? | YES. The wrapper's invalid-PASS rewrite plus second completeness pass is removed. |
| Did owner-driven scheduling disappear? | YES. Remaining owner checks classify final findings/status; they do not veto independent capabilities. |
| Did special-case tables increase? | NO. No ACC, endpoint, domain, language or historical-run conditional was added. |
| Are responsibilities clear? | Host executes/records; judge checks scoped proof; consumers aggregate; revalidator schedules dependencies; router selects customer repair. |
| Does a new domain need framework acceptance code changes? | NO. Technical mappings and business assertions remain in frozen bindings. |
| Was a new workflow DSL added? | NO. Existing ordinary JS callbacks use a small host proof API and a versioned evidence receipt. |

Architecture complexity = MEDIUM. Runtime/source/scope provenance and security proof are inherently nontrivial, but native policy is consolidated rather than distributed across competing checks.

Patch-hell risk = LOW. There is one new receipt/judgment module, no domain patch registry, no alternate workflow engine, and no new orchestration/delivery architecture. Legacy compatibility is explicitly separate from new authoring.

## Preservation

[Historical evidence verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/behavior-first-acceptance-redesign-20260908/preservation-result.json) reports identical before/after fingerprints for 12,546 historical run/root-report files:

`14a794946df21eae8ebf4c035a26add3ffbcf92ca67381e8acf3cf06052fb245`

The reviewed historical customer still hashes to its recorded source identity:

`faa10cb2879001e219a256ecc8f4aee4e395200c6eb78d44b204d5faaf8d59ac`

No historical customer source, frozen binding, requirements artifact, Acceptance Plan or verdict was edited. No customer benchmark, generation, delivery campaign or historical acceptance rerun was started.

Requirements intake/resolution/freeze, generation, canonical artifacts/orchestration, Docker ownership, stable hooks, portable delivery and fresh restore were not rewritten by this task. Existing unrelated dirty-worktree changes remain untouched.

Frozen bindings still own business predicates and technical mappings. The deterministic judge validates observed proof/correlation; it does not infer business truth from prose or certify every possible generated oracle. A fresh canonical reliability benchmark remains the appropriate next measurement.

## Required Final Lines

```text
Implemented Architecture Direction = OPTION_B_BOUNDED_BEHAVIOR_FIRST_ACCEPTANCE_REDESIGN
Normalized Case Receipt = YES
Execution/Judgment State Separated = YES
Duplicate Completeness/Verdict Authorities Reduced = YES
Blanket Owner-Driven Stage Gates Removed = YES
Independent Acceptance Scheduling = YES
Positive Authorization Generic Proof Path = YES
Negative Authorization Still Requires Correct Denial + No Forbidden Effects = YES
Preservation/Unchanged-State Uses Rejection-Shaped Evidence = NO
Trusted Nested/Scoped HTTP Supported = YES
Stale/Cross-Runtime Evidence Rejected = YES
Synthetic Evidence Used = NO
Local Stage 3 Evidence Issue Can Block Independent Stage 4 = NO
Local Stage 4 Finding Can Block Independent Visual Reach = NO unless true prerequisite
Scheduling Uses Actual Dependencies = YES
Completion-First Policy Preserved = YES
Mixed Nonrepairable Findings Globally Veto Customer Repair = NO
Acceptance/Framework Findings Consume Customer Repair Budget = NO
Stage 6 Maximum Repair Rounds = 2
Real Revalidation Preserved = YES
ACC-Specific Rules Added = 0
Domain-Specific Acceptance Rules Added = 0
Language-Specific Acceptance Rules Added = 0
Patch-Case Table Added = NO
New Workflow DSL Added = NO
Acceptance Architecture Complexity After Redesign = MEDIUM
Patch-Hell Risk After Redesign = LOW
Requirements Traceability Preserved = YES
Assumption Freeze Preserved = YES
Stable Hooks Preserved = YES
Canonical Orchestrator Preserved = YES
Portable Delivery/Fresh Restore Preserved = YES
Acceptance Truth Changed = NO
Historical Customer/Binding Evidence Changed = NO
New Customer Benchmark Started = NO
Producer→Receipt→Judgment→Continuation Regression = PASS
Positive Authorization Regression = PASS
Forbidden Mutation Regression = PASS
Scoped Read Regression = PASS
Nested HTTP Regression = PASS
Preservation Regression = PASS
Independent Stage 4 Continuation Regression = PASS
Independent Visual Continuation Regression = PASS
Mixed-Owner Repair Regression = PASS
Host Finding Lifecycle Regression = PASS
Full Regression = PASS
Regression Tests Passed = 657
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

## Next Action

`RUN_SINGLE_SYSTEM_CANONICAL_RELIABILITY_E2E`

Recommended only; not executed.

BOUNDED BEHAVIOR-FIRST ACCEPTANCE REDESIGN COMPLETE

