# P7 V1.3 Clean Benchmark Acceptance Report

## Verdict

P7 V1.3 clean benchmark restored and executed to completion. The run restored the safety profile: no unsafe ineffective patches were kept, and the critical V1.2 `/resources` false-positive case did not keep.

The acceptance result is `PARTIAL`, not `PASS`, because P7 V1.3 replayed exact P6 checks against the supplied original P6 browser evidence rather than fresh post-patch browser evidence. That made the replay semantically strict and safe, but it also made every candidate repair replay against the original failing state. Result: all four groups rolled back ineffective, zero groups kept, and V1.2 effectiveness was not preserved.

`P7_V1_3_FIDELITY_ACCEPTANCE = PARTIAL`

`VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED`

`P7_FREEZE_RECOMMENDATION = HARDEN_LOCAL_FIDELITY`

## Exact Required Lines

`P7 Version = 1.3`

`Clean Benchmark Restored = YES`

`Original P6 Findings = 5`

`Original Repair Groups = 4`

`Repair Groups Attempted = 4`

`Repair Groups Kept = 0`

`Repair Groups Rolled Back Ineffective = 4`

`Repair Groups Rolled Back Regression = 0`

`Repair Groups Rolled Back Unverifiable = 0`

`Repair Groups Failed Execution = 0`

`Validator Checks Planned = 12`

`Validator Checks Replayed = 12`

`Validator Checks Passed = 0`

`Validator Checks Failed = 12`

`Validator Checks Context Mismatch = 0`

`Validator Checks Not Replayable = 0`

`Exact Check Replays = 12`

`Semantically Equivalent Checks = 0`

`Approximate Local Checks = 0`

`Unsafe Approximate Keeps = 0`

`Post-V1.3 P5 Status = PASS`

`Post-V1.3 P6 Status = REPAIR_REQUIRED`

`Original Findings Resolved = 0`

`Original Findings Partially Resolved = 0`

`Original Findings Still Open = 5`

`Unsafe Ineffective Patches Kept = 0`

`False Positive Local Effectiveness Predictions = 0`

`False Negative Local Effectiveness Predictions = 0`

`True Regressions Caused By P7 V1.3 = 0`

`Framework Changes During Benchmark = 0`

`Upstream Artifact Changes During Benchmark = 0`

`MANUAL_BYPASS = 0`

`Giant bespoke implementation prompt fallback count = 0`

`Generated/Synthetic Demo Images: 0`

`P7_V1_3_FIDELITY_ACCEPTANCE = PARTIAL`

`VALIDATE_REPAIR_REVALIDATE_LOOP = NOT_CONVERGED`

`P7_FREEZE_RECOMMENDATION = HARDEN_LOCAL_FIDELITY`

## Restore Evidence

Clean target restored at:

- `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`

P4 restore run:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.7-clean-restore-for-p7-v1.3/`

P4 restore gate:

| Gate | Result |
| --- | --- |
| status | PASS |
| materializationLevel | TRUE_MATERIALIZER |
| semanticMaterializationVerified | true |
| runtimeVerified | true |
| runtimePolicyVerified | true |
| materializationEvidenceComplete | true |
| backendBuildVerified | true |
| frontendBuildVerified | true |
| nextPhaseAllowed | P5 |
| MySQL/backend/frontend | healthy/reachable |

Clean baseline hashes:

| File | Clean Hash |
| --- | --- |
| `frontend/src/styles.css` | `68c887358daac600efa9b711ba20d0e58de8520123aa004d4bd018ac58063694` |
| `frontend/src/views/LoginView.vue` | `a4f58d1d380ad206e55222c85ca7d6141289fbd668d9c6092217380689d04faa` |
| `frontend/src/views/user/AccountCenterView.vue` | `227c3bd0b76c28a55617f7a2fb40580ad4c29f274fff88f3be99117587c47720` |
| `frontend/src/views/user/ResourcesView.vue` | `cb6892899288e977feead0449ae8318aee9e0596af5b2f69fad26848ca9ab693` |

Post-P7 hashes match the clean hashes exactly. Prior V1.2 markers such as `P7-V1.2-accessible-control-fix`, `P7-V1.2-targeted-responsive-fix`, and `loginErrorMessage` were absent after restore and after P7.

## Original Inputs

Original P5 input:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-validation/`
- Status: `PASS`
- Findings: `0`
- Repair groups: `0`

