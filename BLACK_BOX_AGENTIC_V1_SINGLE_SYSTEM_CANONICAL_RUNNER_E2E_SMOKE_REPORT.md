# Single-System Canonical Runner E2E Smoke

Pipeline Execution = COMPLETE
Quality Result = COMPLETED_WITH_FINDINGS
Smoke Verdict = INCOMPLETE
Primary Failure Owner = ACCEPTANCE_BINDING

## Executive Result

Exactly one fresh Simplified Chinese training-management system ran through the canonical CLI. All 18 registered producers completed; no internal artifact was manually supplied. Structural preflight and automatic post-generation materialization passed. However, dedicated Stage 4/5 were not reached, final acceptance was not 100%, fresh restore failed runtime startup, and the final regression suite had one failure. This is not an end-to-end PASS.

- Run: `single-system-canonical-runner-training-smoke-20260907T125510Z`.
- Evidence: [run directory](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z).
- Canonical result: [canonical-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/canonical-result.json).
- Machine result: [single-system-canonical-runner-e2e-smoke-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/single-system-canonical-runner-e2e-smoke-result.json).
- Native runtime execution: 1842.128 seconds. Wrapper including preflight/checkpoints: 1851.804 seconds.
- One whole-app invocation, model `gpt-6-astra`, 720.102 seconds. No Spark, regeneration, second system, V5, or framework fix.

## External Roots And Freeze

The launcher provided only fresh `requirements.md`, `configuration.json`, `destination.json`, and run identity. Its additional files measure execution; they do not implement production materializers.

33 human-authorized requirements cover employees, trainers, and administrators. Resolution recorded 10 entries and froze the resolved source and assumptions. All 33 source IDs remain accounted for.

Important limitation: the semantic provider invocation returned successfully, but semantic validation rejected omitted required observations in REQ-016. The existing source-trace fallback created 33 BACKEND_API obligations, zero dedicated browser obligations, and zero stable hooks. No frozen artifact was changed to compensate. Source accounting is not proof of correct modality routing.

[Semantic invocation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/stage1/semantic-compilation-invocation.json)
[Coverage matrix](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/stage1/requirement-coverage-matrix.json)
[Frozen plan](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/stage1/black-box-acceptance-plan-v1.json)
[Compiled master prompt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/generation/compiled-generation-prompt.md)

## Structural Proof

The native preflight passed for 30 artifacts, three explicit external roots, and 18 capabilities. Every framework artifact has one registered producer. Missing-producer, duplicate-producer, orphan, dependency-cycle and terminal-reachability checks passed. No placeholder was injected to mark a post-generation artifact READY.

INPUT_SCOPE Producer = IntakeMaterializer
INPUT_SCOPE Materialized Automatically = YES
ADAPTER_AUTHORING_PROMPT Producer = AdapterPromptMaterializer
ADAPTER_AUTHORING_PROMPT Materialized Automatically = YES

[Native preflight and graph](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/structural-preflight.json)
[Native lifecycle trace](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/artifact-readiness-trace.json)
[Measurement lifecycle with Validated](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/artifact-lifecycle-measurement.json)

The projection retains producer, prerequisites, observed dependencies, consumers, state, and materialization timestamp. Validated means contract-valid publication inferred from native READY/DEGRADED; it does not mean acceptance PASS. Native evidence is unchanged.

| Artifact | Producer | Final State | Validated |
| --- | --- | --- | --- |
| RAW_REQUIREMENTS | EXTERNAL | READY | YES |
| CONFIGURATION | EXTERNAL | READY | YES |
| CUSTOMER_DESTINATION | EXTERNAL | READY | YES |
| INPUT_SCOPE | IntakeMaterializer | READY | YES |
| ACCEPTANCE | AcceptanceCompiler | READY | YES |
| SEMANTIC_RESULT | AcceptanceCompiler | READY | YES |
| ASSUMPTIONS | AcceptanceCompiler | READY | YES |
| STABLE_HOOK_MANIFEST | HookAssigner | READY | YES |
| GENERATION_PROMPT | GenerationPromptCompiler | READY | YES |
| CUSTOMER_SOURCE | WholeAppGenerator | READY | YES |
| ENGINEERING_RESULT | WholeAppGenerator | DEGRADED | YES |
| EARLY_REPAIR_CONTEXT | EarlyRepairContext | READY | YES |
| ENGINEERED_SOURCE | EarlyCustomerRepair | READY | YES |
| EARLY_REPAIR_RESULT | EarlyCustomerRepair | READY | YES |
| CUSTOMER_INTERFACE_MANIFEST | InterfaceExtractor | READY | YES |
| RUNTIME_CONFIGURATION | InterfaceExtractor | READY | YES |
| CUSTOMER_SOURCE_SNAPSHOT | InterfaceExtractor | READY | YES |
| ADAPTER_AUTHORING_PROMPT | AdapterPromptMaterializer | READY | YES |
| AUTHORED_BINDINGS | BindingAuthor | READY | YES |
| FROZEN_BINDINGS | HostBindingFreezer | READY | YES |
| REVALIDATION_CONTEXT | RevalidationContextMaterializer | READY | YES |
| ACCEPTANCE_RESULT | RealAcceptance | DEGRADED | YES |
| CANONICAL_FINDINGS | RealAcceptance | READY | YES |
| REPAIR_CONTEXT | RepairContextMaterializer | READY | YES |
| FINAL_ACCEPTANCE | BoundedCustomerRepair | DEGRADED | YES |
| REPAIR_RESULT | BoundedCustomerRepair | DEGRADED | YES |
| DELIVERY_CONTEXT | DeliveryContextMaterializer | READY | YES |
| FINAL_SOURCE_SNAPSHOT | DeliveryContextMaterializer | READY | YES |
| DELIVERY_RESULT | PortableDelivery | DEGRADED | YES |
| FINAL_RESULT | FinalReportMaterializer | DEGRADED | YES |

