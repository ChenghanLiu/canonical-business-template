# General Codex Switch And Java/Spring Boot Benchmark A2

Phase A Status = PASS
Phase B Status = BLOCKED
First Blocking Owner = FRAMEWORK
First Blocker = STAGE1_STAGE3_BROWSER_VISUAL_OBLIGATION_CONTRACT_MISMATCH

The general-model switch is implemented and live-verified. One fresh Java benchmark passed generation, independent Maven test/package, frontend build, seven customer tests, and Docker startup/cleanup. It stopped during acceptance-adapter contract inspection, before business acceptance. No repair, delivery, or second benchmark was attempted.

## Phase A - Provider Model Switch

### Selection And Scope

Historical Benchmark A blocked when acceptance-adapter generation hit the Spark-specific provider limit. It also contained a generated Java compilation defect. That benchmark and its customer were not resumed, repaired, or modified. No quota diagnosis was performed in this task.

Spark was selected through the user-global Codex configuration, not a Spark literal in the black-box production provider. The shared invocation omitted a model argument and inherited `model = "gpt-5.3-codex-spark"` from `~/.codex/config.toml`.

Installed CLI `0.153.0` supports explicit model selection. The installed account model catalog listed `gpt-6-astra`; the live smoke subsequently confirmed it. Explicit CLI flags take precedence over lower-level configuration. See the official [Codex configuration documentation](https://learn.chatgpt.com/docs/config-file/config-basic) and [Codex model documentation](https://learn.chatgpt.com/docs/models).

The only changed existing production file in Phase A is [boundary.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:90). Its shared `configured_codex_model()` uses `CODEX_MODEL`, defaulting to `gpt-6-astra`. The shared command builder passes the result through `exec --model`. Generation, run-local adapter generation, and the existing repair provider all use this builder.

- Invalid model identifiers, Spark selections, malformed existing model catalogs, and selections absent from an existing account catalog fail clearly.
- If no cached catalog exists, the explicit model still reaches the CLI, which remains the availability authority. There is no automatic fallback or model cascade.
- Managed ChatGPT authentication, `--ask-for-approval never`, `workspace-write`, and the exact writable working directory are preserved.
- No Master Prompt content, acceptance semantics, finding contract, repair budget, delivery behavior, or backend language verifier was changed for the model switch.
- The provider documentation and fourteen focused tests were added. Pre-existing dirty worktree changes were preserved; they are not attributed to this task.

### Verification

| Check | Result |
| --- | --- |
| Exact active repository | Verified |
| `git fsck --full` | PASS |
| `git diff --check` | PASS |
| Focused provider tests | 14 PASS |
| Stage 1 regressions | 16 PASS |
| Stage 2 regressions | 140 PASS |
| Stage 3 regressions | 19 PASS |
| Stage 4 regressions | 24 PASS |
| Stage 5 regressions | 20 PASS |
| Stage 6 regressions | 46 PASS |
| Stage 7 regressions | 30 PASS, 1 existing opt-in live-delivery skip |
| Full regression total | 295 PASS, 1 skipped, 105.648 seconds |
| Tiny real provider smoke | Exactly 1 invocation, PASS, 8.966 seconds |
| Effective smoke model | `gpt-6-astra` |
| Smoke artifact | Exact `GENERAL_CODEX_PROVIDER_SMOKE_OK` line and final newline |

The live smoke wrote only the requested project artifact. Codex itself registered the new workspace in its global trust list. Across the smoke and A2, the only global configuration differences were three native CLI workspace-trust registrations. The user-global model/authentication settings were not edited. The workflow explicitly overrides the remaining global Spark model setting.

Confinement evidence comprises the native sandbox command/header, exact customer or adapter writable directory, symlink checks, and protected project/input hashes. The standard CLI sandbox also exposes temporary directories and maintains its own state; this is not a claim that the CLI makes no infrastructure writes outside the project.

### Phase A Answers

1. Benchmark A blocked on the Spark provider during adapter generation; its Java defect remains historical evidence.
2. Spark was inherited from user-global configuration because the workflow supplied no explicit model.
3. The configured general model is `gpt-6-astra`.
4. Spark is no longer the workflow default, although the unrelated global setting is preserved.
5. Generation uses the shared general-model configuration, proven by focused tests and A2's live header.
6. Adapter generation uses it, proven by focused tests and A2's live header.
7. Repair uses the same builder, proven by focused invocation tests. No live repair was reached in A2.
8. The one real general-model smoke passed.
9. Existing technical confinement was preserved.
10. Unrelated framework semantics were not changed.

## Phase B - Java/Spring Boot Benchmark A2

### Fresh Lineage

Benchmark ID: `java-spring-boot-stable-track-benchmark-a2-20260905T031546Z`

Domain: Ceramics Studio Firing Queue, with MEMBER and STAFF accounts, firing-program CRUD, owned requests, forward status transitions, cancellation, authorization, persistence, navigation, search, and responsive presentation.

One bounded ambiguity review preceded Stage 1. All 20 required requirements were accounted for in 20 frozen obligations: 20 backend-selected, 19 browser-selected, six negative, and one visual obligation. There were zero blocking ambiguities and zero unaccounted required requirements at freeze. These are plan-accounting counts, not passing business-acceptance counts.

The current UI Design Brief and compiled Master Generation Prompt were used. No manual generation-prompt bypass, recursive result-file search, reused customer source, or second initial generation occurred.

| Artifact | Identity |
| --- | --- |
| Requirements SHA-256 | `ffe0f3914d420f00c86150c57620f53d48d4373efe675fc0565e2d08d5ff30e0` |
| Acceptance Plan file SHA-256 | `c5da8b2b00ba61b063d99590edfe52a16a0fc282dff6f58fdde09b116cb510fb` |
| Compiled Master Prompt SHA-256 | `602e85a58861fdd0dc651b6a33f71b4606a4cb178578e7f647c76beb5208223e` |
| Initial and final customer source hash | `8ab95039a7663abe9abc81dd6972bc42f7371d8e2105ef94a4bf34c71fbd50e7` |
| Initial and final functional source hash | `1b95520796dbb563c6488b3cde26f4f3241c35b852adeeb4ffc305d589078d95` |

### Preflight And Build Results

Docker version, Docker listing, Compose version, Codex CLI, managed ChatGPT login, Java, Maven, and Node checks passed. Chromium 151 launched successfully. The one-off preflight harness initially compared two different heading literals; its original failed output is preserved, and the corrected single-label probe passed before requirements creation and customer generation. This was not a framework patch or a customer/acceptance rerun.

The generated stack is Java 21 target, Spring Boot 3.5.10, Maven, React 19.2.8, Vite 6.4.1, nginx, and PostgreSQL 17. Host Maven used JDK 25.0.2; the fresh Docker Maven builder used Java 21 and compiled/tested/packaged source independently. No Python customer verification ran.

| Independent check | Result | Duration |
| --- | --- | --- |
| Initial Codex generation | PASS, `gpt-6-astra` | 437.657 s |
| Canonical generation-result schema and identity | PASS | Recorded in native Stage-2 result |
| `mvn test` | PASS | 6.161 s |
| `npm run build` | PASS | 1.199 s |
| Native customer-test command | PASS, seven unique test cases | 5.148 s |
| Docker build/start/list/owned cleanup | PASS | 46.568 s |
| Separate `mvn package` | PASS, seven test cases | 6.189 s |
| Acceptance-adapter generation | Invocation PASS, explicit contract blockers | 564.125 s |

The native customer-test result's `count = 1` denotes one test command, not one test case. Surefire reports confirm six workflow cases and one persistence case, with zero failures, errors, or skips. Repeated Maven executions do not increase the unique case count.

The generation agent truthfully reported that its sandbox-local runtime attempts were denied. The independent Docker startup later passed. However, the current Stage-2 implementation derives its reachability booleans from `docker compose ps`, not HTTP probes. Backend/frontend HTTP reachability remains NOT_PROVEN because the benchmark stopped before the independently probing acceptance runtime. Container startup is not presented as functional acceptance.

The initial supplemental model-header regex was over-escaped and yielded a null field. The raw log was preserved; [execution-header-evidence.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage2/execution-header-evidence.json) records the literal observed `model: gpt-6-astra` header without changing any source or oracle.

### First Blocker And Stop

The first confirmed blocker was found through read-only inspection of the frozen plan, current framework contract, and generated adapter. It is not a live Stage-3 failure and not a Java compilation or provider failure.

1. [compiler.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:173) starts every obligation's evidence list with `BACKEND_API`, including the responsive presentation requirement.
2. [Stage-3 selection](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:70) therefore includes the entire browser logout/refresh, navigation, and visual obligations. Its [execution contract](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:142) supplies a backend URL and is documented as backend/API-only.
3. The generated adapter explicitly refuses to label successful API reads as proof of browser behavior for `ACC-002`, `ACC-018`, and `ACC-020`. It preserves real API assertions but contains explicit FRAMEWORK/BLOCKED branches for the unprovable browser portions.

`ACC-020` is the clearest case: browser geometry, viewport behavior, labels, loading/error presentation, and input retention cannot be established by unrelated backend responses. Stage-specific responsibility for mixed obligations and the unconditional backend evidence assignment require bounded diagnosis. Neither was changed here.

The stop was recorded at `2026-09-05T03:37:05.198593+00:00`. The already-running adapter invocation was allowed to finish emitting its evidence; no further acceptance, repair, or delivery stage started. Nineteen generated adapter files are preserved with hashes. Their manifests cover the selected IDs and their context passes shape checks, but those facts do not establish business acceptance.

The generated package also lists other unexecuted interface/contract limitations, including authenticated readiness. Those observations are preserved in its result rather than promoted into live test outcomes or additional repair tasks. The confirmed framework blocker prevents a customer repair attempt in this run.

### Phase B Answers

| Question | Answer |
| --- | --- |
| Fresh domain | Ceramics Studio Firing Queue |
| Requirements / obligations | 20 / 20 |
| Java/Spring Boot/Maven generated | YES |
| First-shot Maven test/package | PASS / PASS |
| Runtime | Docker startup PASS; HTTP readiness NOT_PROVEN |
| General-model adapter generation | PASS invocation; explicit contract blockers |
| First-pass business acceptance | NOT_REACHED |
| Initial canonical customer findings | 0; no functional pass inferred |
| Repair rounds | 0 |
| Real repair/revalidation convergence | NOT_REACHED |
| Final required acceptance | NOT_REACHED |
| Portable delivery | NOT_REACHED |
| Fresh restore | NOT_REACHED |
| Framework functional changes during A2 | 0 |
| Manual customer/oracle edits | 0 / 0 |
| Requirements to validated demo | NOT_REACHED |
| Requirements to verified delivery | NOT_REACHED |

Stage 3, Stage 4, Stage 5, Stage 6, and Stage 7 are NOT_REACHED. Stage 3-to-4 state isolation is NOT_REACHED. Visual evidence and the single-system diversity collector were generated as executables but not executed. Cross-domain diversity was neither required for one system nor claimed.

### Integrity, Cleanup, And Timing

- All 670 A2-baseline framework files were unchanged. The requested combined report is the only subsequently added top-level report artifact, not a functional framework change.
- All 11 frozen input files and all 19 generated adapter files were unchanged. Initial and final customer file maps match exactly.
- All 11 historical snapshots, including Benchmark A and R1-R5 lineage/customer artifacts, were unchanged.
- Owned project `bb_stage2_44519_javaspringbootstabletrac` was cleaned up. Final Docker queries found no owned containers, volumes, or networks. The three pre-existing unrelated containers remained running.
- Requirements started at `2026-09-05T03:17:17.628256+00:00`; evidence closure was `2026-09-05T03:40:51.245547+00:00`.
- Requirements to first blocker: 1187.570 seconds. A2 wall-clock through evidence closure: 1413.617 seconds, or 23 minutes 33.617 seconds. Report-authoring time and Phase A are excluded from this A2 interval.
- Independent build/test/runtime command time: 65.265 seconds. Stage-3/4/5 execution time: zero, with their outcomes NOT_REACHED. Repair time: zero. Delivery verification: NOT_REACHED.

## Required Metric Lines

```text
Workflow Default Codex Class = GENERAL
Spark Required For Production Workflow = NO
Automatic Spark Fallback = NO
Configured General Codex Model = gpt-6-astra
Generation Effective Model = gpt-6-astra
Acceptance Adapter Effective Model = gpt-6-astra
Repair Effective Model = NOT_USED
Spark Invocations During Benchmark A2 = 0
General Codex Provider Smoke Executed = YES
General Codex Provider Smoke = PASS
Effective Smoke Model Is Spark = NO
Managed Authentication Preserved = YES
Technical Confinement Preserved = YES
Stable Track = JAVA_SPRING_BOOT
Generated Backend Language = Java 21 target
Generated Backend Framework = Spring Boot 3.5.10
Generated Build System = Maven
Generated Frontend Stack = React 19.2.8 + Vite 6.4.1 + nginx
Generated Database = PostgreSQL 17
First-Shot Maven Test = PASS
First-Shot Maven Package = PASS
First-Shot Frontend Verification = PASS
First-Shot Runtime Startup = PASS
First-Shot Backend Acceptance = NOT_REACHED
First-Shot Browser Acceptance = NOT_REACHED
First-Shot Overall Acceptance = NOT_REACHED
First-Shot Visual QA = NOT_REACHED
Initial Customer Findings = 0
Repair Rounds Executed = 0
Repair Used General Codex = NOT_USED
Automatically Repaired Findings = 0
Third Repair Round = NO
Synthetic Revalidation = NO
Final Maven Verification = PASS
Final Backend Acceptance = NOT_REACHED
Final Browser Acceptance = NOT_REACHED
Final Visual QA = NOT_REACHED
Final Required Acceptance = NOT_REACHED
Portable Delivery = NOT_REACHED
Fresh Restore = NOT_REACHED
Restored Maven Verification = NOT_REACHED
Restored Backend Reachable = NOT_REACHED
Restored Frontend Reachable = NOT_REACHED
Framework Functional Changes During A2 = 0
Domain-Specific Framework Changes During A2 = 0
Manual Customer Source Edits During A2 = 0
Manual Acceptance Test/Oracle Edits During A2 = 0
Acceptance Truth Mutations During A2 = 0
Requirements To Validated Java/Spring Boot Demo = NOT_REACHED
Requirements To Verified Portable Delivery = NOT_REACHED
Initial Codex Generation Duration = 437.657 seconds
Acceptance Adapter Generation Duration = 564.125 seconds
Total Repair Codex Duration = 0 seconds
Total Real Validation Duration = 65.265 seconds (independent build/test/runtime checks; business acceptance NOT_REACHED)
Delivery Verification Duration = NOT_REACHED
Quota-Specific Business Logic Added = NO
Spark-Specific Customer Logic Added = NO
Model-Routing DSL Added = NO
Automatic Model Cascade Added = NO
Custom Domain Rules Added = 0
Java Business DSL Added = NO
Acceptance Criteria Weakened = NO
Master Prompt Changes During A2 = 0
Stage 3-to-Stage 4 State Isolation = NOT_REACHED
Owned Runtime Cleanup = PASS
New Clean Benchmark Attempts = 1
```

## Evidence

- [Phase A machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/general-codex-provider-switch-result.json)
- [Live general-model smoke](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/general-codex-provider-switch-20260905T030733Z/provider-smoke-result.json)
- [Full regression results](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/general-codex-provider-switch-20260905T030733Z/full-regression-result.json)
- [A2 machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/java-spring-boot-stable-track-benchmark-a2-result.json)
- [Native Stage-2 result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage2/stage2-generation-result.json)
- [Independent Maven package](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/stage2/independent-maven-package-result.json)
- [Adapter invocation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/adapter-generation/invocation.json)
- [Generated adapter contract result](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/acceptance-adapters/adapter-generation-result.json)
- [First blocker](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/first-blocker.json)
- [Immutability and owned cleanup](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a2-20260905T031546Z/immutability-and-cleanup-result.json)

## One Next Action

`DIAGNOSE_BLACK_BOX_AGENTIC_V1_STAGE1_STAGE3_EVIDENCE_ROUTING_CONTRACT`

Bound the diagnosis to how Stage 1 selects evidence and how Stage 3 accounts for browser-only and mixed obligations. Use the preserved A2 plan and adapters to determine stage responsibility without weakening requirements, adding domain rules, or treating API reads as UI proof. This recommendation was not executed. Benchmark B was not started.

GENERAL CODEX SWITCH + JAVA/SPRING BOOT STABLE TRACK BENCHMARK A2 BLOCKED
