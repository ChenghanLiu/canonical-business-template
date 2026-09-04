# Stage 6 Real Acceptance Revalidation Closure

1. **Before:** default_revalidator returned constant PASS for build/runtime/Stage 3/4/5 and empty findings without executing validation.
2. **Production default now:** RealAcceptanceRevalidator, bound by run_bounded_repair from frozen context and framework-root inputs. Missing dependencies block before repair. The former default callable now raises instead of returning success.
3. **Rebuild:** YES, using existing Stage-2 backend/frontend/customer-test verifiers on an isolated source copy.
4. **Runtime recreate:** YES, fresh owned Docker Compose project, rebuilt source, force-recreated containers and HTTP readiness.
5. **Full Stage 3:** YES, the existing backend acceptance entry point selects and evaluates every required backend obligation.
6. **Stage 3 to Stage 4 isolation:** YES, the existing reset/check command mechanism executes with current owned runtime URLs and identity.
7. **Full Stage 4:** YES, the existing browser entry point executes the frozen adapter and consumes actual Playwright evidence.
8. **Stage 5:** YES, existing Visual QA; existing diversity evaluator also runs when declared required in frozen context.
9. **Codex result grants PASS:** NO. FIXED is an agent claim; independent results determine remaining findings and post-repair status.
10. **Silent synthetic fallback:** NO.
11. **New regressions:** detected and retained; previously passing gates/obligations are distinguished from newly observed failures.
12. **Budget:** maximum two repair rounds; no third; round two is skipped after full round-one PASS.
13. **Source identity:** original source is unchanged by validation; snapshot input hash equals post-repair source hash, verified again after validation.
14. **Frozen assets:** unchanged before/after repair and validation, including plan, matrix, freeze manifest, adapters, state-reset script, visual rules and context.
15. **Real live repair smoke:** exactly one, executed after focused/full regressions and builds passed.
16. **Live closure:** proven FAIL -> real Codex repair -> independent build/runtime/Stage 3/4/5 -> PASS, in one round.
17. **Framework changes by repair agent:** zero; acceptance changes and manual customer repair edits also zero.
18. **Next:** `RUN_BLACK_BOX_AGENTIC_V1_CLEAN_END_TO_END_BENCHMARK_CUSTOM_PRINT_R4`. Not executed.

Task = REPLACE_STAGE6_SYNTHETIC_REVALIDATOR_WITH_REAL_ACCEPTANCE_REVALIDATION

Task Type = BOUNDED_GENERIC_STAGE6_CLOSED_LOOP_CLOSURE

## Architecture

[RealAcceptanceRevalidator](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:37) is a neutral callable service. It has no import of the repair controller or benchmark code. The smoke's initial validation and Stage-6 post-repair validation use this same service.

Existing benchmark evidence was produced by task-session orchestration; no existing generic function composed all build/runtime/Stage 3/4/5 gates. The bounded addition composes those existing engines rather than adding a second business validator.

[run_bounded_repair](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:339) constructs real revalidation by default when customer findings require repair. The CLI accepts `--revalidation-context` alongside `--framework-root`. Test-only callback injection remains supported. The former default callable cannot return synthetic success.

The existing acceptance-result collector was moved unchanged into [acceptance_findings.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_findings.py:1), then imported by both orchestration and repair. The shared findings.py contract/version/owners were not modified. Native results remain evidence, not a second canonical finding model.

Only small optional runtime-environment parameters were added to Stage 4's existing state-isolation entry point and Stage 5's adapter executor. They receive current technical URLs/identity without rewriting frozen manifests. Selection, obligation validation, page-quality thresholds and business oracles were not replaced.

## Context and Sequence

The frozen context provides paths to the Acceptance Plan, coverage matrix, freeze manifest, backend adapter, browser adapter, state-isolation manifest, visual adapter and visual rules. It also provides technical Compose service/port/readiness coordinates, a bounded timeout and optional existing diversity adapter. It contains no endpoint/response/role/DTO/selector business DSL.