Requested-name mapping: FROZEN_ACCEPTANCE_PLAN is the ACCEPTANCE bundle; RUNTIME_CONTEXT is RUNTIME_CONFIGURATION. PORTABLE_DELIVERY and RESTORE_EVIDENCE are references/results inside DELIVERY_RESULT. Both were produced with findings, not verified PASS.

## Generation And Engineering

The canonical `generation-result.json` was found at its exact expected customer path and passed schema/identity validation. No recursive result-file lookup or manual prompt bypass was used.

Generated stack: Java 21, Spring Boot 3.5.10, Maven, PostgreSQL via Docker Compose, H2 file database in local mode, native JavaScript/CSS frontend. Chinese interface and demo content are present in source.

Independent backend build, frontend build, and both customer test commands passed: 16 backend tests and 8 frontend tests. The generator's own sandbox-runtime limitations were not accepted as host-runtime evidence.

Initial host runtime failed with:
`Invalid runtime configuration: Cannot bind one source-built backend Compose service.`

The root-level Dockerfile fell outside the verifier's layer-directory matching rule, despite Compose configuration parsing successfully. Native ownership was CUSTOMER_CODE/repairable. This was a runtime-layout compatibility finding, not proof of a Java business-code defect.

Native Stage 6 round 1 moved the unchanged recipe to `backend/Dockerfile` and updated Compose. Only that authorized repair changed customer source. Independent real revalidation then rebuilt, ran tests, started isolated PostgreSQL/backend/frontend containers, and observed HTTP 200 from both frontend and backend. Cleanup passed. Initial failing evidence remains preserved.

[Initial engineering receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/generation/independent-engineering-result.json)
[Native early repair and real revalidation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/repair/early-result.json)

## Demo And Assets

README declares 10 Chinese courses in 3 categories, 7 accounts, 13 sessions and 13 linked enrollments. ACC-029 observed linked active/cancelled, present/absent, completed/incomplete states and scoped users through real APIs. Customer tests exercised file-database restart persistence.

Do not overclaim pristine-bootstrap acceptance: ACC-028 and ACC-030 remained BLOCKED for missing lifecycle evidence capabilities. Restored demo bootstrap was not verified because restore runtime did not start.

No external image assets were declared. The requirements explicitly permit text/icon presentation when images are unnecessary or unavailable. AI-generated images used = 0; external asset acquisition/provenance checks are not applicable, not a fabricated success.

## Acceptance And Repair

Binding authoring and host freeze passed. The interface manifest, runtime configuration, adapter-authoring prompt, frozen bindings, and revalidation context were produced automatically.

Stage 3: 33 planned, 33 executable according to the native manifest, 33 invoked, 18 PASS, 1 FAIL, 14 BLOCKED, 0 unaccounted. “Executed” includes a binding that returned BLOCKED after partial work; it does not mean all predicates were proved. Required acceptance = 18/33 (54.55%), not 100%.

The Stage 3 deterministic binding host also performed real Playwright actions and captured 417 PNG files. Those actions are not a separate clean-state Stage 4 acceptance run. Dedicated Stage 4 = BLOCKED/not executed; Stage 5 = BLOCKED/not executed. Responsive objective Visual QA is unproven.

