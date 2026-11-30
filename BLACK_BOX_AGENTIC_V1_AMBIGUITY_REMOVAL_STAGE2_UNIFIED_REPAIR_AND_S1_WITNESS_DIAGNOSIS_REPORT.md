# Ambiguity removal, unified Stage 2 repair, and S1 witness diagnosis

Status: COMPLETE

Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`

This was a bounded framework correction and diagnosis, not a campaign. No V3,
B15, customer generation, historical customer repair, or adapter regeneration ran.
The pre-implementation design is `ambiguity-removal-stage2-repair-and-s1-witness-diagnosis.md`.
Final verification evidence is in
`requirement-workflow/runs/ambiguity-unified-repair-diagnosis-20260907/full-2/`.

## A. Implementation-authorized requirements

The former resolver status, compiler skip, ambiguity blocking flag, quality-gate
clarification branch and active schema status have been removed as stopping
authorities. Production resolver instructions now choose conservative assumptions
for vague, incomplete, contradictory and low-confidence product details. Raw text,
resolved text, decisions, source IDs and hashes remain recorded and frozen together.
Generation receives the frozen interpretation; repair protects it rather than
reinterpreting it. Acceptance and delivery continue to consume frozen identities.

`resolutionMode=HUMAN_REQUIRED` is readable legacy provenance only. It does not
produce a HUMAN_REQUIRED production status or skip compilation. New resolver
instructions require AUTONOMOUS decisions. No new semantic quality referee was
introduced. Invalid provider/schema output and incomplete required observation
coverage still fail technically: an ambiguity note cannot stand in for an omitted
required observation. Frozen acceptance criteria were not weakened.

Audited active paths: requirement_resolution.py, semantic_compiler.py, compiler.py,
quality.py, models.py, freeze.py, generation prompt compilation, generation executor,
repair prompt protection, and the acceptance-plan schema. Historical campaign
scripts are frozen evidence, not mutable production entry points. Legacy canonical
P1/P2/P3 tools outside `blackbox/` retain their older contracts; the active Black-Box
Agentic V1 execution path does not import or execute those requirement-quality gates.

New policy tests cover Chinese dashboard scope, English ordering, workflow defaults,
UI choices and low confidence. They verify recorded decisions, plan freeze/hash,
generation-prompt inclusion and rejection of later interpretation mutation.

## B. One repair loop

Canonical findings now support an explicit boolean `repairable`. Existing customer
owners remain CUSTOMER_CODE/CUSTOMER_UI; eligibility is owner plus repairability,
not discovery stage. Explicit false, ENVIRONMENT, FRAMEWORK, PROVIDER and
ACCEPTANCE_BINDING do not enter repair. Existing owner names remain compatible.

The production generation CLI calls `generation.revalidation.continue_stage2`.
Python callers of `execute_stage2_generation` use that same handoff after a failed
engineering result. It invokes the existing `run_bounded_repair`; no separate
compile/runtime/Stage-2 repair loop was added. Provider/schema failures block before
the repair handoff. Integration requirements are documented in
`requirement-workflow/blackbox/repair/EARLY_HANDOFF.md`.

Early-only findings bind `Stage2Revalidator`, which needs frozen Stage 2 inputs but
not acceptance bindings that cannot yet be authored against a ready application.
It validates the canonical generation result, snapshots source with identity checks,
runs native clean backend packaging, frontend verification, customer tests, local
asset/provenance checks, owned runtime startup, backend/frontend probes, served-asset
checks when applicable, and cleanup. Source/framework/frozen-input mutation fails
closed. Success is engineering readiness, not functional acceptance: the explicit
continuation is FREEZE_BINDINGS_AND_RUN_STAGE3_4_5. Later or mixed-stage findings
retain full RealAcceptanceRevalidator dependencies and Stage 3/4/5 semantics.

The durable host-side `.<workspace-name>-stage6-budget.json` ledger lives outside
the repair agent's writable customer root. A locked, flushed reservation is made
before each repair provider invocation. Early and later entries share a maximum of
two rounds; the ledger is not reset when acceptance starts. Reporting distinguishes
per-call roundsExecuted from systemRepairRoundsUsed, including subsequent blocked
entries. A regression exercises Stage 2 round 1, Stage 4 round 2, then a refused
third invocation. No repair budget was increased.

Five consistent reachable 500 responses now end probing early. Raw response
fingerprints/previews and request context are retained; the repetition key ignores
only a top-level JSON timestamp. Connection failures and 503 retain the bounded
startup wait. This does not globally shorten timeouts. Owned service logs must
associate exception evidence with source-defined stack frames or error loggers
before a failed probe becomes CUSTOMER_CODE + repairable. HTTP status alone never
proves ownership. Unknown ownership and invalid authoritative coordinates block
rather than causing a speculative customer patch.

The new repair fixtures execute real Maven packaging and Spring Boot HTTP 500,
then a deterministic test repair provider, then real rebuild and HTTP verification.
The fixture runtime substitutes an isolated local Java process and served frontend
for Compose; production still uses the existing owned Compose lifecycle. This is
not a claim of a new live customer benchmark or a Codex repair invocation. Existing
runtime ownership/cleanup and later real acceptance regressions also pass.

## C. S1 forensic trace

Original lineage:
`requirement-workflow/runs/no-change-multi-domain-stability-campaign-v2-20260907T040608Z/s1-community-rooms-zh`

Original generated adapter directory:
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/s1-community-rooms-zh/acceptance-adapters`