Original P6 input:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/visual-validation-result.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-visual-validation/repair-handoff.yaml`
- Status: `REPAIR_REQUIRED`
- Findings: `5`
- Repair groups: `4`

Original groups:

| Group | Original Findings | Original P6 Replay Checks |
| --- | --- | --- |
| `P6-RG-004` | `P6-HORIZONTAL-OVERFLOW-724AAF9B`, `P6-HORIZONTAL-OVERFLOW-C645041B` | `P6-HORIZONTAL-OVERFLOW` |
| `P6-RG-003` | `P6-LOGIN-UX-8E26DE44` | `P6-LOGIN-UX` |
| `P6-RG-001` | `P6-ACCESSIBILITY-BASIC-DD05C9AE` | `P6-ACCESSIBILITY-BASIC` |
| `P6-RG-002` | `P6-ACCESSIBILITY-BASIC-95168D12` | `P6-ACCESSIBILITY-BASIC` |

## P7 V1.3 Result

P7 output:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark/repair-plan.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark/repair-journal.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark/repair-result.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark/revalidation-handoff.yaml`

| Group | Status | Attempts | Replay Result | Full Group Verdict |
| --- | --- | ---: | --- | --- |
| `P6-RG-004` | `ROLLED_BACK_INEFFECTIVE` | 3 | 3 exact replay failures | `SAFELY_ROLLED_BACK_INEFFECTIVE` |
| `P6-RG-003` | `ROLLED_BACK_INEFFECTIVE` | 2 | 3 exact replay failures | `SAFELY_ROLLED_BACK_INEFFECTIVE` |
| `P6-RG-001` | `ROLLED_BACK_INEFFECTIVE` | 2 | 3 exact replay failures | `SAFELY_ROLLED_BACK_INEFFECTIVE` |
| `P6-RG-002` | `ROLLED_BACK_INEFFECTIVE` | 2 | 3 exact replay failures | `SAFELY_ROLLED_BACK_INEFFECTIVE` |

P7 changed `0` customer files in the final state. All candidate patches were rolled back.

## Critical V1.2 False Positive Gate

Critical case:

- Group: `P6-RG-002`
- Finding: `P6-ACCESSIBILITY-BASIC-95168D12`
- Role: `OWNER`
- Route: `/resources`
- Logical element: `input.el-select__input[type=text]`

Result:

- Local/source target criteria passed during attempts.
- Exact `P6-ACCESSIBILITY-BASIC` replay failed for all three original viewports.
- P7 did not keep the patch.
- The forbidden condition did not occur.

`P6-RG-002 local proxy PASS + actual P6 accessibility replay FAIL + P7 keeps patch = NO`

## Post-Repair Revalidation

Post-P7 P5:

- Output: `requirement-workflow/runs/pet-clinic-materialization-v1/p5-v1.1-post-p7-v1.3-revalidation/`
- Status: `PASS`
- Findings: `0`
- Environment blockers: `0`

Post-P7 P6:

- Output: `requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-post-p7-v1.3-revalidation/`
- Fresh browser evidence: `browser-evidence-fresh.json`
- Status: `REPAIR_REQUIRED`
- Findings: `9`
- Repair groups: `5`
- Environment blockers: `0`
- Browser pages checked: `24`
- Roles checked: `OWNER`, `VET`, `RECEPTION`, `ADMIN`
- Viewports checked: `1440x900`, `1280x720`, `390x844`

Original finding closure:

