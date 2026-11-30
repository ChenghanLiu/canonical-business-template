# Static Frontend Shared Verification Contract Fix

## Top Summary

1. Before: `NOT_PRESENT` meant either a missing frontend or an existing frontend without `package.json`, including static and unknown structures.
2. Now: one versioned result and shared predicate distinguish existence, kind, build applicability, build outcome, and overall artifact verification. Runtime/browser results remain separate.
3. Existence and build applicability are independent fields: `frontendExists` and `buildStepApplicable`.
4. Recognized static frontend: `frontendKind=STATIC`, `buildStepApplicable=false`, `buildStatus=NOT_APPLICABLE`, overall artifact-verification `status=PASS`.
5. Required missing frontend: `frontendExists=false`, `frontendKind=NONE`, `buildStatus=NOT_PRESENT`, overall `status=FAIL`.
6. Unknown frontend: `frontendExists=true`, `frontendKind=UNKNOWN`, applicability `null`, `buildStatus=NOT_RUN`, overall `UNSUPPORTED_BUILD_SYSTEM`. No automatic static success.
7. Stage 2 uses the shared verification predicate and no longer admits a missing required frontend.
8. Stage 6 real revalidation uses the same producer and predicate.
9. Stage 7 fresh restore uses the same producer and predicate.
10. Static applications still require real runtime startup and HTTP readiness in real acceptance and delivery.
11. Stage 4 functional browser acceptance remains an independent, unchanged gate.
12. A missing required frontend cannot pass the shared predicate.
13. An unknown frontend cannot pass the shared predicate.
14. No Custom Print-specific production rules, frontend DSL, or source semantic scanner were added.
15. R4 source/evidence hashes are unchanged. R4 was not resumed; no benchmark or live Codex invocation occurred.
16. Next action: `RUN_BLACK_BOX_AGENTIC_V1_CLEAN_END_TO_END_BENCHMARK_CUSTOM_PRINT_R5`. Not executed.

## Scope And Contract

Production changes are limited to three files:

- [boundary.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:557): shared producer/predicate, bounded static recognition, missing/unknown distinction, Stage-2 aggregation, and frontend-result shape checking before canonical finding handoff.
- [acceptance_revalidation.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:134): consume the shared predicate. The real build/runtime/API/browser/visual sequence is unchanged.
- [portable_delivery.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:307): fresh restore consumes the shared predicate while still requiring backend build, runtime, and both HTTP probes.

`verificationVersion=frontend-verification-v1` results carry `frontendRequired`, `frontendExists`, `frontendKind`, `buildStepApplicable`, `buildStatus`, overall `status`, elapsed time, command evidence, and static artifact hashes when applicable. Incomplete/unknown overall PASS claims are rejected by the shared predicate.

| State | Exists | Kind | Build Applicable | Build Status | Overall Artifact Status |
| --- | --- | --- | --- | --- | --- |
| Required frontend missing | false | NONE | false | NOT_PRESENT | FAIL |
| Recognized static HTML and assets | true | STATIC | false | NOT_APPLICABLE | PASS |
| Npm build succeeds | true | NPM | true | PASS | PASS |
| Npm build fails | true | NPM | true | FAIL | FAIL |
| Npm build script missing/malformed | true | NPM | true | FAIL | FAIL |
| Unclassified no-package tree | true | UNKNOWN | null | NOT_RUN | UNSUPPORTED_BUILD_SYSTEM |

`NOT_RUN` means a build did not execute, including prerequisites failing; it is not interchangeable with deliberate `NOT_APPLICABLE`. Dependency installation failure retains command evidence and prevents success. `TIMEOUT` and `ENVIRONMENT_BLOCKED` remain non-passing environment outcomes. Malformed/empty artifacts fail. Missing required frontend and ordinary build failures produce canonical customer findings; unsupported shapes produce the existing framework-owned Stage-2 finding.

All three production consumers retain the existing full-stack expectation. Real acceptance already requires frontend service/port metadata, and delivery requires a frontend URL/reachability result. No inference that a frontend is optional is made from absent UI obligations, generated claims, or missing package metadata. The low-level helper supports explicit `required=False`, but no production consumer uses it; such absent evidence cannot pass a required gate. Frozen browser-obligation selection is unchanged.

Static recognition is deliberately bounded: a regular `frontend/` directory, no npm metadata, at least one readable nonempty root HTML/HTM file (not a hard-coded basename), plus readable nonempty CSS/JS/MJS assets. Artifact symlinks and recognized unbuilt TypeScript/JSX/Vue/Svelte/preprocessor source shapes are rejected. Dependency/build output directories are not static source evidence. Hashes bind the recognized files to their contents; there is no route, role, form, component, or workflow interpretation.