| Obligation | Result | Native Owner |
| --- | --- | --- |
| ACC-001 | PASS | NONE |
| ACC-002 | PASS | NONE |
| ACC-003 | PASS | NONE |
| ACC-004 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-005 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-006 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-007 | PASS | NONE |
| ACC-008 | FAIL | CUSTOMER_CODE |
| ACC-009 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-010 | PASS | NONE |
| ACC-011 | PASS | NONE |
| ACC-012 | PASS | NONE |
| ACC-013 | PASS | NONE |
| ACC-014 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-015 | PASS | NONE |
| ACC-016 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-017 | PASS | NONE |
| ACC-018 | PASS | NONE |
| ACC-019 | PASS | NONE |
| ACC-020 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-021 | PASS | NONE |
| ACC-022 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-023 | PASS | NONE |
| ACC-024 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-025 | PASS | NONE |
| ACC-026 | PASS | NONE |
| ACC-027 | PASS | NONE |
| ACC-028 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-029 | PASS | NONE |
| ACC-030 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-031 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-032 | BLOCKED | ACCEPTANCE_ADAPTER |
| ACC-033 | BLOCKED | ACCEPTANCE_ADAPTER |

First terminal acceptance blocker: ACC-004, selector target missing without an independent required-control witness, ACCEPTANCE_ADAPTER. This maps to primary report owner ACCEPTANCE_BINDING, not FRAMEWORK_ARTIFACT_CONTRACT.

ACC-008 was the one native CUSTOMER_CODE failure: “Required control is absent from the served UI.” Preserve this as an executed customer finding; do not promote it to a fully diagnosed application root cause. Other blockers include selector availability, fresh-reset/bootstrap capability, README evidence, viewport/Visual QA capability, and asset/source evidence unavailable through the frozen API binding.

The native late repair gate returned BLOCKED with zero additional rounds because nonrepairable adapter findings coexisted with the customer finding. Total repair rounds = 1/2; budget was not exhausted. The remaining customer failure was not repaired. No binding, oracle, budget, or framework change was made to force another round.

[Acceptance receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/validation/initial-result.json)
[Late repair receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/repair/final-result.json)

## Delivery And Restore

A safe source archive was produced with findings. Hygiene, archive audit and README checks allowed packaging. Delivery Fully Verified = NO; acceptedSourceHash = null.

- [Delivery ZIP](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/portable-delivery/single-system-canonical-runner-training-smoke-20260907T125510Z.zip)
- [Delivery receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/delivery/result.json)
- [Restored source](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/restores/single-system-canonical-runner-training-smoke-20260907T125510Z)
- Archive SHA-256: `4e9c8887f992210449103f1fbf7d9982eccd6d7e517de6cedd54c82d5b164d30`
- Packaged/restored functional hash: `77af5e55786864d4ed158533dcdcb9b4ab73bb3b7661c8243f8bd99e18ad4c04`
- Final customer source hash: `601b02a1a584e0a65de29acf04f1228024893ee751b5573f3bc5ff06849aaf6a`

Fresh restore unpacked into its own directory. Restored Maven and frontend builds passed. Docker startup failed because the restore path attempted to bind host port 8080 already held by a pre-existing service:
`Bind for 0.0.0.0:8080 failed: port is already allocated`

This is a secondary environment/restore-isolation limitation, not a missing artifact producer. Backend/frontend restore reachability and restored bootstrap did not pass. No unrelated container was stopped, no port workaround was applied, and no restore rerun occurred. Native restore cleanup passed.

## Inspectable Customer

[Customer workspace](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/single-system-canonical-runner-training-smoke-20260907T125510Z/customer)
[Startup and demo documentation](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/single-system-canonical-runner-training-smoke-20260907T125510Z/customer/README.md)

Documented command, not executed again:
```sh
cd /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/single-system-canonical-runner-training-smoke-20260907T125510Z/customer
cp .env.example .env
docker compose up --build -d
```

Documented defaults: frontend http://localhost:8081; backend http://localhost:8080; health /api/health. These are not currently live smoke URLs. All owned runtimes were cleaned, and the default backend port conflicts with another existing service. README/.env.example support FRONTEND_PORT and BACKEND_PORT overrides for later manual inspection.

Demo password `demo123`: employees `employee1` through `employee4`; trainers `instructor1`, `instructor2`; administrator `admin`. These are fictional local demo credentials.

## Immutability And Cleanup

Framework hash before smoke, after smoke, and after final health:
`b88bab529bc3b8b7a2df35b866efe0d7a824ff5db1ca166ae3410f998ebfe75b`

All 11 recorded framework checkpoints matched. Post-health comparison found zero changed baseline source files. External input hashes and native protected acceptance/binding hashes still match. Monitored historical B/V1/V2 inputs match their before snapshots. Pre-existing dirty framework changes were neither reverted nor edited.

