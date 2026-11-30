# Custom Print R4 Clean End-to-End Benchmark

## Top Summary

1. **Stage 1:** PASS; 21/21 requirements, 23 obligations, zero ambiguities.
2. **Technical confinement:** existing workspace-write boundary active; no successful project-root escape observed. See the scope qualification below.
3. **Real Codex generation:** PASS; exactly one initial invocation, 54.367 seconds.
4. **Generated stack:** JavaScript/Node.js/Express, SQLite, static HTML/CSS/JavaScript served by Nginx; Docker Compose.
5. **First-shot build/runtime:** backend PASS; independent frontend verification returned NOT_PRESENT despite an existing frontend; Compose image builds/startup PASS.
6. **First-shot backend acceptance:** NOT_RUN; 0/23 proven, no measured pass rate.
7. **First-shot browser acceptance:** NOT_RUN; 0/14 proven, no measured pass rate.
8. **First-shot Visual QA:** NOT_REACHED.
9. **Overall first pass:** not measured; 0/23 obligations proven.
10. **Initial customer findings:** 0 emitted by Stage 2. One independently observed framework verification blocker.
11. **Repair rounds:** 0.
12. **Automatically repaired findings:** 0.
13. **Repair regressions:** NOT_APPLICABLE; no repair executed.
14. **Final required acceptance 100%:** NO; acceptance remains BLOCKED.
15. **Portable delivery:** NOT_REACHED.
16. **Fresh restore:** NOT_REACHED.
17. **Framework functional changes:** 0.
18. **Domain-specific framework changes:** 0.
19. **Manual customer source edits:** 0.
20. **Time to validated demo:** NOT_REACHED.
21. **Time to verified delivery:** NOT_REACHED.
22. **Verdict:** BLOCKED by FRAMEWORK, not a proven customer or environment failure.

## First Blocker

**STATIC_FRONTEND_MISCLASSIFIED_NOT_PRESENT**

The generated customer has `frontend/index.html`, `app.js`, `styles.css`, and an Nginx Dockerfile. It does not have `frontend/package.json`. The framework permits implementation freedom; a static frontend is not prohibited.

The current [frontend verifier](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:557) returns `NOT_PRESENT` whenever `package.json` is absent, without checking these existing frontend assets. This was observed in the native Stage-2 result and reproduced by one read-only call to the same verifier. No frontend build command was run by that verifier.

