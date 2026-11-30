# Canonical Orchestrator And Artifact Contract Consolidation

Status: COMPLETE
Task Type: STRUCTURAL_ORCHESTRATION_HARDENING
Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`

## Scope And Evidence

Implemented and structurally verified one future black-box production runner.
This is NOT a live customer acceptance result. No new customer benchmark, V5,
live whole-app generation, or single-system smoke was started.

Authoritative final verification:
`requirement-workflow/runs/canonical-artifact-contract-complete-verification-20260907/verification-result.json`

Deterministic structural fixture and complete graph:
`requirement-workflow/runs/canonical-artifact-contract-verified-structural-fixture-20260907/structural-fixture-result.json`
`requirement-workflow/runs/canonical-artifact-contract-verified-structural-fixture-20260907/production-artifact-graph.json`

The structural fixture uses native intake, semantic/acceptance compilation,
freeze checks, hooks and both prompt materializers. External provider,
runtime/binding-host, acceptance and delivery boundaries are explicitly mocked.
Temporary fixture paths in its trace are historical test coordinates, not an
accepted customer workspace. Separate tests exercise real deterministic archive
creation and extraction with a mocked restored runtime.

## Audit And Implementation

Historical B-series, V1/V2/V3/V4, run-once and stable-track scripts duplicate
preparation, protected-path assembly, prompt setup, runtime/revalidation context
construction and sequencing. V4 S1 depended on an unwritten input-scope document;
S2/S3 depended on an adapter prompt the campaign had never materialized.
Those scripts remain untouched historical evidence.

New entry points:
- `requirement-workflow/blackbox/canonical_runner.py`: public run API/CLI and production capability graph.
- `requirement-workflow/blackbox/artifact_contract.py`: producer registry, graph preflight, lazy artifact store and traces.
- `requirement-workflow/blackbox/canonical_services.py`: native Stage 1-7 execution bridges.
- `requirement-workflow/blackbox/campaign_runner.py`: thin future measurement wrapper.
- `requirement-workflow/blackbox/README.md`: invocation and contract documentation.

The distinct older P1-P8 blueprint orchestrator is not relabeled as a black-box
Stage 1-7 implementation. Future black-box customer and campaign entry points use
the same canonical runner; historical executable scripts are not launcher templates.

There are 30 orchestration-critical artifacts, 27 framework-owned outputs,
3 explicit external roots, and 18 capabilities. Missing/unknown prerequisites,
missing producers, competing producers, external-root conflicts and cycles fail
before producer execution. Native destination compatibility is also checked
before compilation/generation. No post-generation placeholder files are created.

## Ownership And Lifecycle

| Producer | Registered artifact or bundle |
| --- | --- |
| IntakeMaterializer | INPUT_SCOPE from raw requirements/configuration |
| AcceptanceCompiler | ACCEPTANCE, SEMANTIC_RESULT, ASSUMPTIONS |
| HookAssigner | STABLE_HOOK_MANIFEST |
| GenerationPromptCompiler | GENERATION_PROMPT including UI brief/manifest |
| WholeAppGenerator | CUSTOMER_SOURCE and ENGINEERING_RESULT |
| EarlyRepairContext / EarlyCustomerRepair | Early verification context, engineered source and shared-ledger repair receipt |
| InterfaceExtractor | Hashed source/interface evidence, runtime coordinates and initial source snapshot |
| AdapterPromptMaterializer | ADAPTER_AUTHORING_PROMPT from frozen plan/hooks and source evidence |
| BindingAuthor / HostBindingFreezer | Authored module, then host-validated native API/browser/visual/reset manifests |
| RevalidationContextMaterializer | Frozen native revalidation context |
| RealAcceptance | Native Stage 3, clean-state Stage 4, Stage 5 and canonical findings |
| RepairContextMaterializer / BoundedCustomerRepair | Handoff, bounded repair receipt and final acceptance |
| DeliveryContextMaterializer | Final source identity and acceptance/repair context |
| PortableDelivery | Delivery manifest/archive/restore evidence bundle |
| FinalReportMaterializer | Canonical result/report inputs and outcome |

Bundling respects existing native transactions instead of registering every source
file or inventing competing producers. Customer routes and demo-account details
are source-backed interface evidence consumed by the existing binding-author
contract, not generic production rules or a new route/login/navigation DSL.

Consumers call `ArtifactStore.require(id)`. Complete producer output sets are
validated before publication; invalid outputs are FAILED, not READY. Native schema,
freeze, hook, host-binding and source-identity checks remain authoritative. Valid
non-PASS execution receipts can be DEGRADED without being mistaken for acceptance
PASS. Reporting and safe packaging observe failed dependencies explicitly.
Producer execution is single-attempt, with no implicit retry loop.

The trace records producer, prerequisites, observed dependencies, consumers,
authority, status, timestamps and artifact paths/bundle paths. Initial interface
identity remains historical after a legitimate repair; final accepted identity
must match the independently revalidated source.

## Protected Behavior

Native compiled Master Prompt and canonical generation-result validation remain
in use, including the existing file/stdout authority boundary. The binding author
writes only its isolated binding directory. Frozen requirements, assumptions,
plan, prompts and bindings are protected. Native real acceptance and owned runtime
cleanup are reused.

The native two-round Stage-6 ledger is shared across early engineering repair and
later acceptance repair. Repair owner/repairability routing is unchanged. A blocked
repair receipt cannot be hidden by a passing validation receipt. The native
Stage-7 acceptance gate receives that repair receipt explicitly.

Fully verified delivery requires passing final acceptance/repair and exact source
identity. Safe packaging with findings never acquires accepted-source identity or
fully-verified PASS, even if restored engineering succeeds. Native archive,
hygiene, path, asset and source-hash protections are reused; unsafe inputs block
packaging. A PASS delivery receipt must explicitly attest both production and
verification.

No stable-hook redesign, ambiguity blocking rule, domain-specific production
rule, acceptance weakening, repair-budget increase or AI-image path was added.

## Verification

40 focused tests PASS. The final full verification ran 575 tests:
574 PASS, 1 existing opt-in skip.
Final complete verification duration: 281.905 seconds.

| Gate | Tests | Skipped | Result |
| --- | ---: | ---: | --- |
| stage1 | 131 | 0 | PASS |
| stage2 | 220 | 0 | PASS |
| stage3 | 23 | 0 | PASS |
| stage4 | 28 | 0 | PASS |
| stage5 | 14 | 0 | PASS |
| diversity | 8 | 0 | PASS |
| stage6 | 106 | 0 | PASS |
| stage7 | 45 | 1 | PASS |
| maven-test | - | 0 | PASS |
| maven-package | - | 0 | PASS |
| frontend-build | - | 0 | PASS |
| python-syntax | - | 0 | PASS |
| node-syntax | - | 0 | PASS |
| git-diff-check | - | 0 | PASS |
| git-fsck | - | 0 | PASS |

The only skip is the existing live fresh-restore opt-in test. It was not enabled
because this task prohibits a new live benchmark/smoke.

During implementation, an initial new fixture assertion inspected prompt manifest
metadata instead of compiled prompt text; the assertion was corrected. An initial
full run overlapped source edits and correctly tripped the existing framework
immutability guard in `test_nonzero_provider_does_not_pass`. Its evidence remains
in `canonical-artifact-contract-verification-20260907`; subsequent full runs
used unchanged source.

Additional negative probes exposed the new runner's repair-receipt aggregation
gap. It was corrected before completion, with permanent regressions for blocked
repair, invalid PASS delivery receipts and native Stage-7 repair handoff. The
authoritative final suite above includes those tests; earlier successful runs
are superseded rather than relabeled.

## Historical Integrity

Pre-existing dirty-worktree changes were preserved. The full driver also verifies
its historical B/V1/V2 inputs. V3/V4 directory hashes match the hashes captured
before this task's edits, using sorted relative-path bytes followed by file bytes:

| Historical run | Before = After SHA-256 |
| --- | --- |
| completion-first-multi-domain-campaign-v4-20260907T100000Z | 65206c562b1bda410740cf1fabfc0e834fdbddd21f6fd3c22756250acd768390 |
| no-change-multi-domain-stability-campaign-v3-20260907T120000Z | 9d4c6e2a9651b4e426072ddc390b2bcec0c5e0ff73fccc14cd8ee9f69d067147 |

Historical V3 Changed = NO
Historical V4 Changed = NO
New Benchmark Started = NO
V5 Started = NO
Live Single-System Smoke Executed = NO

## Required Result Lines

```text
Canonical Production Runner = YES
Campaign Runner Owns Production Plumbing = NO
Framework-Owned Required Artifacts Depend On Campaign Memory = NO
Production Capability Requires/Produces Contract = YES
Artifact Dependency Graph = YES
Structural Artifact Preflight Before Whole-App Generation = YES
Every Required Framework-Owned Artifact Has Exactly One Producer = YES
External Input Roots Explicitly Declared = YES
Multiple Authoritative Producers Allowed = NO
Orphan Required Artifact Allowed = NO
Required Dependency Cycles Allowed = NO
input-scope.md Ownership = FRAMEWORK
input-scope.md Campaign Manual Materialization Required = NO
Adapter Authoring Prompt Ownership = FRAMEWORK
Adapter Authoring Prompt Campaign Manual Materialization Required = NO
V4 S1 Omission Class Structurally Prevented = YES
V4 S2/S3 Omission Class Structurally Prevented = YES
All Artifact Content Known Before Generation = NO
All Required Artifact Lifecycles Known Before Generation = YES
Post-Generation Artifact Lazy Materialization = YES
Customer Interface Manifest Requires Customer Source = YES
Adapter Prompt Materializes After Customer Interface Is Ready = YES
Consumers Must Know Artifact Producer = NO
Consumers Request Required Artifact Through Canonical Contract = YES
Direct Hidden Filesystem Dependency For Registered Required Artifacts = NO
Pipeline Policy = COMPLETION_FIRST
Stable Hook Architecture Changed = NO
Ambiguity Blocking Reintroduced = NO
Unified Stage 6 Repair Preserved = YES
Stage 6 Maximum Repair Rounds = 2
Acceptance Truth Weakened = NO
AI-Generated Images Allowed = NO
V4 Missing Input-Scope Regression = PASS
V4 Missing Adapter-Prompt Regression = PASS
Unknown Required Artifact Preflight Regression = PASS
Multiple Producer Regression = PASS
Dependency Cycle Regression = PASS
Post-Generation Lazy Materialization Regression = PASS
Invalid Materialization Regression = PASS
Canonical Runner Minimal Invocation Regression = PASS
Campaign Thinness Regression = PASS
Preflight Before Expensive Generation Regression = PASS
```

## Next Action

`RUN_SINGLE_SYSTEM_CANONICAL_RUNNER_E2E_SMOKE`

Recommended only; not executed. A fresh single-system live run should exercise
this canonical path before multi-domain measurement resumes.

CANONICAL ORCHESTRATOR + ARTIFACT CONTRACT CONSOLIDATION COMPLETE
