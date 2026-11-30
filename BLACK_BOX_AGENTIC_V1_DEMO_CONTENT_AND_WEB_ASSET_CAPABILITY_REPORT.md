# Demo Content And Web Asset Capability

## Immediate Answers

1. **Prior demo content:** the active prompt permitted seeds and A8 natively bootstrapped three role users, but did not preload business records or require coherent, repeatable demo content.
2. **Prior assets:** older canonical materialization already had web-origin/local-media provenance; active black-box delivery already packaged local binaries. Black-box Stage 2 lacked acquisition and byte validation.
3. **Reused:** native customer seeding, safe demo credentials, prompt compilation, provider confinement, findings, owned runtime, state isolation, objective Visual QA and Stage-7 packaging/hash/restore.
4. **Added:** a bounded generation contract, one generic asset module/manifest, focused validation integrations, tests and documentation.
5. **Coherent startup data:** supported and required when useful; proven with a controlled native Java fixture, not a newly generated benchmark.
6. **Documented role accounts:** supported through the native bootstrap contract and unchanged demo-only credential convention.
7. **Meaningful workflow states:** supported without a framework domain model; fixture verifies related PENDING/APPROVED records and owner/reviewer roles.
8. **Determinism/repeatability:** required; actual restart preserves user changes without duplication, and repeatable reset restores a known baseline.
9. **Acceptance isolation:** preserved; Stage 3/4/6 regression gates pass and seed/reset behavior has independent native tests.
10. **Real web acquisition:** implemented as bounded post-provider HTTPS I/O; transport/policy tests pass. No live external-source smoke was run.
11. **AI images:** prohibited by the compiled contract; declared non-WEB/AI origins are rejected. No image-generation tool/API was used.
12. **Localization:** every declared image must become a valid customer-local file; required remote-only hotlinks fail.
13. **Provenance:** source/provider, license/credit, local/public path, retrieval time, dimensions, type, size and SHA-256 are retained.
14. **Portable assets:** included with native seed code and manifest in the existing Stage-7 archive.
15. **Offline-source restore:** proven by real Java startup and Chromium rendering from the fresh restored tree, with acquisition unavailable and only local browser requests.
16. **Domain-specific production rules:** none added.
17. **Business seed DSL:** none added. Asset publicPath is only a file-serving URL, not a navigation/login DSL.
18. **A8 changed:** no. All four preserved trees match their pre-task snapshots, including build caches.
19. **Regression count:** **373 PASS, 1 existing opt-in skip**; 33 new Python tests over the 340-pass baseline, plus 3 native Java fixture tests.
20. **Next benchmark:** fresh Java Benchmark B with richer coherent demos, roles/states/ownership and useful real imagery where justified, while retaining independent acceptance and portable restore.

## Architecture And Scope

Requirements + existing UI Design Brief -> compiled generation contract -> coding
agent's native seed source and optional asset requests -> bounded HTTPS acquisition
-> decode/provenance/localization -> independent acceptance -> ordinary portable
archive -> fresh local restore. **AI image generation is never part of this path.**

The [audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/existing-capability-audit.md) distinguishes legacy entity-bound
media seeding from reusable generic policy and packaging. No older canonical media
runtime, framework Java object-graph generator, alternate delivery subsystem or
central image repository was introduced.

Downloads are direct public HTTPS only, pinned to validated public addresses with
TLS hostname verification, no redirects/auth/cookies/proxies, bounded workers and
byte/dimension limits. PNG/JPEG/WebP payloads are decoded, not trusted by filename.
All declared files are validated before localization; source failure blocks without
rewriting customer markup or substituting generated art. Later verification is
offline. Required image decode failures are objective blocking Visual QA findings.

[Operational contract and limits](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md)
documents the optional Pillow dependency and failure ownership. Source/license
declarations are not forensic AI-origin detection or comprehensive license/security
certification. Provenance alone does not grant redistribution rights. The coding
agent must select legitimate reusable sources; undeclared imagery is prohibited by
contract, not discovered by a new semantic scanner.

## Change Accounting

New Production Modules Added = 1
New Production Schemas Added = 1
New Standalone Schema Files Added = 0
New Domain-Specific Branches Added = 0
Existing Modules/Mechanisms Reused = 8

The one new manifest contract is validated inside the single asset module; no
separate schema file or demo-content manifest was necessary. Eleven production
and documentation files changed. Twelve additional files are test code/fixtures.
The [task-start hash comparison](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/framework-change-accounting.json) records
absolute paths and before/after hashes. Preexisting dirty work is not attributed to
this task; provider configuration, Maven lifecycle, frontend verification, credential
scanner and earlier evidence-routing edits were retained, not reimplemented.

