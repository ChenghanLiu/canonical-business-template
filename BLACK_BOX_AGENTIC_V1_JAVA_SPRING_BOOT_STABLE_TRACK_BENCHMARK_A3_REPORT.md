# Java/Spring Boot Stable Track Benchmark A3

A3 Status = BLOCKED
First Blocking Owner = FRAMEWORK
First Blocker = REAL_REVALIDATION_MAVEN_PACKAGE_PREREQUISITE_MISSING

One fresh application was generated and passed first-shot engineering checks, including real backend/frontend HTTP reachability. The clean real-validation path then omitted Maven packaging before running the customer browser-test harness. It stopped before Stage 3. No customer repair, workaround, acceptance rerun, delivery or Benchmark B followed.

## Top Summary

| Question | Actual A3 outcome |
| --- | --- |
| 1. Fresh business domain | Community Theatre Volunteer Shift Desk |
| 2. Requirements and obligations | 24 required requirements; 32 obligations: 21 backend, 11 browser, 1 visual applicability, 15 negative |
| 3. Valid Stage 1 frozen routing | PASS; zero ambiguities, unknown modalities or unaccounted source requirements |
| 4. Java/Spring Boot/Maven generated | YES; Java 21 target, Spring Boot 3.5.10, Maven |
| 5. Frontend and database | Vanilla JavaScript, Vite 6.4.1, nginx; file-backed H2 relational database |
| 6. First-shot Maven test/package | PASS / PASS |
| 7. Startup and HTTP reachability | PASS; backend health and frontend root each returned HTTP 200 |
| 8. Adapter contract validation | PASS; exact frozen backend/browser sets and derived visual applicability |
| 9. First-pass backend acceptance | NOT_REACHED; 0 independently proven of 21 planned, no executed failure rate |
| 10. First-pass browser acceptance | NOT_REACHED; 0 independently proven of 11 planned |
| 11. First-pass overall acceptance | NOT_REACHED; 0 independently proven of 32 required |
| 12. First-shot Visual QA | NOT_REACHED |
| 13. Initial customer findings | 1 native CUSTOMER_CODE finding; missing build-prerequisite ownership disputed; no customer business defect established |
| 14. Repair rounds | 0 |
| 15. Automatically repaired findings | 0 |
| 16. Repair regressions | 0 introduced; repair was not exercised |
| 17. Final acceptance | NOT_REACHED; benchmark BLOCKED before Stage 3 |
| 18. Portable delivery | NOT_REACHED |
| 19. Fresh restore | NOT_REACHED |
| 20. Framework functional changes | 0 |
| 21. Domain-specific framework changes | 0 |
| 22. Manual customer edits | 0; manual acceptance test/oracle edits also 0 |
| 23. Requirements to validated demo | NOT_REACHED |
| 24. Requirements to verified delivery | NOT_REACHED |
| 25. Final verdict | BLOCKED |

## First Blocker

The first failing command in clean validation was the customer-owned browser harness:

```text
npm test
> node ../scripts/browser-tests.mjs

java exited (1)
Error: Unable to access jarfile backend/target/shift-desk-1.0.0.jar
```

The preserved command and file sequence explains why this is a build-lifecycle contract blocker rather than evidence of a broken business workflow:

1. The initial generation completed once, and the original workspace contained the packaged application. Independent Maven testing, packaging, frontend build, 14 JUnit cases, four customer-owned browser cases and Docker HTTP probes all passed.
2. [The real validator](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:127) copies source into an isolated workspace and correctly excludes `target`.
3. [The Maven verifier](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:564) invokes `mvn test`, not `mvn package`. [The real build sequence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:135) then builds the frontend and invokes customer tests without packaging the backend.
4. [The customer browser harness](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/customer/scripts/browser-tests.mjs) launches `backend/target/shift-desk-1.0.0.jar`. The [customer README](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/customer/README.md) explicitly documents Maven packaging before browser tests.
5. In the clean snapshot, Maven tests and frontend build passed, but the JAR did not exist. Its browser harness exited before running any browser assertion. The original workspace JAR still exists. No Stage 3 adapter, Stage 4 adapter or Stage 5 collector ran.