This is not universal frontend discovery. Inline-only HTML, other source layouts, and other unrecognized toolchains remain unsupported. Artifact recognition does not validate links, JavaScript business logic, or usable UI. Those remain runtime and browser responsibilities. Npm metadata takes precedence: a missing or failing declared build never falls back to static success. Container image assembly remains an applicable runtime operation for the static fixture.

The agent `generation-result.json` schema and Master Prompt remain unchanged. `NOT_APPLICABLE` is nested in the independent verifier result, not added to the agent self-report enum or canonical finding schema. Existing finding ownership, identifiers, and Node customer-test absence/placeholder policy are unchanged.

## Deterministic Integration

One native Docker smoke passed in **45.156 seconds**, without invoking Codex or repairing any customer. The permanent counter fixture uses external HTML/CSS/JS assets served by Nginx and a Node backend with persisted read-back. Fixture preparation is test setup, not an R4 source edit or customer repair.

The smoke compiled the existing Master Prompt for synthetic frozen obligations and injected a deterministic fixture provider into the native Stage-2 executor. Provider self-claims did not supply build or runtime acceptance. The smoke then invoked the real acceptance revalidator and default portable-delivery verifier, without runtime/build/acceptance PASS callbacks.

| Step | Observed Result |
| --- | --- |
| Docker version, Compose version, container preflight | PASS |
| Native Stage 2 with deterministic fixture provider | PASS_TO_BLACK_BOX_VALIDATION |
| Independent backend build | PASS |
| Independent static frontend verification | STATIC / NOT_APPLICABLE / artifact PASS |
| Fixture customer tests | NOT_PRESENT, count 0, existing policy |
| Stage-2 Compose build/start/cleanup | PASS |
| Real revalidation build/applicability gate | PASS; identical frontend semantics and artifact hashes |
| Owned acceptance runtime HTTP | Backend 200; frontend 200 |
| Stage 3 API and persistence read-back | 1/1 required obligation PASS; count 0 -> 1 -> read-back 1 |
| Stage 3 -> Stage 4 reset/check | PASS; clean counter state verified |
| Stage 4 real Playwright | 1/1 required obligation PASS; action and reload read back 1 |
| Browser evidence | Screenshot, network, console, UI and read-back files; zero critical network/console errors |
| Stage 5 responsive evidence | PASS at 1440x900, 1024x768, 390x844; three screenshots |
| Stage 7 archive/fresh restore | PASS, default build and runtime verification |
| Restored frontend semantics | Identical STATIC / NOT_APPLICABLE / artifact PASS and hashes |
| Restored runtime HTTP | Backend 200; frontend 200 |
| Run-owned cleanup | Stage 2, acceptance runtime, and delivery cleanup PASS |
| Unrelated containers | Before/after IDs and names unchanged |

No `frontend/package.json` was needed or created in the fixture source, validation copies, or restore. Accepted, packaged, and restored functional source hashes all equal `fec76d8c3195cd06c0134c6e1f40aefe6cca80dd8b23f1d7115b8f6a23ae61bb`. The delivery manifest validation passed.

The same flow is a permanent Docker-free regression with real owned HTTP processes at the expensive container boundary; native API, Playwright, visual, packaging, and fresh-restore checks still execute. Negative regressions prove that a served frontend endpoint returning actual HTTP 404 fails runtime despite `NOT_APPLICABLE`, and that an incorrect browser read-back fails Stage 4 after backend acceptance passes.

**Evidence limits:** Stage 2's existing Compose-`ps` reachability flags remain unchanged and are not HTTP proof. The smoke's actual HTTP evidence comes from owned acceptance runtime and fresh delivery probes. This task validates the Stage-6 real revalidation service, not a new live coding-agent repair cycle. UI diversity is not applicable to a single counter fixture; its existing regression suite passed. No R4 acceptance, R5 generation, or final customer benchmark is claimed.

- [Native smoke result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/static-frontend-smoke-result.json)
- [Real acceptance result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/flow/acceptance/revalidation/acceptance-revalidation-result.json)
- [Fresh delivery result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/flow/delivery/portable-delivery-result.json)

## Regression Results

| Verification | Result |
| --- | --- |
| Focused frontend contract and integration | 25/25 PASS: 20 contract tests and 5 integration tests |
| Stage 1 | 16/16 PASS |
| Stage 2, including frontend, canonical finding, confinement, Node policy | 126/126 PASS |
| Stage 3 | 19/19 PASS |
| Stage 4 | 24/24 PASS |
| Stage 5 and diversity | 20/20 PASS |
| Stage 6 bounded repair and real revalidation | 46/46 PASS |
| Stage 7 | 30 PASS; 1 existing opt-in live test skipped |
| Full Stage 1-7 | PASS: 282 discovered, 281 passed, 1 skip; 109.183 seconds |
| `mvn test` | PASS; 26 tests, zero failures/errors/skips |
| `mvn package` | PASS; 26 tests, executable JAR produced |
| `npm run build` in framework frontend | PASS; TypeScript and Vite production build |
| Python syntax | PASS; 49 Python files parsed without bytecode writes |
| `node --check` | PASS; all 5 black-box JS/CJS files |
| `git diff --check` | PASS |
| `git fsck --full` | PASS |