| File | Category | Bounded Change |
| --- | --- | --- |
| [requirement-workflow/blackbox/generation/prompts/customer-completeness-rules-v1.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompts/customer-completeness-rules-v1.md) | generation-contract change | Native demo content, roles, bootstrap/reset, no-AI and asset request/receipt policy. |
| [requirement-workflow/blackbox/generation/prompts/ui-quality-contract-v1.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompts/ui-quality-contract-v1.md) | generation-contract change | Optional local real imagery, accessible alternatives and stable dimensions. |
| [requirement-workflow/blackbox/generation/ui_brief.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/ui_brief.py) | generation-contract change | Generic demo-content guidance and asset policy; no new domain branches. |
| [requirement-workflow/blackbox/generation/prompt_compiler.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/prompt_compiler.py) | generation-contract change | Two completion-checklist requirements in the existing compiled prompt. |
| [requirement-workflow/blackbox/generation/demo_assets.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/demo_assets.py) | asset-acquisition boundary | One bounded HTTPS/image/provenance module with offline local serving verification. |
| [requirement-workflow/blackbox/generation/provider/boundary.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py) | validation integration | Post-provider acquisition before independent builds, source hashing and existing canonical finding collection. |
| [requirement-workflow/blackbox/acceptance_runtime.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_runtime.py) | validation integration | Existing owned runtime verifies locally served image bytes. |
| [requirement-workflow/blackbox/visual_qa/visual_qa.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/visual_qa/visual_qa.py) | validation integration | Required images with failed browser decode yield a blocking objective finding. |
| [requirement-workflow/blackbox/delivery/portable_delivery.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py) | delivery integration | Offline asset validation, exclusion checks and mandatory restored local serving proof. |
| [requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md) | documentation | Contract, bounds, dependencies, failure handling, limits and portability. |
| [requirement-workflow/blackbox/generation/provider/README.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/README.md) | documentation | Link to the demo-content and asset contract. |

Reused mechanisms: Existing compiled Master Prompt and module/hash pipeline; Existing UI Design Brief; Existing Codex provider confinement and canonical result capture; Native customer bootstrap and existing demo credential convention; Existing canonical finding collection and repair ownership routing; Existing owned acceptance runtime and Stage 3-to-4 reset contract; Existing objective Stage-5 browser evidence evaluation; Existing Stage-7 source packaging, archive hash chain and fresh restore.

## Verification

| Suite | Passed | Skipped |
| --- | ---: | ---: |
| Stage 1 | 46 | 0 |
| Stage 2 | 171 | 0 |
| Stage 3 | 19 | 0 |
| Stage 4 | 24 | 0 |
| Stage 5 | 22 | 0 |
| Stage 6 | 47 | 0 |
| Stage 7 | 44 | 1 |
| Total | 373 | 1 |

The [full log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/full-regression.log) and
[machine summary](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/full-regression-result.json) record 374 discovered tests
and 154.645 seconds. The sole skip remains the preexisting opt-in live delivery
smoke. No external websites are used by the unit/regression tests.

Focused results: asset-policy/transport 24 PASS, Stage-2 generation 38 PASS,
Visual QA 14 PASS, delivery/restore 4 PASS. The controlled fixture's 3 real JUnit
tests verify relationships/roles/states, actual restart without duplication or
overwriting user changes, and deterministic clean reset.

The [fresh-restore test log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/test_demo_asset_delivery.log) proves native
Maven build, clean Java runtime, two related records across two states, three demo
actors, matching packaged/restored source hashes, manifest/seed/image inclusion,
HTTP image hash verification and real Chromium rendering (naturalWidth 24; three
local requests). [Screenshot](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/fresh-restore-fixture.png).
The tiny deterministic PNG is a test artifact, not customer demo imagery.
This controlled fixture is not a generated customer or business-acceptance benchmark.

An initial focused test exposed non-blocking severity on the new required-image
finding. Its [failed log](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/test_visual_qa.log) is retained. Only that new
finding was assigned the existing blocking CRITICAL severity; the
[rerun](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/test_visual_qa-2.log) and full suite pass without changing global
severity thresholds. No benchmark patch-and-rerun loop occurred.

Framework backend `mvn test` and `mvn package`: PASS (26 tests, no failures/errors/skips).
Frontend `npm run build`: PASS, with the existing large-bundle warning.
Python in-memory syntax validation: 59 files PASS; no bytecode written.
`git diff --check` and `git fsck --full`: PASS.
[Build evidence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/framework-build-health.json).

