# Java/Spring Boot Stable Track Benchmark A

Benchmark A = BLOCKED
Classification = BLOCKED_BY_ENVIRONMENT
First Blocking Owner = ENVIRONMENT
First Blocker = CODEX_SPARK_USAGE_LIMIT_DURING_ACCEPTANCE_ADAPTER_GENERATION
Current Stabilization Scope = JAVA_SPRING_BOOT_FULL_STACK
Python Backend Stable Track = DEFERRED
Node Backend Stable Track = DEFERRED
Target = VALIDATED_PORTABLE_FULL_STACK_DEMO

## Top Summary

| Question | Measured answer |
| --- | --- |
| Fresh domain | Archive Reading-Room Retrieval Desk: Researcher, Archivist, Desk Officer |
| Requirements / obligations | 20 required requirements / 20 required obligations; 20 backend, 16 browser, 7 negative; categories overlap |
| Java/Spring Boot/Maven constraint obeyed | YES: Java 21, Spring Boot 3.3.5, Maven |
| Frontend / database | React + TypeScript + Vite + NGINX / PostgreSQL 16 |
| First-shot Maven test / package | FAIL / FAIL: missing ResponseEntity import in customer controller |
| First-shot runtime | FAIL: Docker backend image compilation hit the same customer error |
| First-pass backend acceptance | NOT_REACHED; zero of 20 obligations proven, not a measured functional pass rate |
| First-pass browser acceptance | NOT_REACHED; zero of 16 obligations proven |
| Overall first-pass acceptance | NOT_REACHED; zero of 20 unique obligations proven |
| First-shot Visual QA | NOT_REACHED |
| Repair rounds | 0; required repair could not start without completed frozen adapters |
| Findings automatically resolved | 0; three original native customer findings remain |
| Final acceptance 100% | NO; acceptance was not executed |
| Portable delivery | NOT_REACHED |
| Fresh restore | NOT_REACHED |
| Framework functional changes | 0 |
| Domain-specific framework changes | 0 |
| Manual customer edits | 0 |
| Requirements-to-validated-demo time | NOT_REACHED |
| Requirements-to-delivery time | NOT_REACHED |
| Final verdict | BLOCKED by Codex Spark provider quota, not two-round customer repair exhaustion |

Exactly one whole-app generation ran. A separate, single Codex invocation for independent acceptance-adapter generation stopped with a provider usage-limit error. It was not a second whole-app generation. No model switch, reset credit, adapter retry, framework patch, manual customer fix, repair round, Benchmark B, or delivery was performed.

## First Failure And Stopping Blocker

The first observed application failure was a genuine customer compilation error, not a JDK or Maven compatibility problem. [CatalogueController.java](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/customer/backend/src/main/java/com/archive/readingroom/controller/CatalogueController.java:47) uses ResponseEntity at lines 47 and 49 but does not import org.springframework.http.ResponseEntity. Both host Maven and Docker's Java 21 Maven build reported the missing symbol.

Native Stage 2 produced three unchanged canonical CUSTOMER_CODE findings:
- stage2:backendBuild
- stage2:customerTests
- stage2:runtimeStartup

These were eligible for Stage 6. The benchmark continued to prepare the frozen independent acceptance dependencies required by the real revalidator. It did not stop merely because customer code failed.

The first non-customer stopping blocker was the acceptance-adapter Codex invocation: exit code 1 after 135.122 seconds, with the following exact stderr message:

> ERROR: You've hit your usage limit for GPT-5.3-Codex-Spark. Switch to another model now, or try again at Sep 5th, 2026 2:01 AM.

The message appears at [codex-stderr.log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/adapter-generation/codex-stderr.log:13900). The CLI's displayed retry time is preserved verbatim, not independently verified or timezone-normalized. No automatic retry or model switch followed. [Invocation evidence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/adapter-generation/invocation.json) records FAIL and unchanged framework/customer/frozen-input hashes.

Seven partial adapter files remain preserved: six JSON manifests/rules and one empty temporary file. No executable adapter, context.json, or adapter-generation-result.json was emitted. No complete adapter set was frozen for execution. Consequently Stage 3/4/5, state isolation, and real Stage 6 could not run. This is an ENVIRONMENT / CODEX_PROVIDER_QUOTA blocker; it does not prove a generic framework defect.

## Preflight And Frozen Baseline