| Trace item | Original evidence |
| --- | --- |
| Witness check | `12-real-browser-distinct-storage-and-no-body-mutation-wait` |
| Obligation | `SYNTHETIC-HARNESS-ONLY`, source `SYNTHETIC`; no frozen business ACC obligation executed |
| Modality | Real Chromium synthetic readiness; synthetic metadata itself labels BACKEND_API, not frozen business routing |
| Producer | Generated `harness_checks.js:24`, run with Node in host output cwd |
| Consumer | Generated `browser-runtime.js:5` target, then UI.click and UI.mutation |
| Binding | Exact role button, accessible name `保存` |
| Endpoint | Intercepted `http://synthetic.invalid/`; expected POST `/save` returns 204 |
| Expected | Click button, observe 204/no-body response and output `完成` |
| Actual | `Selector absent without independent control witness` before the mutation succeeds |
| Root cause | Generated response is UTF-8 HTML served as `text/html` without charset or meta; Chromium decodes windows-1252 and the accessible name becomes mojibake |
| Ownership | ACCEPTANCE_BINDING: generated synthetic harness fixture, not missing customer functionality |
| Causal dependence on backend 500 | NO; route.fulfill serves the synthetic page without contacting customer backend |

Read-only characterization and the new isolated permanent browser fixture prove
the same body has exact selector count 0 under windows-1252 and count 1 with
`text/html; charset=utf-8`. No selector fallback, acceptance relaxation, historical
fixture correction, or architecture change was used. The synthetic control existed
in markup, but its served accessible name did not match the binding. This does not
prove a real customer business workflow existed: that witness never inspected one.

The executed legacy exact-selector consumer correctly refused to guess. The
current deterministic framework host runner was not the historical executor;
therefore its correctness cannot be inferred from this historical check alone.
Current frozen-binding host runtime regressions pass separately. V2's use of
generated executable harnesses was historical orchestration nonconformance with
FROZEN_BINDINGS + DETERMINISTIC_HOST_RUNTIME, not evidence to redesign that model.
Generated binding/fixture quality and enforcing the existing authoring boundary
remain the identified historical bottleneck.

S1 Primary Failure: customer backend GET `/` returned HTTP 500. Original probe
was `http://127.0.0.1:49438/`; frontend `http://127.0.0.1:49439/` returned 200.
Original runtime verification duration was 1817.935 seconds. Owned logs show
`NoResourceFoundException: No static resource .` through `cn.neighborhood.Errors`.
Customer `customer/backend/src/main/java/cn/neighborhood/Api.java:45` catches
Exception, logs it through Errors.class, and converts it to HTTP 500. This supports
customer ownership of the root-route error handling; it does not establish that
every business API, database or application health function was broken.

S1 Secondary/Dependent Failures: no dependent witness root cause proven. The
synthetic encoding defect is independent. Earlier missing Playwright NODE_PATH was
a separate invocation environment problem; the later original retained harness
result contains 12 PASS and one FAIL. No customer acceptance result is invented.

Original file SHA-256 values retained for direct verification:

| File | SHA-256 |
| --- | --- |
| harness_checks.js | 7af19149fc49e69d27c89cd22ba829d990a5dd366f10c239939e830575185db7 |
| browser-runtime.js | e72ccdeaee8a90275c66f77e656386cc9ed3be70de4971082026f858e380fe7f |
| customer/backend/src/main/java/cn/neighborhood/Api.java | 2d8db6adc45a5ba3ab16aa2e4673650a676298ae8bab3a557c4d4319492eca83 |

## Verification and preservation

Final run `full-2`: PASS, 233.078 seconds, 506 tests run = 505 passed + one existing
skip. All 13 new focused tests also passed individually (3 policy, 9 early-repair,
1 witness encoding). Maven independently passed 26 integration tests and package.