Construction validates freeze identity and adapter obligation coverage. Missing files, missing reset/clean-state commands or invalid freeze hashes block before Codex invocation. The protected context and adapter directories are fingerprinted, including file additions/removals; acceptance assets inside the repair writable root are rejected.

After a successful repair invocation, the service:
1. Verifies frozen assets and current customer/framework identity.
2. Copies source to a fresh validation workspace, excluding existing dependency/build/cache outputs.
3. Runs the existing backend verifier, frontend verifier and customer-test phase.
4. Rejects build-time rewrites of original source inputs.
5. Starts a fresh owned runtime, rebuilds from the snapshot and probes backend/frontend HTTP readiness.
6. Runs full required Stage-3 acceptance.
7. Resets mutable state and verifies the clean state through existing Stage-4 isolation.
8. Runs full required Stage-4 acceptance with real served frontend/backend integration.
9. Runs Visual QA and required diversity checks.
10. Aggregates actual results into canonical findings, verifies identity/immutability, and cleans owned runtime resources in finally.

Customer failures may continue through other reachable gates to detect regressions. Non-customer failures stop the dependent sequence; unreached stages remain BLOCKED, never synthetic PASS. Empty visual evidence is rejected. Required diversity cannot silently pass without comparison inputs.

Node's aligned NOT_PRESENT policy and the Python/Maven build paths are unchanged. Real declared test failures remain canonical customer findings.

## Runtime and Identity

[OwnedAcceptanceRuntime](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_runtime.py:19) is lifecycle infrastructure around the existing Stage-2 bounded command runner. The old one-shot Stage-2 runtime helper tears down before business acceptance and does not independently probe HTTP; it could not host the full sequence. It was left unchanged.

The new lifecycle uses a unique project identity and distinct evidence directory per validation:
- Compose is resolved against the isolated source copy.
- Source build contexts and bind mounts must stay inside that copy.
- Shared external resources and privileged/shared-host runtime configurations fail closed.
- Service images built from source receive run-owned names.
- Containers are force recreated, with renewed anonymous volumes.
- Backend/frontend ports are newly published on loopback, and endpoints are derived from those owned containers.
- Container labels are checked against the current identity before HTTP probing.
- Cleanup targets only that generated project; no global Docker prune is issued.

Standard dependency installation may generate lock/build outputs in the isolated copy. The original repaired source is not edited. The original input identity and the build-output snapshot identity are recorded separately; Stage 3/4 report the latter because they inspect the built copy. Every original input is checked for build-time mutation, and the built snapshot is checked again after acceptance.

Source hashes in the live run:
- Before repair: `94c29fc78dd95ce1619949596f6ced00eeb5f295f153286a3101046e95191718`
- After repair: `e76285679b7a3e2984098c56ce7cdaea032c76b30524e0970993c3dba6b76d4c`
- Revalidated input: `e76285679b7a3e2984098c56ce7cdaea032c76b30524e0970993c3dba6b76d4c`
- Built snapshot, including generated dependency metadata: `c32ad5d105bf4ec4df55876a65807c22a18ee17bf5a453f6ff4ad2b0bd9246e0`

The equality required for the repaired functional input is satisfied. Generated dependency metadata is not presented as a source repair.

## Findings and Budget

Full canonical revalidation findings become the next round's input. Native API interactions, read-back facts, browser actions, screenshots, console/network evidence and actual-result details are preserved.

Finding resolution requires a corresponding independently passing gate/obligation. A prerequisite failure that prevents Stage 3 from running does not falsely resolve the old Stage-3 finding. Newly observed findings are tracked separately from regressions against a known previously passing validation baseline.

The CLI can consume the initial real validation artifact as `--initial-findings`, preserving its full baseline in the repair controller. Callers with only a canonical list retain new-finding accounting without inventing previously passing evidence.

Non-customer failures during revalidation block further customer repair. A repair already executed before an environment failure remains truthfully counted as an invocation; no additional round is spent trying to repair the environment or acceptance adapter.