Exact pwd = /Users/liuchenghan/Developer/canonical-business-template-blackbox
Git HEAD = d9956722b77581997c9cd4256199bb6bfe04b8c6
git fsck --full = PASS
git diff --check = PASS
Docker version = PASS, Engine 28.3.3
docker ps = PASS
Docker Compose version = PASS, v2.39.2-desktop.1
Codex CLI = 0.153.0
Managed ChatGPT auth = PASS, Logged in using ChatGPT
Real Playwright/Chromium preflight = PASS, Chromium 151.0.7922.34
java -version = OpenJDK Corretto 21.0.8
mvn -version = Maven 3.9.12 using Homebrew Java 25.0.2
Node = v25.1.0
Disk / customer-root / delivery-root preflight = PASS
Current Regression Baseline = 281 PASS, 1 existing opt-in skip, 282 total

The generated Maven project targets release 21. Maven reached actual Java compilation and reported customer source errors; no Java compatibility blocker was observed. Python was used for the framework's existing orchestration only, never as the customer backend/runtime.

The recorded regression baseline is [full-regression-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/static-frontend-shared-contract-fix-smoke-20260905T022900Z/full-regression-result.json). Its previously verified source baseline is unchanged. No ceremonial full-suite rerun occurred during Benchmark A. Existing shared frontend verifier changes were already present and preserved.

Preflight auth readiness proved login, not available model quota for the entire benchmark. Docker, JDK, Maven and browser environment checks passed before the later provider limit.

## Requirements, Freeze And Generation

Fresh requirements and one bounded ambiguity review were created before the clock. Named destinations, prohibited role destinations, ownership rules, exact allowed transitions, failure-state preservation, queue predicates, required fields, persistence and responsive widths are explicit.

Stage 1 = PASS
Required Requirement Accounting = 20/20
Unaccounted Required Requirements = 0
Blocking Ambiguities = 0
Ambiguity Review Completed = YES
Initial Whole-App Generation Attempts = 1
UI Design Brief Generated = YES
Current Compiled Master Prompt Used = YES
Master Prompt Functional Changes = 0
Manual Prompt Bypass = NO
Canonical generation-result.json Schema / Workspace / Prompt Identity = PASS
Recursive Result-File Search = NO

The current compiler's technical input carried Java + Spring Boot + Maven, Java 21 compatibility, a relational database, and project-scoped Docker resources with dynamically allocated loopback host ports. No prompt module or production framework rule changed.

The generated result's self-reported build fields are not independent proof. Its notes explicitly said builds/runtime had not been executed by the generation agent. Independent verifiers then determined the actual results.

## First-Shot Engineering

| Check | Actual result | Duration |
| --- | --- | --- |
| Initial Codex app generation | PASS | 80.045 s |
| Stage 1 compile/freeze | PASS | 0.016 s |
| UI brief / prompt compilation | PASS | 0.007 s |
| Native host Maven test | FAIL at main-source compilation | 7.212 s |
| Independent host Maven package | FAIL at same compilation | 2.329 s |
| Shared frontend verifier | PASS, NPM, applicable build PASS | 6.521 s |
| Customer-test entrypoint | FAIL before tests; one Maven command, zero generated test source files, zero executed test cases | Included in native Stage 2 |
| Native Docker runtime attempt and cleanup | FAIL compiling backend image; cleanup PASS | 72.803 s |
| Native Stage 2 total | FAIL | 169.383 s |
| Independent adapter Codex generation | FAIL, provider quota | 135.122 s |

Dependency downloads succeeded. The Docker backend build also completed mvn -q -DskipTests dependency:go-offline before the package compilation failed. The frontend production build succeeded both through the shared host verifier and inside the Docker build. No live backend/frontend reachability was established; there were no started application containers to probe.

Dynamic host-port configuration was generated as requested. No host-port collision occurred. The native Stage 2 lifecycle was used unchanged, including its limitation that a successful docker compose ps would not itself prove HTTP readiness. This attempt failed before that distinction could grant any false reachability claim.

Stage 3 = NOT_REACHED
Stage 4 = NOT_REACHED
Stage 3->Stage 4 State Isolation = NOT_REACHED
Stage 5 = NOT_REACHED
Stage 6 = BLOCKED_BEFORE_FIRST_REPAIR
Stage 7 = NOT_REACHED

## Acceptance And Repair Accounting

All 20 unique obligations are explicitly recorded as prerequisite-blocked in [initial-quality-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/initial-quality-result.json). The 16 browser obligations overlap the 20 backend obligations; the overall denominator is 20, not 36.

Zero proven obligations is a coverage statement, not a measured 0% business-test success rate. Machine functional percentages are null with NOT_REACHED/BLOCKED status. No synthetic Stage 3/4/5 result or PASS callback was created.

Initial Customer Findings = 3
Repair Rounds = 0
Automatically Resolved Findings = 0
Remaining Original Customer Findings = 3
Automatic Recovery = NO
Real Stage 6 Repair Executed = NO
Repair = BLOCKED_BY_ENVIRONMENT
Third Repair Round = NO
Synthetic Revalidation = NO
Repair Result Alone Granted PASS = NO
Regression Introduction Measurement = NOT_REACHED