The skipped legacy opt-in delivery test is not counted as executed. The separate native Docker static smoke above exercised actual fresh delivery. The production frontend build emitted a non-blocking bundle-size warning; no frontend source or bundle tuning was performed.

New tests cover required absence, explicitly optional absence rejected by required gates, static recognition without commands, content-addressed assets, unknown and lone-HTML trees, empty assets, unbuilt sources, symlinks, file I/O failures, missing/malformed npm metadata, npm install/build behavior, environment timeout/tool failure, real Vite success and syntax failure, strict PASS shape checking, runtime failures, browser failures, and Stage-2/6/7 parity.

- [Full regression results](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/full-regression-result.json)
- [Full regression log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/full-regression.log)
- [Build results](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/build-verification-result.json)
- [Syntax and Git results](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/syntax-and-git-result.json)

## Immutability

Pre-task and post-test snapshots match for all 22 historical R4 run files and all 13 R4 customer source/configuration/result files. Build/dependency caches are excluded for the customer; no exclusions were applied to the historical run. Thirteen protected prompt/compiler/freeze/schema/browser/visual files also match. The R4 report and previous diagnosis artifacts remain unchanged.

AST comparison against the initial tracked source confirms `run_customer_tests`, `verify_node_backend`, `node_scripts`, `node_script`, and `verify_runtime_startup` are unchanged. Changes to older test fixtures only give unrelated tests a valid frontend or the structured verifier result required by the new contract. The fixture runtime gains an overridable test-only process command so static assets can be served without a customer npm package.

[Source scope and before/after hashes](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/source-scope-and-immutability.json)

## Required Accounting

```text
Frontend Existence And Build Applicability Separated = YES
NOT_PRESENT Represents Frontend Missing = YES
Build Not Applicable Has Distinct Representation = YES
Valid Static Frontend Can Have Build Status NOT_APPLICABLE = YES
Unknown Frontend Automatically Treated As Valid Static Frontend = NO
Stage 2 Uses Shared Frontend Verification Contract = YES
Stage 6 Uses Shared Frontend Verification Contract = YES
Stage 7 Uses Shared Frontend Verification Contract = YES
Initial Validation And Real Revalidation Frontend Semantics Match = YES
Portable Delivery Frontend Semantics Match = YES
Static Frontend Runtime Reachability Still Required = YES
Stage 4 Browser Acceptance Still Required = YES
Frontend Build Failure Still Fails = YES
Missing Required Frontend Still Fails = YES
Static Frontend Gets Synthetic PASS = NO
Custom Print-Specific Rules Added = 0
Static Frontend Business Rules Added = 0
Frontend Framework DSL Added = NO
Frontend Source Semantic Scanner Added = NO
Naive NOT_PRESENT==PASS Logic Added = NO
Master Prompt Changed = NO
Acceptance Model Changed = NO
Stage 6 Real Revalidation Weakened = NO
Node Customer-Test Policy Changed = NO
Canonical Finding Contract Changed = NO
R4 Customer Changed = NO
R4 Historical Evidence Changed = NO
R4 Historical Evidence Mutated = NO
Benchmark Restarted = NO
Missing Frontend Test = PASS
Static Frontend Recognition Test = PASS
Static Frontend Build-Not-Applicable Test = PASS
Static Frontend Reachability Test = PASS
Static Frontend Unreachable Test = PASS
Buildable Frontend PASS Test = PASS
Buildable Frontend FAIL Test = PASS
Stage 2/6/7 Cross-Stage Consistency Test = PASS
Full Stage 1–7 Regression = PASS
Maven Tests/Package = PASS
Frontend Build = PASS
Python Syntax Validation = PASS
Relevant Node Syntax Validation = PASS
git diff --check = PASS
git fsck --full = PASS
```

## Next Action

`RUN_BLACK_BOX_AGENTIC_V1_CLEAN_END_TO_END_BENCHMARK_CUSTOM_PRINT_R5`

Not executed. R5 must be fresh and must not reuse R4 source.

[Machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/static-frontend-shared-verification-contract-fix-result.json)

STATIC FRONTEND BUILD APPLICABILITY AND SHARED VERIFICATION STATUS CONTRACT FIX COMPLETE