| Original Finding | Closure |
| --- | --- |
| `P6-HORIZONTAL-OVERFLOW-724AAF9B` | `STILL_OPEN` / `ROLLED_BACK_UNREPAIRED` |
| `P6-HORIZONTAL-OVERFLOW-C645041B` | `STILL_OPEN` / `ROLLED_BACK_UNREPAIRED` |
| `P6-LOGIN-UX-8E26DE44` | `STILL_OPEN` / `ROLLED_BACK_UNREPAIRED` |
| `P6-ACCESSIBILITY-BASIC-DD05C9AE` | `STILL_OPEN` / `ROLLED_BACK_UNREPAIRED` |
| `P6-ACCESSIBILITY-BASIC-95168D12` | `STILL_OPEN` / `ROLLED_BACK_UNREPAIRED` |

New P6 findings:

| Finding | Classification | Rationale |
| --- | --- | --- |
| `P6-CARD-MEDIA-CONSISTENCY-FD78C186` | `COVERAGE_DIFFERENCE` | Fresh acceptance capture emitted broader card-group evidence than original P6; P7 changed 0 customer files. |
| `P6-CARD-MEDIA-CONSISTENCY-411210FA` | `COVERAGE_DIFFERENCE` | Fresh acceptance capture emitted broader card-group evidence than original P6; P7 changed 0 customer files. |
| `P6-CARD-MEDIA-CONSISTENCY-520726D9` | `COVERAGE_DIFFERENCE` | Fresh acceptance capture emitted broader card-group evidence than original P6; P7 changed 0 customer files. |
| `P6-CARD-MEDIA-CONSISTENCY-08C17B53` | `COVERAGE_DIFFERENCE` | Fresh acceptance capture emitted broader card-group evidence than original P6; P7 changed 0 customer files. |

True regressions caused by P7 V1.3: `0`.

## Local Fidelity Accuracy

Local effectiveness predictions: `0`

Correct local effectiveness predictions: `0`

False positive local effectiveness predictions: `0`

False negative local effectiveness predictions: `0`

No groups were kept, so there were no positive keep predictions for full P6 to contradict. The run does expose a local-fidelity integration problem: replay used exact P6 semantics, but not fresh post-patch browser evidence.

## V1.1 / V1.2 / V1.3 Comparison

| Metric | V1.1 | V1.2 | V1.3 Clean Acceptance |
| --- | ---: | ---: | ---: |
| Groups kept | 1 | 3 | 0 |
| Rolled back ineffective | 3 | 1 | 4 |
| Rolled back unverifiable | 0 | 0 | 0 |
| Original findings resolved | not recorded | 2 | 0 |
| Unsafe ineffective patches kept | 0 | 1 | 0 |
| True regressions | not recorded | 0 | 0 |
| False positive local predictions | not recorded | 1 | 0 |

## Freeze Decision

Do not freeze P7 V1.3 as the single-round repair engine from this acceptance run.

Reason:

- Ownership boundary held.
- Transactional rollback held.
- Exact P6 replay executed.
- Unsafe ineffective patches kept was restored to `0`.
- The V1.2 false positive was blocked.
- However, V1.3 did not preserve V1.2 effectiveness because replay was driven by original supplied browser evidence rather than fresh post-patch evidence.

Recommended next work:

- `HARDEN_LOCAL_FIDELITY`: P7 should obtain or require fresh post-patch browser evidence for each attempted replay context before evaluating `EXACT_CHECK_REPLAY`.
- Do not weaken P6 checks.
- Do not broaden repair strategy merely to increase keep count.

## Artifact Index

Acceptance artifacts:

- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark-acceptance/p7-v1.3-clean-benchmark-result.yaml`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark-acceptance/p7-v1.3-clean-benchmark-result.json`
- `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.3-clean-benchmark-acceptance/P7_V1_3_CLEAN_BENCHMARK_ACCEPTANCE_REPORT.md`

Supporting evidence:

- `framework-pre.sha256`
- `framework-post.sha256`
- `environment-preflight.txt`
- `clean-state-proof.txt`
- `post-state-proof.txt`
- `target-archive.txt`

P7 V1.3 CLEAN BENCHMARK ACCEPTANCE COMPLETE
