# Benchmark B Rich Chinese Demo: BLOCKED

**First blocking owner: FRAMEWORK. First blocker: FRAMEWORK_STAGE1_ZH_CN_OBSERVABILITY_UNSUPPORTED.**
One fresh benchmark stopped at Stage 1. No customer was generated, repaired or
delivered. A failed freeze manifest is preserved; it is not an accepted frozen plan.

## Top Summary

1. Fully Chinese UI generated? **No: generation was not reached.**
2. Product/domain? Requested **社区运动中心管理平台 / 社区运动场馆与器材预约管理系统**; no product implementation exists.
3. Roles? Three specified: 居民会员、场馆工作人员、系统管理员; implemented role behavior unmeasured.
4. Modules? Four specified: 场馆、器材、预约与履约、角色工作台; none generated.
5. Requirements/obligations? **47 required Chinese source requirements; 0 emitted obligations; 47 unaccounted. No valid frozen denominator.**
6. Initial demo data? Not generated. Targets: at least four users, three venues, three equipment types and 10-20 reservations.
7. Visible workflow states? Not observed. Four seed states required, within six explicit legal states.
8. Web images acquired? Zero; acquisition was not reached.
9. Providers? None selected or contacted for image acquisition.
10. Required images localized? Not reached, not claimed PASS.
11. AI image generation? Zero invocations/images.
12. First-shot engineering? Not reached; no Maven customer build, frontend build or customer runtime.
13. API acceptance? Not reached.
14. Browser acceptance? Not reached.
15. Overall acceptance? Not reached; neither 0/0 nor 100% is meaningful here.
16. Visual QA? Not reached. The environment-only Chromium check is not product QA.
17. Repair rounds? Zero. A framework blocker is ineligible for customer repair.
18. Final acceptance? Not reached; **benchmark BLOCKED**, not customer FAIL.
19. Portable delivery? Not reached.
20. Fresh restore? Not reached.
21. Framework changes? Zero functional/domain-specific changes.
22. Manual customer edits? Zero; manual acceptance edits and truth mutations also zero.
23. Time to validated demo? Not reached.
24. Time to delivery? Not reached.
25. Complexity versus A8? Broader intended scope and 47 versus 23 source requirements; generated complexity and performance cannot be compared.
26. Verdict? **BLOCKED at native Chinese requirement evidence routing.**

## First Blocker

The first requirement is an observable login behavior:

> 用户可以使用正确的用户名和密码登录，系统返回该账户的身份、中文姓名及唯一角色。角色仅有居民会员、场馆工作人员、系统管理员。

[Source REQ-001](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/requirements/requirements.md:9).
The native compiler extracted all 47 source requirements and recognized Chinese
business-action wording, but emitted zero obligations. Native status and freeze
status are both `NEEDS_REQUIREMENT_CLARIFICATION`; every requirement received an
unresolved-observation ambiguity. Human bounded review found explicit permissions,
state transitions, availability rules and observable outcomes before compilation.

The concrete limitation is in
[observability.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/observability.py:10):
`MODAL` includes only English cannot/can/may/must/should, and `CLAUSE` requires
whitespace-separated subject/modal/predicate. Natural Chinese sentences do not
match. `predicate()` returns an empty string and `observation_modalities()`
returns an empty list before business/browser/visual routing can run. The subsequent
action/surface vocabularies are also English. This is a generic Stage-1 language
coverage blocker, not evidence that Chinese login behavior is inherently ambiguous.

A single [read-only diagnostic](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/stage1/chinese-observability-diagnostic.json)
used existing production functions, without changing source requirements, plan,
routing or code:

| Observable behavior | Chinese action recognized | Chinese modalities | English diagnostic modalities |
| --- | --- | --- | --- |
| Login | YES | none | BACKEND_API |
| Own-record API read | YES | none | BACKEND_API |
| Browser navigation | YES | none | BROWSER |
| Unclipped browser layout | YES | none | BROWSER, VISUAL |