The existing no-findings route still performs zero repairs. That routing result does not replace upstream initial business validation. Initial and post-repair validation in this smoke both use the same real service.

## Tests and Builds

Focused real-revalidation integration suite: **26 PASS**, 56.022 seconds.

It exercises actual Node builds, customer HTTP processes, Stage-3 adapter execution, Stage-4 Playwright, state reset and Stage-5 evaluation. Only the expensive Docker boundary is replaced by a test-only owned local-process runtime in these focused integrations. Production still defaults to Docker. Specific Docker identity/recreate/cleanup tests inspect actual orchestration calls.

Coverage includes:
- Missing dependencies/default-construction fail closed and preserved zero-repair routing.
- One-round and two-round real convergence; no third round after budget exhaustion.
- Agent FIXED claims that do not match independent validation.
- New visual regression after resolving the original API/browser defect.
- Build, runtime, API, browser and Visual QA failures.
- Broken frozen adapters, validator exceptions and environment blockers.
- Source/acceptance mutation detection.
- Clean mutable state before Playwright, distinct runtime identities and stale-identity rejection.
- Owned cleanup and cleanup-failure blocking.
- Required diversity invocation of the existing evaluator.
- Non-overwriting per-round evidence.
- Existing shared Codex customer-workspace confinement regressions.

Final full suite: **257 tests, 256 passed, 1 skipped, 0 failures, 0 errors**, 99.901 seconds.

| Stage | Tests | Outcome |
| --- | ---: | --- |
| Stage 1 | 16 | PASS |
| Stage 2 | 101 | PASS, including Node policy and canonical handoff |
| Stage 3 | 19 | PASS |
| Stage 4 | 24 | PASS |
| Stage 5 | 20 | PASS |
| Stage 6 | 46 | PASS, including 26 new integration tests |
| Stage 7 | 31 | 30 PASS; one existing opt-in live-delivery skip |

The skipped `test_live_fresh_restore_runtime_and_reachability` is the separate existing Stage-7 live-delivery smoke. It is not the required Stage-6 live smoke, which was executed and passed.

Executed checks:
- backend `mvn test`: PASS, 26 tests.
- backend `mvn package`: PASS, including 26 tests.
- frontend `npm run build`: PASS, vue-tsc/Vite.
- Python syntax: PASS, 45 black-box Python files compiled in memory.
- Node syntax: PASS, three new CJS fixtures plus freshly built frontend bundle.
- Changed Python whitespace: PASS.
- `git diff --check`: PASS.
- `git fsck --full`: PASS.

No production code was changed after these checks and the live run began.

## Single Live Smoke

Run: `stage6-real-revalidation-smoke-20260904T224228Z`

[Live evidence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/stage6-live-real-repair-revalidation-smoke-result.json)  
[Initial validation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/initial-validation.json)  
[Repair result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/repair/bounded-repair-result.json)  
[Independent post-repair result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage6-real-revalidation-smoke-20260904T224228Z/repair/round-1/revalidation/acceptance-revalidation-result.json)

The customer is a small synthetic Node full-stack counter application, separate from R3. Exactly one defect was seeded before initial acceptance: the backend adds two instead of one. Frozen API/browser adapters observe the defect through HTTP and UI reload, yielding two canonical CUSTOMER_CODE findings for the same source defect. No agent was told to self-grade acceptance.

Docker Engine 28.3.3 / Compose v2.39.2 and managed ChatGPT auth were ready. The standard Node container base was available before the smoke. Codex CLI executed once in the normal Stage-6 provider, using its existing workspace-write confinement and exact customer working directory. The CLI's standard temporary scratch directories remain part of that shared sandbox policy; no arbitrary filesystem or extra project write root was added.

Codex changed only `backend/server.cjs`:
```diff
-    state.count += 2;
+    state.count += 1;
```

No manual customer repair edits occurred after seeding. Codex's result said FIXED, but final acceptance came from subsequent independent checks.