| Suite | Passed | Skipped |
| --- | ---: | ---: |
| Stage 1 | 87 | 0 |
| Stage 2/generation | 219 | 0 |
| Stage 3 | 23 | 0 |
| Stage 4 | 28 | 0 |
| Stage 5 | 14 | 0 |
| UI diversity | 8 | 0 |
| Stage 6 | 82 | 0 |
| Stage 7 | 44 | 1 |

The unchanged skip is `test_live_fresh_restore_runtime_and_reachability`, whose
bounded live smoke is opt-in. A new delivery campaign was not run. The historical
baseline receipt actually contains 493 tests run, including one skip (492 passed),
not 493 passed plus one skip. The final count adds 13 new tests without counting
skips as passes or adding Maven's separate 26 tests into Python regression totals.

Initial focused failures during implementation were fixture accounting errors:
an invalid placeholder prompt hash and a supposedly partial observation carrying
the entire source quote. Fixtures were corrected to obey the technical contracts;
the actual required observation coverage gate remains enforced. Both recorded full
runs passed; full-2 includes the last additional production/fixture edge cases.

Maven test/package, frontend build, Python/Node syntax, git diff --check and
git fsck --full all PASS. Exact commands, cwd, timing and logs are in the final
verification receipt. Historical-before/after digests match for V1, V2, B through
B14 and S1 source/adapters (excluding generated dependency/build/cache directories).
V2 inputs include the untouched S2/S3 requirements. No historical source, adapters,
acceptance or campaign artifacts were edited. Existing unrelated dirty-worktree
changes were preserved, not reverted or counted as edits by this task.

Community reservation specific framework rules = 0
Supply request specific framework rules = 0
Work-order specific framework rules = 0
Chinese specific production rules = 0
New business/workflow DSL = NO

## Required final accounting

```text
Ambiguity Has Production Blocking Authority = NO
Ordinary Ambiguity Can Stop Stage 1 = NO
Ordinary Ambiguity Can Produce HUMAN_REQUIRED = NO
Codex Autonomous Resolution = YES
Assumption Recording = YES
Assumption Freeze = YES
Generation/Acceptance/Repair Share Frozen Assumptions = YES
Repair Eligibility Is Stage-Based = NO
Repair Eligibility Is Owner+Repairability Based = YES
Stage 2 CUSTOMER+REPAIRABLE Can Enter Stage 6 = YES
Stage 2 HTTP 500 Can Enter Stage 6 = YES
Stage 2 Customer Compile Failure Can Enter Stage 6 = YES
Environment Failure Enters Stage 6 = NO
Framework Failure Enters Stage 6 = NO
Unified Stage 6 Repair Budget = 2
Stage 2 Repair Consumes Same Budget = YES
S1 Witness Failure Primary Owner = ACCEPTANCE_BINDING
S1 Witness Failure Root Cause = Missing charset in generated synthetic HTML fixture
S1 Witness Failure Secondary To HTTP 500 = NO
S1 Customer Interface Actually Existed = PARTIAL
S1 Binding Matched Actual Interface = NO
S1 Deterministic Witness Runtime Behaved Correctly = PARTIAL
Witness Framework Architecture Change Required = NO
Acceptance Adapter Model = FROZEN_BINDINGS + DETERMINISTIC_HOST_RUNTIME
Acceptance Criteria Changed = NO
Stage 3 Semantics Changed = NO
Stage 4 Semantics Changed = NO
Stage 5 Semantics Changed = NO
Stage 6 Maximum Repair Rounds = 2
Stage 7 Delivery Contract Changed = NO
Historical V2 Evidence Changed = NO
New Benchmark Started = NO
Ambiguity Non-Blocking Regression = PASS
Assumption Freeze Regression = PASS
Stage 2 HTTP 500 Repair Regression = PASS
Stage 2 Compile Repair Regression = PASS
Environment No-Repair Regression = PASS
Framework No-Repair Regression = PASS
Unified Repair Budget Regression = PASS
S1 Witness Ownership Regression = PASS
Full Regression = PASS
Regression Tests Passed = 505
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

PARTIAL above is deliberate: only a synthetic control was inspected, and the
historical selector consumer was generated rather than the current host runner.
The no-HUMAN_REQUIRED line concerns production stopping authority, not legacy
resolutionMode provenance retained for compatibility.

## Next action

`RUN_NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN_V3`

Recommended only. Not executed. No generic witness framework fix is required by
the proven S1 encoding defect.

AMBIGUITY BLOCKING REMOVAL + STAGE 2 UNIFIED CUSTOMER REPAIR + S1 WITNESS DIAGNOSIS COMPLETE