Failed snapshot retained:
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/.blackbox-validation-mu8o87kh/customer`

The native validator emitted `stage2:customerTests`, `failureOwner=CUSTOMER_CODE`, and overall `FAIL`. Those native records remain unchanged. The benchmark's blocking-owner assessment is **FRAMEWORK**, because the required fresh Java verification sequence does not reconstruct its packaged application prerequisite before invoking these tests. This is not a claim that all customer behavior is correct: independent business acceptance was never reached.

A bounded diagnosis should confirm the intended Maven lifecycle and finding ownership. Modifying the customer harness to compensate, prepackaging the failed snapshot and retrying, or changing the framework would obscure the clean-run observation. None was done. No customer repair budget was consumed.

Evidence:
- [First blocker and ownership distinction](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/first-blocker.json)
- [Native clean build and exact failing command output](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/initial-validation/revalidation/build.json)
- [Unmodified native real-validation result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/initial-validation-result.json)
- [Preserved first-pass acceptance record](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/first-shot-acceptance-result.json)

## Fresh Lineage And Routing

Benchmark ID: `java-spring-boot-stable-track-benchmark-a3-20260905T044406Z`

The domain uses Volunteer and Coordinator accounts, shift CRUD, capacity-limited reservations, duplicate and authorization rejection, cancellation, check-in, persistence, role-specific navigation and browser geometry requirements. It is not the A2 ceramics domain.

A single bounded ambiguity review made UTC date filtering, integer capacities and Coordinator attendance access explicit before Stage 1. All 24 final requirements are required. Stage 1 emitted 32 atomic obligations with zero blocking ambiguities and complete 24/24 source coverage.

Frozen modality selection:
- Stage 3: 21 explicit BACKEND_API obligations.
- Stage 4: 11 explicit BROWSER obligations.
- Stage 5 applicability: one required VISUAL obligation, also accounted for by BROWSER.
- The browser submission obligations retain persistence evidence without being routed to Stage 3.
- API and UI authorization predicates split into separate atomic obligations.
- No unconditional backend assignment, evidence-strength-based stage selection or unknown-modality fallback was observed.

The generated adapters cover exactly those sets. Their native manifests and real-revalidation context passed validation; visual applicability derives to `responsiveRequired=true` from the frozen plan. These are contract-validation facts, not executed Stage 3-5 acceptance claims. Stage 3-to-4 state isolation and post-repair routing were not exercised.

The current UI Design Brief and compiled Master Generation Prompt were used, with Java/Spring Boot/Maven supplied through the existing technical-constraints input. Prompt modules, routing model and provider configuration were unchanged.

| Frozen identity | SHA-256 |
| --- | --- |
| Requirements | `5b6584a79c7b27e13506725420bf4cdc83640e30d09cad7406564a65c7ef9a06` |
| Acceptance Plan canonical hash | `073c75433d89e317a939d31bb0283db7d8d4b89f1ebf2a36dd53f94cf91d7801` |
| Compiled generation prompt identity | `91822bb7c1d6edad9bd97854933b615c3375763b949a61e2585e83c55f140d1f` |
| Initial and final source | `27b7e095198c99ae5537ec283ee19f89a6bb3d87c9b502f608f8f296d2806ac0` |
| Initial and final delivery-functional source | `c0548045638396fdbcc7375e0b73ebd16ef76f283168dbf46fed06d7d2923135` |

The final source is preserved but **not independently accepted**; no accepted-source or archive identity is claimed.

## Engineering And Model Evidence

| Phase/check | Outcome | Duration |
| --- | --- | ---: |
| Initial whole-application Codex generation | PASS, exactly one gpt-6-astra invocation | 589.421 s |
| Canonical generation-result capture/schema/workspace/prompt identity | PASS, exact customer-root path | Native Stage 2 evidence |
| Independent initial Maven test | PASS, 14 JUnit cases | 4.483 s |
| Independent initial Maven package | PASS, same 14 cases rerun | 5.506 s |
| Initial frontend verification | PASS; exists, build applicable, Vite build successful | 0.722 s |
| Supporting customer tests | PASS; 14 JUnit + 4 served-browser cases; two commands | Recorded per command |
| Native Docker build/start/list/cleanup | PASS | 31.412 s |
| Supplemental owned HTTP runtime | PASS; both probes HTTP 200 | 7.976 s |
| Acceptance-adapter Codex generation | PASS, exactly one gpt-6-astra invocation | 356.806 s |
| Adapter manifests/context | PASS | Before acceptance execution |
| Initial real validator | FAIL in clean build/test preparation; benchmark classified BLOCKED | 117.280 s |
| Clean-snapshot build/test commands | Maven tests PASS; frontend PASS; browser harness lacks JAR | 13.185 s |
| Stage 3 / Stage 4 / Stage 5 | NOT_REACHED | 0 s |
| Stage 6 repair / Stage 7 delivery | NOT_REACHED | 0 s |

The two model headers explicitly report `gpt-6-astra`. Spark invocations and fallback count are zero. Repair model is NOT_USED.

Host `java -version` reported Corretto 21.0.8, while host Maven 3.9.12 ran on Homebrew Java 25.0.2. Generated source targets Java 21; Docker uses a Java-21 Maven builder and Java-21 runtime. These distinctions are recorded, not conflated.

Customer tests are supporting evidence only. Their four successful browser tests are **not** Stage 4; their viewport assertions are **not** Stage 5 Visual QA. Repeated Maven runs do not multiply the 14 unique JUnit cases.

Native Stage 2 infers reachability from container listing. That was not accepted as HTTP proof: a separate existing OwnedAcceptanceRuntime invocation received backend health HTTP 200 and frontend HTTP 200, then cleaned up its own project. The later initial real-validator invocation stopped before its runtime phase.

## Preflight, Integrity And Cleanup

All bounded Git, Docker, Compose, Codex CLI/managed ChatGPT auth, effective-model, JDK, Maven and Node commands passed. Playwright 1.62.1 launched Chromium 151 and completed a real DOM readiness probe. Initial free disk space was approximately 20.2 GB.

The user-approved delivery output root was initially absent. The raw existence-only aggregate is retained in preflight evidence; creating that empty output root was routine setup before Stage 1. No executable environment-health command failed or was rerun to obtain PASS.

Integrity and resource checks at closure:
- All 678 protected framework files match the pre-benchmark fingerprint.
- All 14 historical run/customer trees match, including R1-R5, Benchmark A and A2.
- All 10 frozen input files and all 14 adapter files remain unchanged.
- The customer source and delivery-functional hashes match their initial values.
- Only run-local orchestration/evidence and this requested report were added. No production framework, customer, acceptance oracle or frozen input was edited.
- Both A3-owned Docker projects have zero remaining containers, volumes or networks.
- The three pre-existing unrelated containers remain running.
- No runtime for independent Stage 3-5 was created after the clean build failed.
- The failed source snapshot and all evidence remain available. No global prune, unrelated-process termination or A3 restart occurred.

Native CLI confinement identifies the exact customer or adapter project as the writable project root. The CLI also exposes temporary directories and maintains its infrastructure state. The zero out-of-root project-write observation is based on the native sandbox and protected hashes, not an assertion of zero global CLI infrastructure writes.

## Timing And Measured Outcomes

Benchmark clock began immediately before Stage 1 at `2026-09-05T04:45:06.521599+00:00`.

First blocking evidence was written at `2026-09-05T05:07:20.057407+00:00`, **1333.536 seconds** after Stage 1 began. Post-run integrity/cleanup evidence closed at `2026-09-05T05:10:10.797066+00:00`, for **1504.276 seconds total wall clock**. Report-authoring time is excluded.

Requirements-to-validated-demo and requirements-to-verified-delivery are both NOT_REACHED. Initial generation took 589.421 seconds; adapter generation took 356.806 seconds. Recorded real-verification intervals total 180.211 seconds. No repair or delivery verification time was incurred.

Resume-relevant measured outcomes, limited to A3:
- Applications benchmarked/generated: 1; independently accepted applications: 0.
- Business domains benchmarked: 1.
- Required requirements: 24; atomic obligations: 32.
- First-pass and final independent acceptance: NOT_REACHED.
- Independently executed Stage 3/4 obligations: 0; independently proven: 0; independently failed: 0.
- Repair rounds and automatically repaired findings: 0.
- Validated-demo and delivery times: NOT_REACHED.
- Framework changes, domain-specific framework changes and manual customer edits: 0.
- Current unchanged regression baseline: 326 passed, one opt-in live test skipped. It was not rerun or counted as A3 customer acceptance.

For the required fraction lines below, 0/21, 0/11 and 0/32 mean **zero independently proven obligations out of the frozen required denominator**. They are not measured executed-test pass rates and do not mean 32 customer failures. All independent business obligations remain unexecuted. Source requirement accounting remains 24/24; execution-proof accounting remains incomplete.

## Required Metric Lines

```text
Task = RUN_BLACK_BOX_AGENTIC_V1_JAVA_SPRING_BOOT_STABLE_TRACK_BENCHMARK_A3
Benchmark Lineage = JAVA_SPRING_BOOT_STABLE_TRACK_A3_FRESH
A2 Historical Evidence Preserved = YES
A2 Generated Customer Reused = NO
A2 Acceptance Plan Reused = NO
A3 Customer Workspace Fresh = YES
Workflow Codex Class = GENERAL
Configured General Model = gpt-6-astra
Generation Effective Model = gpt-6-astra
Acceptance Adapter Effective Model = gpt-6-astra
Repair Effective Model = NOT_USED
Spark Invocations During A3 = 0
Automatic Spark Fallback = NO
Stable Track = JAVA_SPRING_BOOT
Generated Backend Language = Java 21 target
Generated Backend Framework = Spring Boot 3.5.10
Generated Build System = Maven
Generated Frontend Stack = Vanilla JavaScript + Vite 6.4.1 + nginx
Generated Database = H2 embedded file-backed relational database
Frozen Evidence Contract Valid = YES
Unknown Observability Count = 0
Unconditional BACKEND_API Assignment Observed = NO
Evidence-Strength-Based Stage 3 Routing Observed = NO
Stage 3 Uses Frozen Backend Modality = YES
Stage 4 Uses Frozen Browser Modality = YES
Stage 5 Uses Frozen Visual Applicability = YES
Stage 1 Unconditional BACKEND_API Assignment = NO
First-Shot Maven Test = PASS
First-Shot Maven Package = PASS
First-Shot Frontend Verification = PASS
First-Shot Runtime Startup = PASS
First-Shot Backend Reachable = YES
First-Shot Frontend Reachable = YES
First-Shot Backend Acceptance = 0/21 (0.00%) [NOT_REACHED; proven coverage only]
First-Shot Browser Acceptance = 0/11 (0.00%) [NOT_REACHED; proven coverage only]
First-Shot Overall Required Acceptance = 0/32 (0.00%) [NOT_REACHED; proven coverage only]
First-Shot Visual QA = NOT_REACHED
Initial Customer Findings = 1 [native classification; build-prerequisite ownership disputed]
Repair Rounds Executed = 0
Automatically Repaired Findings = 0
Automatic Recovery = NO
Third Repair Round Executed = NO
Synthetic Revalidation Used = NO
Final Maven Verification = BLOCKED
Final Backend Acceptance = NOT_REACHED
Final Browser Acceptance = NOT_REACHED
Final Visual QA = NOT_REACHED
Final Required Acceptance = 0/32 (0.00%) [NOT_REACHED; proven coverage only]
Required Obligations Unaccounted = 32 [execution evidence; source requirement coverage remains 24/24]
Portable Delivery = NOT_REACHED
Fresh Restore = NOT_REACHED
Restored Maven Verification = NOT_REACHED
Restored Frontend Verification = NOT_REACHED
Restored Runtime Startup = NOT_REACHED
Restored Backend Reachable = NOT_REACHED
Restored Frontend Reachable = NOT_REACHED
Framework Functional Changes During A3 = 0
Domain-Specific Framework Changes During A3 = 0
Customer Generation Master Prompt Changes During A3 = 0
Acceptance Model Changes During A3 = 0
Manual Customer Source Edits During A3 = 0
Manual Acceptance Test/Oracle Edits During A3 = 0
Acceptance Truth Mutations During A3 = 0
Requirements To Validated Java/Spring Boot Demo = NOT_REACHED
Requirements To Verified Portable Delivery = NOT_REACHED
Initial Codex Generation Duration = 589.421 seconds
Acceptance Adapter Generation Duration = 356.806 seconds
Total Repair Codex Duration = 0 seconds
Total Real Validation Duration = 180.211 seconds
Delivery Verification Duration = NOT_REACHED
Framework Functional Patches During A3 = 0
Domain-Specific Framework Rules Added During A3 = 0
Responsive Keyword Routing Patch Added During A3 = NO
Acceptance Criteria Weakened During A3 = NO
Repair Budget Increased During A3 = NO
Model Cascade Added During A3 = NO
Stage 3→Stage 4 State Isolation = NOT_REACHED
Initial Validation Routing = Post-Repair Routing = NOT_EXERCISED [repair not used; frozen contract unchanged]
Initial Whole-App Generation Attempts = 1
Acceptance Adapter Generation Attempts = 1
New Clean Benchmark Attempts = 1
A2 Historical Evidence Mutated = NO
Owned Runtime Cleanup = PASS
First Blocking Owner = FRAMEWORK
First Blocker = REAL_REVALIDATION_MAVEN_PACKAGE_PREREQUISITE_MISSING
```

## Artifacts And Next Action

- [A3 machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/java-spring-boot-stable-track-benchmark-a3-result.json)
- [Frozen requirements](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/requirements/requirements.md)
- [Ambiguity review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/requirements/ambiguity-review.json)
- [Stage 1 plan and routing summary](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/stage1/stage1-execution-result.json)
- [First-shot engineering record](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/first-shot-engineering-result.json)
- [Native Stage 2 result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/stage2/stage2-generation-result.json)
- [Independent Maven package](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/stage2/independent-maven-package-result.json)
- [Independent HTTP probes and owned cleanup](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/stage2/independent-http-runtime-result.json)
- [Adapter contract validation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/adapter-generation/contract-validation-result.json)
- [Integrity and cleanup](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/immutability-and-cleanup-result.json)
- [Timing](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a3-20260905T044406Z/timing.json)

Recommended next action, not executed:

`DIAGNOSE_BLACK_BOX_AGENTIC_V1_MAVEN_PACKAGE_REVALIDATION_CONTRACT`

Bound it to reconstructing packaged Maven artifacts in fresh verification workspaces, declared customer-test prerequisites, and ownership of the observed missing-JAR failure. Preserve A3 and do not weaken customer tests or reuse a stale JAR to manufacture acceptance.

BLACK-BOX AGENTIC V1 JAVA/SPRING BOOT STABLE TRACK BENCHMARK A3 BLOCKED