## Preservation And Next Action

[A8 preservation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/demo-content-web-assets-20260905T175400Z/a8-preservation-result.json): 186 historical run files,
956 customer-tree files, 3 delivery files and 459 fresh-restore files unchanged.
Requirements, plan, adapters, archive and evidence remain byte-identical.
No A8 rerun, fresh customer benchmark, Benchmark B, autonomous convergence loop,
AI-image request, global Docker prune or unrelated customer edit was performed.

Recommend exactly:

`RUN_BLACK_BOX_AGENTIC_V1_JAVA_SPRING_BOOT_STABLE_TRACK_BENCHMARK_B_RICH_DEMO`

Use a fresh domain with approximately three meaningful roles, three to four core
modules, a cross-module workflow, multiple states, ownership/authorization controls,
dashboard/list/detail views, negative cases and about 35-50 required obligations.
These are benchmark targets, not framework quotas. Startup should show useful data
for each major role, representative states and demonstrable filters/details.
Choose imagery only when it materially helps; then prove source -> provenance ->
local file -> browser rendering -> archive -> fresh restore with AI generation zero.
**Benchmark B was not executed.**

## Required Final Lines

```text
Demo Content Capability = IMPLEMENTED
Realistic Seed Data Contract = YES
Coherent Entity Relationships Required = YES
Multiple Meaningful Workflow States Supported = YES
Role-Based Demo Accounts Supported = YES
Deterministic/Repeatable Bootstrap Required = YES
Acceptance State Isolation Preserved = YES
Web Asset Acquisition Capability = IMPLEMENTED
AI-Generated Demo Images Allowed = NO
Real Web-Sourced Images Allowed = YES
Fabricated Image URLs Allowed = NO
Required Remote-Only Hotlinks Allowed = NO
Required Web Assets Localized Into Customer Source = YES
Asset Provenance Recorded = YES
Asset Content Hash Recorded = YES
Public/Permissive Asset Sources Preferred = YES
Arbitrary Copyrighted Search-Result Scraping Recommended = NO
Private/Authenticated Asset Scraping Allowed = NO
Watermarked Stock Preview Acquisition Allowed = NO
PII Photo Scraping Allowed = NO
Demo Assets Included In Portable Delivery = YES
Seed/Bootstrap Implementation Included In Portable Delivery = YES
Fresh Restore Requires Original Asset Source URL = NO
Fresh Restore Can Serve Local Demo Assets = YES
Seed Data Can Substitute For CRUD Acceptance = NO
Seed Data Can Substitute For State-Transition Acceptance = NO
Seed Data Can Substitute For Authorization Acceptance = NO
Stage 3 Independent Acceptance Preserved = YES
Stage 4 Real Browser Acceptance Preserved = YES
Stage 5 Objective Visual QA Preserved = YES
Subjective Image Beauty Scoring Added = NO
Domain-Specific Demo Data Rules Added = 0
Domain-Specific Asset Rules Added = 0
Business Seed DSL Added = NO
Image Generation Pipeline Added = NO
Customer Source Semantic Scanner Added = NO
Central Framework Media Repository Added = NO
AI Image Generation Used By Demo Content Pipeline = NO
AI Image Generation APIs Integrated = NO
Text-To-Image Models Integrated = NO
Generated Placeholder Artwork Presented As Real Imagery = NO
A8 Customer Changed = NO
A8 Frozen Requirements Changed = NO
A8 Acceptance Plan Changed = NO
A8 Acceptance Adapters Changed = NO
A8 Delivery Artifact Changed = NO
A8 Historical Evidence Changed = NO
Demo Content Contract Test = PASS
Coherent Seed Fixture Test = PASS
Bootstrap Repeatability Test = PASS
Acceptance Reset Compatibility Test = PASS
Asset Provenance Manifest Test = PASS
AI-Generated Asset Rejection Test = PASS
Remote-Only Required Asset Rejection Test = PASS
Valid Local Web Asset Test = PASS
Invalid Image Payload Test = PASS
Missing Local Asset Test = PASS
Delivery Asset Inclusion Test = PASS
Fresh Restore Local Asset Test = PASS
Full Stage 1–7 Regression = PASS
Regression Tests Passed = 373
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Validation = PASS
git diff --check = PASS
git fsck --full = PASS
```

BLACK-BOX AGENTIC V1 DEMO CONTENT AND WEB ASSET CAPABILITY COMPLETE