[Stage 2's gate](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:711) accepts frontend `NOT_PRESENT`, so the native result is `PASS_TO_BLACK_BOX_VALIDATION` with no canonical customer finding. In contrast, [real acceptance revalidation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:133) requires frontend `PASS`; with no other findings, it emits a FRAMEWORK build blocker for this outcome.

The latter is a source-established downstream incompatibility, **not a claim that Stage 6 was executed**. R4 stopped at the observed Stage-2 frontend-verification gap. A successful Docker image build is preserved as separate evidence; it was not relabeled as the missing independent frontend gate.

The Stage-2 executor had already entered its built-in Compose check when the gap was identified. That existing invocation was allowed to finish its owned cleanup. No further generation, adapter generation, acceptance, repair, delivery, or runtime restart was launched.

**Recommended Next Action = DIAGNOSE_BLACK_BOX_AGENTIC_V1_STATIC_FRONTEND_VERIFICATION_STATUS_CONTRACT**

Bound this diagnosis to static-frontend detection/verification and status consistency across Stage 2 and the real acceptance/revalidation gate. Do not force an npm project onto the customer to conceal a framework coverage gap. No diagnosis fix was implemented in R4.

## Evidence And Preflight

- [Machine benchmark result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/clean-e2e-benchmark-result.json)
- [Exact blocker](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/first-blocker.json)
- [Native Stage-2 result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/stage2/stage2-generation-result.json)
- [Read-only frontend-verifier observation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/stage2/static-frontend-verification-evidence.json)
- [Full Codex invocation log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/stage2/codex-stderr.log)
- [Preflight and regressions](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/preflight/preflight-result.json)
- [Hash and cleanup verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/immutability-and-cleanup-result.json)
- [Original framework/history baseline](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/preflight/immutability-baseline.json)
- [Execution provenance](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r4-20260905T010101Z/preflight/execution-provenance.json)

Exact working directory: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`.

Git fsck and diff-check passed. The initial working tree was clean at commit `d9956722b77581997c9cd4256199bb6bfe04b8c6`. Full Stage 1-7 regressions: **257 run, 256 passed, 1 existing opt-in live-delivery skip, 0 failures/errors**, in 96.165 seconds. Suite counts: Stage 1=16, Stage 2=101, Stage 3=19, Stage 4=24, Stage 5=20, Stage 6=46, Stage 7=31.

Docker Engine 28.3.3, Docker Compose 2.39.2, Codex CLI 0.153.0, and managed ChatGPT authentication all passed promptly. Real headless Chromium 151.0.7922.34 launched and loaded a preflight page. Approximately 54.1 GB was available. The customer root exists and is writable.

The delivery root does not yet exist. An initial disk query on that nonexistent path raised FileNotFoundError; its existing parent was then verified writable with sufficient disk. Existing Stage 7 creates fresh output paths with parent creation enabled. This was a preflight-check correction, not an environment mutation or benchmark retry. Delivery was not reached, so no delivery directory/archive was created.

The compiled Master Prompt, UI Design Brief, plan, matrix and freeze manifest were produced by their existing framework entry points. The default provider command and sandbox were unchanged; run-local logging captured full invocation output and the pre-build source hash.

## Confinement And Immutability

The real invocation used the exact customer `--cd`, `--sandbox workspace-write`, approval `never`, and no `--add-dir`. The CLI printed standard scratch roots `/tmp` and `$TMPDIR` in addition to the workdir. Therefore this report does **not** claim that the OS writable set literally contained only one filesystem directory.

Successful project-root escapes observed: **0**. Existing confinement regression tests passed, and monitored framework/history/frozen-input hashes remained unchanged. No separate live adversarial write probe was run in R4; universal out-of-root denial and all scratch writes were not independently audited. Configuration plus observed immutability is the evidence here.

All **9 frozen input files** remained byte-identical. All 650 pre-existing framework files in the baseline snapshot remained unchanged. The source snapshot excludes dependency/build/cache/Git/run output directories; the requested report is an explicitly permitted new reporting artifact.

Framework fingerprint before and after execution:
`3ed8201b9cbda53c7047499003bfa4a5684d040726221e288652ad1fc70eaed8`

Requirements SHA-256:
`f98c79c2d229472e5150804286e94fbf74c07f78f637463c079142e9455af444`

The clarified R2 requirements were copied byte-for-byte from R3. Both R3 run directories, R2, R1, and the available R3 customer lineage were hash-verified unchanged. No historical customer source was reused.

Initial post-Codex, pre-build source hash:
`c811f3aa00a361211ffe99253d1952967b82f035294094c8ccacd7a2f214d5a9`

Preserved post-build source hash:
`207e8a9e1fad2f52192dd25b4733d6a71a9731c0ae1255bc4b66e239cc2bd445`

Excluding the npm-generated `backend/package-lock.json` from the latter reproduces the initial hash exactly. No other post-generation functional file changed. This is preserved **unaccepted source**, not a final accepted/deliverable identity.

## First-Shot Truth

- Canonical `generation-result.json`: present, schema-valid, exact workspace and compiled-prompt identity match.
- Agent self-reported build/startup attempts were not performed. These statements were not used as independent acceptance.
- Independent backend: npm install PASS, JavaScript syntax checks PASS; no declared backend build script.
- Independent frontend: native `NOT_PRESENT`; existing static frontend not independently verified.
- Customer tests: `NOT_PRESENT`, count 0; correctly not treated as a customer failure.
- Docker backend/frontend image builds: PASS.
- Compose startup and `ps`: PASS.
- HTTP backend/frontend reachability: **NOT_VERIFIED**. The native `backendReachable=true` and `frontendReachable=true` flags derive from `compose ps` exit status, not HTTP requests.
- Owned cleanup: PASS; zero remaining run-owned containers or volumes.
- The three pre-existing unrelated containers remained running. No global prune was used.

Native Stage-2 canonical findings were empty and are preserved unchanged. The framework gap is recorded as benchmark blocker metadata, not manually reshaped customer-repair findings.

## Acceptance Accounting

| Surface | Required | Executable | Executed | Passed | Failed | Blocked by prerequisite | Unaccounted |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Backend | 23 | NOT_MEASURED | 0 | 0 | 0 | 23 | 0 |
| Browser | 14 | NOT_MEASURED | 0 | 0 | 0 | 14 | 0 |
| Unique required obligations | 23 | NOT_MEASURED | 0 | 0 | 0 | 23 | 0 |

This is benchmark prerequisite accounting, not fabricated native Stage-3/4 output. Backend/browser obligations overlap; their denominators must not be added. All obligations are explicitly blocked rather than silently omitted. No business obligation has a measured PASS or FAIL.

Stage 3, clean-state Stage 4, Stage 5 responsive/diversity checks, and Stage 6 were NOT_RUN. No acceptance adapters or oracles were manually authored or edited. Stage 7 and fresh restore were NOT_REACHED.

First-pass and final acceptance-rate fields in JSON are `null`, meaning **not measured**. Required verified coverage is 0/23 (0%); this is not evidence of a 0% customer functional pass rate.

## Timing

| Phase | Wall-clock seconds |
| --- | ---: |
| Stage 1 | 0.295 |
| UI brief / prompt compilation | 0.267 |
| Initial real Codex generation | 54.367 |
| Backend independent verification | 5.110 |
| Frontend verifier | 0.000; no frontend command executed |
| Compose startup / ps / cleanup | 75.711 |
| Native Stage 2 total | 135.596 |
| Executed customer build/runtime validation | 80.821 |
| Stage 3 / Stage 4 / Stage 5 | NOT_RUN |
| Repair rounds 1 / 2 / final revalidation | NOT_RUN |
| Stage 7 / restore | NOT_REACHED |
| Stage 1 start to stopped evidence verification | 194.716 |
| Recorded preflight start through stopped evidence verification | 320.286 |

Report-writing time is excluded from benchmark execution timing. Neither primary product milestone was reached, so requirements-to-demo and requirements-to-delivery durations are unavailable, not zero.

## Required Conclusion Lines

Task = RUN_BLACK_BOX_AGENTIC_V1_CLEAN_END_TO_END_BENCHMARK_CUSTOM_PRINT_R4
Benchmark Lineage = CUSTOM_PRINT_R4_FRESH
R1 Historical Lineage Preserved = YES
R2 Historical Lineage Preserved = YES
R3 Historical Lineage Preserved = YES
Previous Generated Customers Reused = NO
R4 Customer Workspace Fresh = YES

Stage 1 = PASS
Requirements Accounted = 21/21
Acceptance Obligations = 23
Ambiguities = 0

Real Codex Generation Executed = YES
Initial Customer Generation Attempts = 1
Stage 2 Technical Confinement Active = YES
Successful Out-Of-Root Writes = 0
Canonical generation-result.json = PASS
Generated Backend Stack = JavaScript / Node.js / Express / SQLite
Generated Frontend Stack = Static HTML/CSS/JavaScript / Nginx

First-Shot Backend Build = PASS
First-Shot Frontend Build = NOT_REACHED
Native Frontend Verifier Status = NOT_PRESENT
First-Shot Runtime Startup = PASS
First-Shot Backend Acceptance = 0/23 (0%)
First-Shot Browser Acceptance = 0/14 (0%)
First-Shot Overall Required Acceptance = 0/23 (0%)
First-Shot Visual QA = NOT_REACHED

The frontend verifier was reached; an independent frontend build was not. Percentages above and below denote proven coverage only, because functional acceptance did not execute. Native Docker startup PASS does not imply HTTP readiness.

Initial Customer-Owned Findings = 0
Repair Rounds Executed = 0
Round 1 Findings Resolved = NOT_RUN
Round 1 Findings Remaining = NOT_RUN
Round 2 Findings Resolved = NOT_RUN
Round 2 Findings Remaining = NOT_RUN
Third Repair Round Executed = NO
Required Acceptance Converged Within ≤2 Repair Rounds = NO

Stage 6 Production Revalidation = REAL
Post-Repair Build Revalidation = NOT_RUN
Post-Repair Runtime Recreate = NOT_RUN
Post-Repair Stage 3 = NOT_RUN
Post-Repair Stage 4 = NOT_RUN
Post-Repair Stage 5 = NOT_RUN
Synthetic PASS Used = NO
Stage 3→Stage 4 State Isolation = NOT_RUN

Final Backend Acceptance = BLOCKED
Final Browser Acceptance = BLOCKED
Final Visual QA = BLOCKED
Final Required Acceptance = 0/23 (0%)

Portable Delivery = NOT_REACHED
Fresh Restore Verification = NOT_REACHED
Restored Backend Reachable = NOT_REACHED
Restored Frontend Reachable = NOT_REACHED

Framework Functional Changes During R4 = 0
Domain-Specific Framework Changes During R4 = 0
Manual Customer Source Edits During R4 = 0
Manual Acceptance Test/Oracle Edits During R4 = 0
Acceptance Truth Mutations During R4 = 0
Acceptance Model Changes During R4 = 0
Master Prompt Changes During R4 = 0

Requirements To Final Validated Demo = NOT_REACHED
Requirements To Verified Portable Delivery = NOT_REACHED
Initial Codex Generation Duration = 54.367 seconds
Total Repair Codex Duration = 0 seconds
Total Validation Duration = 80.821 seconds (executed build/runtime only)
Delivery Verification Duration = NOT_REACHED

Resume Metric: Applications Benchmarked In R4 = 1
Resume Metric: Business Domains Benchmarked In R4 = 1
Resume Metric: First-Pass Acceptance = NOT_MEASURED
Resume Metric: Final Acceptance = NOT_MEASURED
Resume Metric: Repair Rounds Required = 0 executed; required count unknown
Resume Metric: Automatic Recovery = NOT_NEEDED (no customer finding; framework-blocked)
Resume Metric: Requirements-To-Validated-Demo Time = NOT_REACHED
Resume Metric: Framework Changes = 0
Resume Metric: Manual Customer Code Edits = 0
Resume Metric: Regression Tests = 257 run; 256 passed; 1 existing expected skip; 0 failures/errors

First Blocking Owner = FRAMEWORK
Recommended Next Action = DIAGNOSE_BLACK_BOX_AGENTIC_V1_STATIC_FRONTEND_VERIFICATION_STATUS_CONTRACT
Benchmark Reruns = 0
Domain B Executed = NO

BLACK-BOX AGENTIC V1 CUSTOM PRINT R4 CLEAN END-TO-END BENCHMARK BLOCKED