Per-round Codex duration, changed files, Maven rebuild, runtime recreation, Stage 3/4/5, resolved/remaining findings, and regressions are NOT_REACHED because no repair round executed. The maximum remained two. The compile defect was not manually fixed.

## Identity And Immutability

| Artifact | SHA-256 |
| --- | --- |
| Framework baseline / pre-report final tree | 3f557defe036ada9f9d9039ba2cf8f339db759bc43534082390453c3954afbb2 |
| Requirements | 2ab6e7971629d1a69e2853b72fd0e4f5793a06793e9c23613172bed981f8062c |
| Acceptance Plan | 4099ca52ca4ba1643e6eb7c313522d15482322185857fac0b22abd15a1093b0e |
| Coverage matrix | f9272286b29e27026cdef154f6429c8073765449076ddc2aab759b0d6d7b7818 |
| Compiled prompt identity | 322ad56f84aaab5a79226974839a9b701f354e73bd4eeb224d2a49e07ba1ca4f |
| Compiled prompt file | 8083990dd194c44ab36617990c416ad125b234edf418afeb94bae09fad4bde10 |
| Initial functional customer source | b7cea7508ef1e7af3c3785ac60f689096caf3e4b65336bc2f4227c65321ad6f6 |
| Final retained functional source, NOT ACCEPTED | 1fc1cadbb5e259056978d4415b521cdd3318dc41101b7d699a5f19e07daa41c8 |

All 666 baseline framework files and 11 frozen requirements/acceptance/prompt files remain unchanged. R1-R5 run artifacts and available associated customer snapshots remain unchanged, including the blocked Python R5 lineage. No legacy Desktop/iCloud repository was used.

The only functional-source inventory addition after generation is frontend/package-lock.json, created by the native npm install. No previously generated source file changed. The final retained source is not accepted or delivered. No delivery archive/hash exists.

Native generation and adapter-generation confinement used workspace-write at their exact separate working directories. The CLI also lists standard /tmp and $TMPDIR writable roots. Protected project hashes and recorded actions show zero observed out-of-root project writes, not a universal OS-level write trace. Build-tool cache writes by independent Maven/npm are not claimed to be agent writes.

Generation Agent Writable Root = Exact Customer Workspace
Repair Agent Writable Root = Exact Customer Workspace
Repair Agent Invocation = NOT_REACHED
Acceptance Adapter Agent Writable Root = Exact Separate Acceptance Adapter Workspace
Successful Out-Of-Root Writes = 0
Framework Writes By Codex = 0
Frozen Acceptance Writes By Codex = 0

The three zero-write lines refer to observed protected-project writes with the qualification above. This report and new run-local evidence are authorized report artifacts, not functional framework modifications.

## Benchmark Input Caveats

1. The supplemental frozen stage1/accounting.json used a nonexistent evidence key when counting negative obligations and recorded zero. The authoritative frozen Acceptance Plan correctly records seven. The original supplemental artifact was not rewritten; [acceptance-scale.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/acceptance-scale.json) records the erratum. No requirement or obligation was changed.
2. The adapter-generation prompt requested diversityRequired=true while collecting one actual system. The existing RealAcceptanceRevalidator requires at least two systems for a required cross-system comparison. This is an unexecuted benchmark-input inconsistency, not a proven framework defect. No context was emitted, no comparison ran, no second domain was invented, and the prompt was not patched or rerun. The actual stopping error was the CLI quota message.

## Cleanup

Owned Compose Project = bb_stage2_36870_javaspringbootstabletrac
Owned Runtime Cleanup = PASS
Remaining Owned Containers = 0
Remaining Owned Volumes = 0
Remaining Owned Networks = 0
Global Docker Prune = NO
Unrelated Services Stopped = 0

The unrelated food_retail_redis, pet_system_frontend and pet_system_backend containers remained running on their original ports. Native cleanup ran once. No extra runtime was started after the blocker. Downloaded images/build cache remain; no global image cleanup was attempted.

## Timing

Benchmark clock started immediately before Stage 1: 2026-09-05T02:38:01.070253+00:00.
It stopped when the adapter invocation returned the quota blocker: 2026-09-05T02:44:52.034545+00:00.

Total Wall-Clock Duration = 410.964 seconds (6 minutes 50.964 seconds)
Initial Codex Generation Duration = 80.045 seconds
Acceptance Adapter Codex Duration = 135.122 seconds
Total Repair Codex Duration = 0 seconds
Total Real Revalidation Duration = 0 seconds
Delivery Verification Duration = NOT_REACHED
Requirements To Validated Java/Spring Boot Demo = NOT_REACHED
Requirements To Verified Portable Delivery = NOT_REACHED