| Gate | Initial | After repair |
| --- | --- | --- |
| Build | PASS | PASS |
| Runtime readiness | PASS | PASS |
| Stage 3 API | FAIL: read-back count 2 | PASS: read-back count 1 |
| Stage 4 browser | FAIL: reload shows 2 | PASS: reload shows 1 |
| Stage 5 Visual QA | PASS | PASS |
| Owned cleanup | PASS | PASS |
| Final required acceptance | FAIL | PASS |

Initial runtime: `bb_acceptance_c9b01cb632224ffd9dc4`  
Repaired runtime: `bb_acceptance_d34c27f9b9b0497faebc`

Stage-3 state was reset and independently checked as zero before the repaired browser run. Stage 4 captured screenshot/network/console/UI/read-back files. Stage 5 captured desktop 1440x900, medium 1024x768 and mobile 390x844 screenshots. The mobile screenshot was also inspected after the run. Diversity was not required for this single-system smoke; its required-path integration has separate deterministic coverage.

Round-one timing:
- Codex repair: 15.341 seconds.
- Build: 1.241 seconds.
- Runtime startup/readiness: 2.578 seconds.
- Stage 3: 0.364 seconds.
- State reset/check: 0.571 seconds.
- Stage 4 excluding reset: 1.627 seconds.
- Stage 5: 0.577 seconds.
- Total revalidation including cleanup/hash/evidence work: 18.542 seconds.
- Complete smoke including initial acceptance: 55.651 seconds.

Both original findings resolved independently, zero new regressions remained, and round two did not execute.

The final Docker check found no owned smoke containers. The three unrelated preexisting containers retained the same IDs and remained running. No global prune or unrelated shutdown occurred.

## Scope Audit