The requested top-level reports are published only after this measured interval; their addition is report output, not a claim that a whole-tree hash including newly added reports remains identical.

Stage 2, binding freeze, acceptance, and restore cleanup receipts passed. No smoke-owned containers/volumes/networks remain from the observed identities. All six pre-existing running container IDs remain running. No Docker prune or unrelated stop occurred; build-image caches may remain.

[Post-health audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/post-health-audit.json)
[Framework checkpoints](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/framework-checkpoints.jsonl)

## Final Regression And Health

The full Stage 1-7 regression suites ran exactly once after the smoke:
575 total = 573 PASS + 1 FAIL + 1 existing opt-in skip.

| Suite | Tests | Status | Skipped |
| --- | ---: | --- | ---: |
| stage1 | 131 | PASS | 0 |
| stage2 | 220 | PASS | 0 |
| stage3 | 23 | PASS | 0 |
| stage4 | 28 | PASS | 0 |
| stage5 | 14 | PASS | 0 |
| diversity | 8 | PASS | 0 |
| stage6 | 106 | PASS | 0 |
| stage7 | 45 | FAIL | 1 |

First failed regression: `test_isolated_python_backend_build_executes`, [assertion](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/tests/test_portable_delivery.py:248). Expected PASS, observed ENVIRONMENT_BLOCKED. The assertion discarded the detailed Python build receipt, so the exact environment cause is not proven. No fix or rerun was performed.

The baseline was 574 PASS/1 skip; this run is not reported green. The verification driver stopped after Stage 7 failed. A measurement-only helper then executed only the unrun requested health commands: Maven test/package, frontend build, Python/Node syntax, git diff --check, git fsck --full. All passed.

[Original regression output](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/final-health/verification-result.json)
[Failed suite log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/final-health/stage7.log)
[Remaining health results](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/final-health/remaining-health-result.json)

## Five Answers

1. Did any framework-owned required artifact depend on smoke/campaign script memory? NO.
2. Did the canonical runner autonomously reach acceptance preparation after generation? YES.
3. Did the run reach real business acceptance? YES, Stage 3 with real API and embedded Playwright evidence; dedicated Stage 4/5 not reached.
4. Did Stage 6 recover a natural finding? YES, one native customer-owned runtime binding failure through real rebuild/revalidation. The later business defect remains.
5. Did the run produce delivery and fresh-restore evidence? YES. Archive produced, restore attempted, restore runtime FAIL.

Minimum structural success = YES. Strong dedicated Stage 3/4 smoke success = NO. Full smoke success = NO. Pipeline completion and quality acceptance remain distinct.

## Next Action

`ANALYZE_GENERATION_OR_REPAIR_QUALITY`

Recommended only because acceptance was reached with an executed customer failure; it is not authorization to resume a campaign or ignore the larger binding/routing blockers, restore port conflict, or failed regression. Analyze the preserved evidence before any separately authorized change. No next action was executed.

## Required Final Lines

```text
Canonical Runner Used = YES
Campaign-Specific Production Plumbing Used = NO
Framework-Owned Required Artifact Manual Creation = 0
Structural Artifact Preflight = PASS
INPUT_SCOPE Auto-Materialized = YES
CUSTOMER_INTERFACE_MANIFEST Auto-Materialized = YES
ADAPTER_AUTHORING_PROMPT Auto-Materialized = YES
Whole-App Generation Reached = YES
Inspectable Customer Artifact = YES
Stage 2 Reached = YES
API Acceptance Reached = YES
Browser Acceptance Reached = NO
Visual QA Reached = NO
Stage 6 Used = YES
Stage 6 Repair Rounds = 1
Delivery Produced = YES
Fresh Restore Executed = YES
Fresh Restore Passed = NO
Acceptance Truth Mutations = 0
Manual Customer Source Edits = 0
Whole-App Regeneration Attempts = 0
Framework Functional Changes During Smoke = 0
Framework Hash Stable = YES
AI-Generated Images Used = 0
Known Required Artifact Missing Producer = NO
Known Required Artifact Required Campaign Memory = NO
Post-Generation Lazy Materialization Worked = YES
V4 Missing Input-Scope Failure Recurrence = NO
V4 Missing Adapter-Prompt Failure Recurrence = NO
Pipeline Execution = COMPLETE
Quality Result = COMPLETED_WITH_FINDINGS
Primary Failure Owner = ACCEPTANCE_BINDING
Final Full Regression = FAIL
Regression Tests Passed = 573
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

SINGLE-SYSTEM CANONICAL RUNNER E2E SMOKE INCOMPLETE

