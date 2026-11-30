# Acceptance Evidence Modality And Stage Routing Contract Fix

Task: FIX_ACCEPTANCE_EVIDENCE_MODALITY_AND_STAGE_ROUTING_CONTRACT
Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`
Verdict: COMPLETE

## Top Summary

1. **Stage 1 defect:** `evidence_for` initialized every executable obligation with `BACKEND_API`. It also inferred browser evidence from actor/action vocabulary, attached persistence to generic state wording, and replaced atomic expected results with generic business-success/rejection text. Consequently UI presentation obligations could freeze with an impossible API proof requirement.
2. **Stage 3 defect:** its selection set included `PERSISTENCE`, `AUTHORIZATION`, and `NEGATIVE_BEHAVIOR`, so strength/quality requirements could independently select backend acceptance without explicit API modality.
3. **Authority now:** the frozen `acceptanceObligations[].evidenceRequirements` field. Its modality tokens route stages; its strength tokens only govern evidence validation.
4. **Unconditional BACKEND_API still assigned?** NO. A positive recognized backend-observable predicate is required.
5. **Strength markers route Stage 3?** NO. They cannot substitute for `BACKEND_API`.
6. **Pure backend:** explicit backend modality selects Stage 3 only; authorization, persistence/read-back and negative-case validators remain in force.
7. **Browser:** explicit browser modality selects Stage 4. A user action through the served UI can retain persistence/read-back requirements without inventing a separate API acceptance obligation.
8. **Visual:** `BROWSER + VISUAL` keeps each required rendered fact in Stage 4 accounting and derives applicability for the existing Stage 5 objective gate. Stage 5 is not redesigned as a business-obligation executor.
9. **Composite cross-layer requirements:** HYBRID. Independently stated backend/UI predicates split into atomic obligations with the same source requirement provenance; rendered visual facts retain supported browser/visual multi-modality.
10. **Unknown observation:** a required unresolved clause creates a blocking clarification. Invalid/missing/strength-only/unknown evidence contracts fail closed; there is no backend or browser fallback.
11. **Same frozen contract in Stages 3/4/5?** YES. Shared structural validation and modality selection do not inspect natural-language semantics.
12. **Same contract in Stage 6?** YES. Real initial and post-repair validation use the same selectors and frozen plan path, verified in the controlled real-browser revalidation test.
13. **API adapter weakened?** NO. Existing HTTP/auth/read-back/negative-proof checks remain, with an added wrong-modality refusal.
14. **Acceptance scope weakened?** NO. Required source requirements remain accounted; partial compound compilation blocks freeze. Visual requirements remain required in Stage 4 and Stage 5.
15. **Domain-specific rules added?** NO. No customer/ID/ceramics rules or responsive/mobile/navigation keyword exclusions; no new DSL or finding model.
16. **A2 changed or resumed?** NO. Historical run, customer and adapter hashes match the before-fix baseline; A2 reports and generation/provider protected hashes match.
17. **Next action:** `RUN_BLACK_BOX_AGENTIC_V1_JAVA_SPRING_BOOT_STABLE_TRACK_BENCHMARK_A3`. Recommended only, not executed.

## Implementation Evidence

- [Frozen vocabulary and deterministic selection](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/evidence.py:11) separate the three existing modalities from the three existing evidence-strength tokens. Stage selection validates every executable contract, rejects duplicates and unknown tokens, and requires an actual modality. Required VISUAL contracts also require BROWSER to retain per-obligation accountability.
- [Pre-freeze observation predicates and atomic splitting](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/observability.py:25) recognize explicit business, UI-interaction and rendered-geometry predicates. Actor names alone do not create browser obligations. UI invocation and unresolved mixed-layer results are distinguished. Business interval conflicts do not become layout evidence merely because they mention overlap.
- [Stage 1 producer](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:174) no longer starts from a backend default. Unknown predicates create clarification records. [Atomic expected result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:253) preserves the full atomic source behavior rather than substituting generic business-state success.
- [Pre-freeze quality gate](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/quality.py:30) rejects unsupported observation predicates, unsplit independently stated clauses, wrong modality assignments and expected-result observation-boundary mismatches. Existing ambiguity, provenance, source coverage, negative and persistence requirements remain.
- [Stage 3 selection](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70) and [Stage 4 selection](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py:127) share the same frozen selector. Result validators explicitly refuse obligations outside their modality rather than accepting fabricated proof.
- [Stage 5 applicability](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:37) derives the existing `responsiveRequired` input from required VISUAL obligations. A legacy visual-rules file can assert only an identical boolean; contradictory/non-boolean/unknown inputs fail. It is not an override or compatibility fallback.
- [Stage 5 runner](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py:227) requires the plan before running the adapter, supplies its canonical path, and records plan hash, required visual obligation IDs, derived applicability and Stage 4 accounting ownership.
- [Shared revalidation path](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:83) checks the same visual contract before execution and passes the same frozen plan into Stage 5 for initial and repair-time validation. There are no separate repair-time routing rules.
- [Schema documentation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/schemas/black-box-acceptance-plan-v1.schema.yaml:32) records the authority and modality/strength distinction without introducing a second routing field. Coverage and summary copies remain derived, not alternative routing inputs.

## Atomicity And Accounting

Synthetic composite: "Unauthorized users cannot approve requests and must not see approval controls."

The compiler emits two required obligations, one backend authorization fact and one browser control-visibility fact. Both link to the same original requirement. Its source accounting is 1/1; executable obligation accounting is 2/2 across the two stages. Neither stage is asked to prove the other's fact.

A required visual fact has both browser and visual modality. Stage 4 must account for that obligation with real browser evidence; Stage 5 adds its existing objective quality gate. Existing stage-level all-required-pass behavior is preserved. A VISUAL-only token list is rejected rather than allowing a required fact to disappear into an unaccounted global summary.

If only one part of a compound requirement can be classified, the unresolved part creates a blocking ambiguity even when the source coverage matrix already references the recognized part. No partial-compilation PASS is permitted.

The deterministic recognizer is deliberately bounded, not an unrestricted natural-language parser or semantic theorem prover. Explicit supported modal predicates are recognized; unsupported phrasing and unresolved observation boundaries require clarification before freeze. Later stages never rerun this interpretation. This limitation is not a claim that every possible requirement wording can be compiled.

## Regression Evidence

Final Stage 1-7 run: **326 passed, 0 failed, 0 errors, 1 skipped, 327 total**, **111.331 seconds**.

| Group | Passed | Skipped | Failures + Errors | Seconds |
| --- | ---: | ---: | ---: | ---: |
| stage1 | 46 | 0 | 0 | 0.07 |
| stage2 | 140 | 0 | 0 | 44.468 |
| stage3 | 19 | 0 | 0 | 1.377 |
| stage4 | 24 | 0 | 0 | 1.522 |
| stage5 | 20 | 0 | 0 | 0.162 |
| stage6 | 47 | 0 | 0 | 57.997 |
| stage7 | 30 | 1 | 0 | 5.49 |

The skipped test is the preexisting opt-in bounded live Stage 7 delivery smoke. `RUN_STAGE7_LIVE_SMOKE=0` was explicit. No live Codex invocation, fresh customer generation or benchmark was performed.

Focused routing suite: **30 passed**. It covers backend, browser, visual, strength-only non-routing, UI submission/read-back, actor independence, composite accounting, unresolved and partially resolved requirements, impossible modality assignments, expected-result mismatch, invalid tokens, immutable routing, derived visual applicability, wrong-stage adapter refusal, and generic paraphrases of the A2 failure family.

[Initial/post-repair consistency test](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/test_real_revalidation.py:239) runs the existing controlled backend/frontend fixture with real local serving and Playwright browser execution, using a fixture repair provider rather than live Codex. It makes the text classifier raise if called after freeze, then compares Stage 3/4 obligation IDs, all plan hashes, Stage 5 applicability/IDs and the exact plan path between initial and repair validation.

The full run includes canonical-finding, frontend-verification/contract, provider/model, state-isolation, repair and portable-delivery regression modules. Production provider/model and Stage 7 routing code were not changed by this task.

### Build And Integrity Checks

| Check | Result |
| --- | --- |
| `mvn test`, framework backend | PASS; 26 tests, 0 failures/errors/skips; 11.190 seconds |
| `mvn package`, framework backend | PASS; same 26 tests rerun; 11.173 seconds; repackaged JAR produced |
| `npm run build`, framework frontend | PASS; Vue type check and Vite build; existing large-chunk warning remains |
| Python AST syntax validation | PASS; 53 black-box Python files |
| `node --check` | PASS; 5 black-box JavaScript/CommonJS files |
| `git diff --check` | PASS |
| `git fsck --full` | PASS |

Tests were loaded from every `test_*.py` module in the Stage 1-7 test directories, grouped by stage, with `python3 -B`. The exact executed full-regression harness, module lists, durations, counts and build commands are retained in the [machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/acceptance-evidence-modality-stage-routing-fix-result.json). The harness sets the existing bundled Node dependency path and disables bytecode writes and opt-in live delivery.

During test development, the new path-identity assertion was corrected for macOS `/var` versus `/private/var` canonicalization. A syntax-check wrapper was rerun with Python-3.6-compatible subprocess arguments. Neither involved customer changes or a benchmark retry. Final tests and syntax checks passed.

## Historical Preservation

Historical A2 remains evidence of the diagnosed routing-contract defect, not a salvaged or resumed benchmark.

| Protected tree | Files | Before and after SHA-256 |
| --- | ---: | --- |
| A2 run / frozen inputs / historical run evidence | 37 | `f6729ad777454034fccb1bae805b17c788fa2659d1872c39503f6e27f3cda43b` |
| A2 customer and acceptance adapters | 25004 | `7b9ef3cc4831dd9a107f890d50cd41fa8b744a6f035d4dc41445e8f8b9def428` |

Snapshots bracket the fix at 2026-09-05T04:22:25.391474+00:00 and 2026-09-05T04:34:32.356671+00:00. Hashing covers regular non-symlink files with sorted relative paths and content hashes, excluding `.git`, `node_modules`, `target`, `dist`, `build`, `__pycache__`, `.venv` and `.DS_Store`. These are source/evidence integrity checks, not a claim to hash dependency caches or build outputs.

Eleven individually protected file hashes also match: the provider boundary, generation prompt compiler, all six generation prompt documents, authoritative diagnosis report, machine diagnosis and historical A2 report. Both before/after maps are in the machine result.

The worktree already contained provider, delivery, frontend-contract and fixture changes before this task. They were preserved. Only routing-related additions to shared revalidation and its fixture are part of this fix; preexisting changes in those same files were not reverted.

No legacy Desktop framework workspace was used. A2 source/frozen plans/adapters were not edited. No model configuration, Java/Spring Boot/Maven stable-track scope, customer generation Master Prompt, canonical finding semantics or Stage 7 routing was changed.

This fix does not retroactively prove A2 backend/frontend HTTP reachability or its business acceptance. That requires a separate fresh benchmark.

## Required Metrics

```text
Frozen Acceptance Evidence Contract Is Routing Source Of Truth = YES
Stage 1 Unconditional BACKEND_API Assignment Removed = YES
Stage 3 Evidence-Strength Routing Removed = YES
Unknown Evidence Modality Defaults To Backend = NO
Unknown Observability Fails Closed = YES
Stage 3 Selects Only Frozen Backend/API Obligations = YES
Stage 4 Selects Frozen Browser Obligations = YES
Stage 5 Uses Frozen Visual Applicability = YES
Acceptance Adapters Reclassify Requirements = NO
Atomic Obligation Compilation Preserved/Improved = YES
Composite Cross-Layer Behavior Representation = HYBRID
Fake Backend Evidence Required For UI Behavior = NO
Initial Validation Routing = Post-Repair Revalidation Routing = YES
Duplicate Independently Mutable Routing Truth = NO
Stage Selection Is Derived From Frozen Evidence Contract = YES
Backend-Only Evidence May Prove Responsive UI = NO
Browser/Visual Requirements Remain Required = YES
Acceptance Criteria Weakened = NO
API Adapter Fail-Closed Behavior Preserved = YES
Ceramics-Specific Rules Added = 0
Ceramics-Specific Routing Rules Added = 0
Responsive Keyword Special Case Added = NO
Mobile Keyword Special Case Added = NO
API Adapter Exception Added = NO
New Business DSL Added = NO
Stage-Specific Finding Model Added = NO
Provider Model Configuration Changed = NO
Customer Generation Master Prompt Changed = NO
A2 Customer Changed = NO
A2 Frozen Acceptance Changed = NO
A2 Historical Evidence Changed = NO
Benchmark Restarted = NO
Codex Agent Invocations = 0
Pure Backend Routing Test = PASS
Pure Browser Routing Test = PASS
Pure Visual Routing Test = PASS
Evidence Strength Does Not Route Test = PASS
Composite Requirement Routing Test = PASS
Unknown Observability Fail-Closed Test = PASS
A2 Failure-Family Regression = PASS
Initial/Revalidation Routing Consistency Test = PASS
Full Stage 1–7 Regression = PASS
Maven Tests/Package = PASS
Frontend Build = PASS
Python Syntax Validation = PASS
Node Syntax Validation = PASS
git diff --check = PASS
git fsck --full = PASS
```

## Next Action

`RUN_BLACK_BOX_AGENTIC_V1_JAVA_SPRING_BOOT_STABLE_TRACK_BENCHMARK_A3`

Do not reuse A2 source or frozen acceptance. The future A3 must use fresh requirements and customer lineage with the unchanged Java/Spring Boot/Maven stable track and general Codex provider configuration. A3 was not executed in this task.

ACCEPTANCE EVIDENCE MODALITY AND STAGE ROUTING CONTRACT FIX COMPLETE