English contrasts are diagnostic examples only. They were never submitted as
replacement requirements or a second acceptance plan. No English rewrite, manual
route assignment, fabricated obligation, framework patch or retry was performed.

## Lineage And Execution

Benchmark ID: `java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z`.

- [Chinese requirements](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/requirements/requirements.md): one fresh document.
- [Bounded ambiguity review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/requirements/ambiguity-review.md): one review before compilation.
- [Native Stage-1 result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/stage1/stage1-execution-result.json): one invocation, 0.018 seconds.
- [Native failed freeze](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/stage1/acceptance-plan-freeze-manifest.json): preserved with its actual non-PASS status.
- [First blocker](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/first-blocker.json): detected at 2026-09-05T18:37:21.353632+00:00.
- [Preserved artifact hashes](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/blocked-artifact-snapshot.json): source, review, native plan, coverage, freeze, diagnostic and blocker.
- [Preflight](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/environment-preflight.json): exact pwd, fsck, diff check, Docker version/ps/Compose, Codex CLI/auth, JDK/Maven, Node, Pillow, disk and Chromium all PASS.
- Configured generation model: gpt-6-astra; actual whole-app Codex executions 0, adapter executions 0, Spark executions 0.
- Master Prompt compilation, Stage 2 generation, asset acquisition, Stages 3-7 and customer tests: NOT_REACHED.
- No new full regression run after the blocker. The authoritative unchanged baseline remains 373 PASS and one opt-in skip from the completed capability task.