Preflight, requirements writing, post-stop evidence audit and report writing are outside this requested benchmark clock. Neither product milestone was achieved.

## Required Outcome Lines

Stable Track = JAVA_SPRING_BOOT
Generated Backend Language = Java
Generated Backend Framework = Spring Boot 3.3.5
Generated Build System = Maven
Generated Frontend Stack = React + TypeScript + Vite + NGINX
Generated Database = PostgreSQL 16

First-Shot Maven Test = FAIL
First-Shot Maven Package = FAIL
First-Shot Frontend Verification = PASS
First-Shot Runtime Startup = FAIL
First-Shot Backend Acceptance = 0/20 (0%)
First-Shot Browser Acceptance = 0/16 (0%)
First-Shot Overall Acceptance = 0/20 (0%)
First-Shot Visual QA = NOT_REACHED

The three percentage lines immediately above are proven-coverage accounting only. Actual functional acceptance execution and rates are NOT_REACHED, not measured 0% success.

Final Maven Verification = FAIL
Final Backend Acceptance = BLOCKED
Final Browser Acceptance = BLOCKED
Final Visual QA = BLOCKED
Final Required Acceptance = 0/20 (0%)

Final percentage likewise denotes zero proven coverage, not executed functional acceptance.

Portable Delivery = NOT_REACHED
Fresh Restore = NOT_REACHED
Restored Maven Verification = NOT_REACHED
Restored Backend Reachable = NOT_REACHED
Restored Frontend Reachable = NOT_REACHED

Framework Functional Changes = 0
Domain-Specific Framework Changes = 0
Manual Customer Source Edits = 0
Manual Acceptance Test/Oracle Edits = 0
Acceptance Truth Mutations = 0

Python Customer Runtime Used = NO
Node Backend Used = NO
Java/Spring Boot Stable Track Constraint Satisfied = YES
Stable Track Constraint Violation = NO
Cross-Language Generalization Evaluated = NO
Python R5 Blocker Addressed In This Task = NO

Framework Functional Patches During Benchmark A = 0
Domain-Specific Framework Rules Added = 0
Java Business DSL Added = NO
Spring Route/DTO DSL Added = NO
Generated Source Semantic Scanner Added = NO
Acceptance Criteria Weakened = NO
Repair Budget Increased = NO

## Resume-Relevant Measured Outcomes

One fresh full-stack application in one business domain was generated and benchmarked, but no full-stack application was validated or delivered. The run froze 20 requirements into 20 obligations, passed frontend verification, exposed a Java customer compilation defect, then stopped on provider quota while preparing independent adapters. First/final functional acceptance, automatic recovery, and delivery time remain unmeasured. The regression count below is the preserved entering baseline, not tests rerun for this customer.

Resume Metric: Applications Benchmarked = 1
Resume Metric: Business Domains Benchmarked = 1
Resume Metric: Requirements = 20
Resume Metric: Acceptance Obligations = 20
Resume Metric: First-Pass Acceptance = NOT_REACHED
Resume Metric: Final Acceptance = NOT_REACHED
Resume Metric: Repair Rounds Required = NOT_REACHED
Resume Metric: Automatically Repaired Findings = NOT_REACHED
Resume Metric: Automatic Recovery = NOT_REACHED
Resume Metric: Requirements-To-Validated-Demo Time = NOT_REACHED
Resume Metric: Requirements-To-Portable-Delivery Time = NOT_REACHED
Resume Metric: Framework Changes = 0
Resume Metric: Domain-Specific Framework Changes = 0
Resume Metric: Manual Customer Code Edits = 0
Resume Metric: Regression Tests = 281

## Evidence And Next Action

- [Machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/java-spring-boot-stable-track-benchmark-result.json)
- [First blocker](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/first-blocker.json)
- [Preflight](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/preflight/preflight-result.json)
- [Initial generation / native Stage 2](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/stage2/stage2-generation-result.json)
- [Independent Maven package](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/stage2/independent-maven-package.json)
- [Adapter invocation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/adapter-generation/invocation.json)
- [Immutability and cleanup](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/immutability-and-cleanup-result.json)
- [Exact preflight and generation commands](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/preflight/execution-provenance.json)
- [Subsequent exact commands](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a-20260905T023615Z/post-stage2-execution-provenance.json)

Recommended Next Action = DIAGNOSE_BLACK_BOX_AGENTIC_V1_CODEX_PROVIDER_QUOTA_READINESS

This recommendation is diagnosis of the first stopping blocker only. It has not been executed. No general Java-track stability claim or A/B/C aggregate is justified by this blocked run.

BLACK-BOX AGENTIC V1 JAVA/SPRING BOOT STABLE TRACK BENCHMARK A BLOCKED