Verified workspace: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`. The forbidden legacy repository was not used.

Existing changed files:
- requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py
- requirement-workflow/blackbox/repair/bounded_repair.py
- requirement-workflow/blackbox/repair/tests/test_bounded_repair.py
- requirement-workflow/blackbox/visual_qa/visual_qa.py

New production modules are acceptance_revalidation.py, acceptance_runtime.py and acceptance_findings.py. Other code additions are controlled fixtures, integration tests and the explicit single-attempt smoke runner under repair/tests. This report and the two requested root machine-result artifacts are reporting additions. Run evidence is preserved separately under requirement-workflow/runs.

Direct pre-edit/current comparisons were used because the black-box subtree was already untracked. The shared canonical findings.py contract, Stage-2 boundary including Node/Python/Maven policy, generation prompts, Stage-1 semantics and Stage-7 behavior retain their pre-task hashes.

All 11 R3 run files and all 21 R3 customer source/config/result files remain unchanged, excluding dependency/build/cache outputs. R3 and R4 were not run. No delivery behavior was implemented or live delivery attempted.

Complexity is MEDIUM: one neutral sequence, a technical owned runtime lifecycle and an extracted collector. There is no customer semantic scanner, new business DSL, duplicate acceptance engine or circular dependency from validation back to repair.

Anti-patch-hell audit:
1. Custom Print production rule added: NO.
2. Node-specific repair behavior added: NO.
3. Second finding schema added: NO.
4. Repair-specific API/browser/visual engine added: NO.
5. Acceptance criteria weakened: NO.
6. Codex allowed to grade itself: NO.
7. Unrestricted filesystem write authority reintroduced: NO.

## Boundaries

This proves the actual default repair/revalidation loop on the controlled live customer. It does not claim an unseen business benchmark passes, or that every possible runtime topology is supported. Ownable Docker Compose runtime coordinates and frozen working adapters are required; unsupported shared runtime arrangements block rather than silently passing.

Source builds happen in isolated copies. Validation snapshots and evidence are retained for diagnosis; owned live runtime containers/volumes are removed. Existing customer-test policies and quality thresholds remain intact.

Recommended next action, not executed:

`RUN_BLACK_BOX_AGENTIC_V1_CLEAN_END_TO_END_BENCHMARK_CUSTOM_PRINT_R4`

R3 remains historical evidence. A future benchmark must use a fresh lineage.

## Required Conclusions

```text
Stage 6 Production Revalidator = REAL_ACCEPTANCE_REVALIDATION
Stage 6 Default Synthetic PASS Revalidator = REMOVED
Synthetic PASS Fallback Allowed = NO
Repair Result Alone Grants PASS = NO
Post-Repair Build Verification Required = YES
Post-Repair Runtime Restart/Recreate Required = YES
Post-Repair Stage 3 Revalidation Required = YES
Post-Repair Stage 4 Revalidation Required = YES
Post-Repair Stage 5 Revalidation Required = YES
Stage 3→Stage 4 State Isolation Preserved During Repair Revalidation = YES
Stale Pre-Repair Runtime May Be Reused As Validation Target = NO
Revalidated Source Hash Must Equal Post-Repair Source Hash = YES
Frozen Acceptance Plan Reused After Repair = YES
Frozen Backend Acceptance Adapter Reused After Repair = YES
Frozen Browser Acceptance Adapter Reused After Repair = YES
Frozen Visual QA Rules Reused After Repair = YES
Repair Agent May Modify Acceptance Truth = NO
Real Revalidation Produces Canonical Findings = YES
Round 2 Uses Fresh Round-1 Revalidation Evidence = YES
New Regressions Become Remaining Findings = YES
Resolved Status Depends On Independent Revalidation = YES
Maximum Repair Rounds = 2
Third Repair Round Allowed = NO
Round 2 Skipped After Round-1 Full PASS = YES
Repair Budget Exhaustion Truthfully Reported = YES
Customer Failure During Revalidation Can Route To Next Repair Round = YES
Framework Failure During Revalidation Consumes Customer Repair Round = NO
Environment Failure During Revalidation Consumes Customer Repair Round = NO
Acceptance Adapter Failure During Revalidation Consumes Customer Repair Round = NO
Repair Agent Writable Root = Exact Customer Workspace
Repair Agent Arbitrary Filesystem Write Authority = NO
Framework Mutation By Repair Agent Allowed = NO
Acceptance Mutation By Repair Agent Allowed = NO
Duplicate Repair-Specific API Validator Added = NO
Duplicate Repair-Specific Browser Validator Added = NO
Duplicate Repair-Specific Visual QA Engine Added = NO
Second Canonical Finding Model Added = NO
Business Runtime DSL Added = NO
Customer Source Semantic Scanner Added = NO
Domain-Specific Production Rules Added = 0
Stage 6 Focused Real-Revalidation Tests = 26/PASS
One-Round Real Convergence Test = PASS
Two-Round Real Convergence Test = PASS
Repair Budget Exhaustion Test = PASS
Repair Regression Detection Test = PASS
Build Regression Test = PASS
Runtime Regression Test = PASS
Stage 3 Failure Test = PASS
Stage 4 Failure Test = PASS
Stage 5 Failure Test = PASS
Full Stage 1–7 Regression = PASS
Maven Tests/Package = PASS
Frontend Build = PASS
Python Syntax Validation = PASS
git diff --check = PASS
git fsck --full = PASS
Live Stage 6 Repair Smoke Executed = YES
Initial Live Acceptance = FAIL
Initial Customer-Owned Findings = 2
Live Repair Rounds Executed = 1
Customer Source Changed By Codex = YES
Post-Repair Build = PASS
Post-Repair Runtime = PASS
Post-Repair Stage 3 = PASS
Post-Repair Stage 4 = PASS
Post-Repair Stage 5 = PASS
Final Live Acceptance = PASS
Framework Changes By Repair Agent = 0
Acceptance Truth Changes By Repair Agent = 0
Manual Customer Source Edits = 0
Stage 6 Generic Framework Complexity = MEDIUM
Real Revalidation Reuses Existing Validators = YES
Open-Ended Customer Semantic Modeling Introduced = NO
Closed Loop Depends On Synthetic PASS = NO
```

STAGE 6 REAL ACCEPTANCE REVALIDATION CLOSURE COMPLETE