The duplicate-safe planned customer path was
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/customer`.
It was **not created** and is not an accepted/customer workspace. No startup command,
URLs, login credentials or delivery archive exist for Benchmark B.

Requirements SHA-256: `5f5c1403408ed03bfabe036a36ee1b70558fc93e3c56bfd4d73dca05c5487330`.
Native non-PASS plan hash: `a484c594309216173f153b061d96b1882c86fcb4b4d16a4c571b83a366ab120e`.
Native coverage hash: `717860e7a651f576a8aa508b7add28c6e354b2f7a2cf30967552e7cd9bce434c`.

## Preservation And Cleanup

[Hash verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b-rich-demo-chinese-20260905T183356Z/immutability-and-cleanup-result.json) confirms all
701 preexisting non-run framework files remain unchanged, and the black-box
functional tree hash is identical before/after:
`3620c6a3d7c8dc719fd7dc2e9f58a6bd64305143a63659ec15970ac9f89d420e`.

A8's run (186 files), customer tree (956), delivery (3), and fresh restore (459)
remain identical, including build caches. The previous capability reports and
regression evidence are unchanged. This task adds only fresh run-local
requirements/evidence/orchestration plus the two requested root-level outputs.

No run-owned containers, volumes or customer servers were started, so cleanup is
NOT_NEEDED. The Chromium preflight closed its own browser. No existing container
was stopped, no global Docker prune occurred, and no A8 process was rerun.

## Timing And A8 Comparison

Requirements creation to first blocker: **105.864 seconds**. Native Stage-1
compilation: **0.018 seconds**. Preflight command durations total
**7.606 seconds**. Time to acceptance/delivery is unavailable,
not zero. Generation, adapter generation, repair and web acquisition executed for
zero seconds because those stages were never reached.

| Metric | A8 accepted baseline | B single blocked attempt |
| --- | --- | --- |
| Source requirements | 23 | 47 |
| Required obligations | 28 | 0 emitted; freeze blocked |
| Roles | 2 | 3 specified, not generated |
| Core business scope | Acquisition suggestion/approval plus authentication | 4 specified modules, not generated |
| First-pass required acceptance | 28/28, 100% | NOT_REACHED |
| Repair rounds | 0 | 0, framework blocker |
| Validated-demo time | 18m31s | NOT_REACHED |
| Portable-delivery time | 19m04s | NOT_REACHED |
| Initial demo data | 3 users, no preloaded suggestions | Not generated |
| Real web assets | 0 | 0 acquired; required image flow not reached |

A8 values use its existing accepted benchmark record and customer README, not a
rerun. This is descriptive only; no performance or reliability inference can be
drawn from two samples, especially when B stops before generation.

## One Recommended Action

`DIAGNOSE_BLACK_BOX_AGENTIC_V1_STAGE1_CHINESE_OBSERVABILITY_ROUTING`

Bound the next task to the generic Chinese predicate/routing limitation and
regression coverage while preserving source provenance and fail-closed evidence
contracts. Do not solve it with domain rules, translating this benchmark into
English, or manually assigning acceptance modalities. This recommendation was not
implemented. Benchmark B was not rerun; Benchmark C was not executed.

## Required Final Metrics

The requested zh-CN language and Java/Spring Boot/Maven + relational DB +
Docker Compose stack are **requirements, not generated results**. Unexecuted
checks use NOT_REACHED/NOT_MEASURED instead of fabricated PASS/FAIL values.
Empty obligation output is not a valid acceptance denominator. No English-first
UI judgment is possible because no UI was generated. Customer repair was not
needed or eligible; the benchmark remains blocked by the framework.

```text
Primary UI Language = zh-CN
Chinese Navigation = NOT_REACHED
Chinese Forms/Labels = NOT_REACHED
Chinese Validation/User Messages = NOT_REACHED
Chinese Seed Business Content = NOT_REACHED
English-First UI = NOT_ASSESSED
Backend = NOT_GENERATED
Frontend = NOT_GENERATED
Database = NOT_GENERATED
Runtime = NOT_STARTED
Meaningful Roles = NOT_MEASURED (3 specified)
Core Business Modules = NOT_MEASURED (4 specified)
Seeded Demo Users = NOT_MEASURED
Seeded Major Business Records = NOT_MEASURED
Distinct Seeded Workflow States = NOT_MEASURED
Dashboard Populated = NOT_REACHED
Major Lists Populated = NOT_REACHED
Role-Specific Demo Context = NOT_REACHED
Real Web-Sourced Assets Acquired = 0
AI-Generated Images Used = 0
Fabricated Image URLs = 0
Required Remote-Only Hotlinks = NOT_ASSESSED
Asset Provenance = NOT_REACHED
Asset Hash Validation = NOT_REACHED
Required Assets Localized = NOT_REACHED
Required Assets Rendered In Browser = NOT_REACHED
First-Shot Maven Verification = NOT_REACHED
First-Shot Frontend Build = NOT_REACHED
First-Shot Runtime = NOT_REACHED
First-Shot Backend Acceptance = NOT_REACHED
First-Shot Browser Acceptance = NOT_REACHED
First-Shot Overall Required Acceptance = NOT_REACHED
First-Shot Visual QA = NOT_REACHED
Initial Customer Findings = 0
Repair Rounds = 0
Automatically Resolved Findings = 0
Automatic Recovery = NOT_NEEDED
Third Repair Round = NO
Synthetic Revalidation = NO
Final Required Acceptance = NOT_REACHED
Portable Delivery = NOT_REACHED
Fresh Restore = NOT_REACHED
Restored Local Demo Assets = NOT_REACHED
Restored Demo Bootstrap = NOT_REACHED
Framework Functional Changes During Benchmark B = 0
Domain-Specific Framework Changes During Benchmark B = 0
Manual Customer Source Edits = 0
Manual Acceptance Edits = 0
Acceptance Truth Mutations = 0
Spark Invocations = 0
Requirements To Validated Rich Chinese Demo = NOT_REACHED
Requirements To Verified Portable Delivery = NOT_REACHED
Initial Codex Generation Duration = 0s (NOT_REACHED)
Acceptance Adapter Generation Duration = 0s (NOT_REACHED)
Total Validation Duration = 0.018s (Stage 1 only)
Repair Codex Duration = 0s (NOT_REACHED)
Delivery/Restore Duration = NOT_REACHED
A8 Historical Evidence Changed = NO
```

BLACK-BOX AGENTIC V1 JAVA/SPRING BOOT STABLE TRACK BENCHMARK B RICH CHINESE DEMO BLOCKED

