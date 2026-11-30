# Single-System Canonical E2E: Stage 5 and Restore

Verdict = INCOMPLETE

Pipeline Execution = COMPLETE

Quality Result = COMPLETED_WITH_FINDINGS

Run identity: `asset-borrowing-canonical-e2e-20260908T061017Z`.

Exactly one fresh system was generated through the canonical runner. The generated Chinese asset-borrowing application builds, starts, contains populated business data, and can be packaged and restored. Stage 6 recovered its initial Compose service-binding defect. Dedicated Stage 3 ran real HTTP acceptance, but 17 evidence-completeness blockers prevented dedicated Stage 4 and Stage 5. Delivery was produced without claiming verified acceptance. No second customer, regeneration, framework fix during measurement, or follow-up diagnosis was performed.

## Success Levels

| Level | Result | Evidence |
| --- | --- | --- |
| Structural Success | YES | All 18 canonical producer invocations completed; no artifact producer failures. |
| Generation Success | YES | One WholeAppGenerator invocation produced inspectable Java/Spring/Maven source. |
| Acceptance Reach Success | NO | Stage 3 reached; dedicated Stage 4 not reached. |
| Strong E2E Success | NO | Dedicated Stage 4/5 did not execute, although delivery was produced. |
| Full E2E Success | NO | Required acceptance incomplete; delivery not fully verified. |

CLI exit code 0 and pipeline completion are not business acceptance PASS.

## Restore Proof

The authorized normalization changes proof admission, not restore success criteria. An identified unrelated listener is as valid as a proof-owned listener when the target host port remains occupied, restore genuinely starts using independent run-owned coordinates, and cleanup preserves the occupant. Production runtime logic was not changed.

The new [invariant proof](/Users/liuchenghan/Developer/canonical-business-template-blackbox/RESTORE_PORT_UNAVAILABILITY_INVARIANT_PROOF.md) reuses unchanged live evidence from `live-restore-isolation-20260908T055322Z`. Six historical artifact hashes were preserved and rechecked after E2E. The historical report was not rewritten. Both production restores had actually passed; the old proof fixture's ownership requirement was the only failed criterion.

Host 8080 was occupied by unrelated container `83ef6e5b103c3198e7b46a00ce24617192032741d8afe27b2476350bc1c44957` (`pet_system_backend`, Compose project `pet-care-system`, host `0.0.0.0:8080` mapped to container `8080/tcp`). Identity, running state, image, labels, mounts, networks and port mapping were unchanged. Occupancy was recorded before, during both restores and after cleanup. No occupant was stopped or modified.

| Prior live restore | Owned project | Backend/frontend host ports | Result |
| --- | --- | --- | --- |
| A | bb_acceptance_0a2a9c5b39cc47c9bc55 | 55002 / 55000 | PASS |
| B | bb_acceptance_1ef55c8ced2546aba5d8 | 55001 / 55003 | PASS |

Concurrent isolation, original-runtime independence and ownership cleanup remain PASS. Six new deterministic socket-based tests cover proof-owned occupancy, unrelated occupancy, false occupancy, killed/modified occupant, failed restore, and restore-owned/colliding coordinates. No container-name table or port-8080-specific production rule was added.

## Canonical Execution

External inputs were 30 human-review-quality Simplified Chinese requirements, configuration and destination identity. Native lifecycle producers created resolution, frozen assumptions, Acceptance Plan, semantic hooks, compiled Master Prompt, generation result, bindings, acceptance evidence and delivery artifacts. Manual creation of framework-owned lifecycle artifacts was zero.

Stage 1 accounted for 30/30 requirements. Seven autonomous resolution records were materialized. The frozen plan contains 80 obligations: 49 backend/API and 31 browser obligations; two also require visual evidence. Quality gate PASS; unaccounted requirements zero. These counts are reported without altering decomposition after results were observed.

Generation used `gpt-6-astra` once. The artifact is Java 21, Spring Boot 3.5.10, Maven and PostgreSQL 16, with a Chinese-first frontend, three roles, 14 seeded assets in three categories, four employee accounts plus manager and administrator, and multiple asset/loan states. Real API responses contain Chinese business data. External demo images were not declared; asset verification reports NOT_PRESENT, not a fabricated asset PASS. AI-generated images used: zero.

Native pipeline duration: 2,857.023 seconds (47m37s). Launcher wall-clock duration: 2,872.771 seconds (47m53s), including process overhead. Exact UTC timestamps are in the machine result. Preflight, proof normalization and final health are outside that pipeline duration.

## Engineering And Repair

Initial independent backend build, frontend build and customer tests passed. Customer backend tests included 12 workflow tests plus one persistence test; frontend tests included three hook tests. The first run finding was CUSTOMER_CODE: `Invalid runtime configuration: Cannot bind one source-built backend Compose service.` Generation-time sandbox limitations are not evidence of a host Docker outage.

The existing native early Stage 6 path performed one real repair, followed by independent Stage 2 rebuild, tests and runtime revalidation. Revalidation passed. The repaired Compose layout exposes source-built `app` and `frontend` services. No manual customer source edit occurred.

The shared budget was two rounds; exactly one was consumed. The later repair invocation executed zero rounds because all 17 final acceptance findings were ACCEPTANCE_ADAPTER-owned, not customer repair candidates. An unused budget round does not authorize changing frozen bindings or relabeling ownership.

## Acceptance And Bottleneck

| Stage | Required | Executable | Executed | PASS | FAIL | BLOCKED |
| --- | --- | --- | --- | --- | --- | --- |
| Dedicated Stage 3 API | 49 | 49 | 45 | 32 | 0 | 17 |
| Dedicated Stage 4 browser | 31 | Not established by a Stage 4 run | 0 | 0 | 0 | 31, derived NOT_REACHED |
| Dedicated Stage 5 Visual QA | Two visual-evidence obligations | Not reached | 0 | Not reached | Not reached | Not reached |

Stage 3 adapter execution itself passed and returned real evidence. Thirteen of the 45 executed obligations lacked required evidence categories; four obligations had no real HTTP evidence. No API customer assertion failures were recorded. The 17 blockers are:

| Missing evidence | Obligation IDs | Count |
| --- | --- | --- |
| Authorization | ACC-007, 023, 025, 028, 029, 034, 036, 038, 058, 062, 063, 064 | 12 |
| Real HTTP | ACC-070, 071, 072, 073 | 4 |
| Negative behavior | ACC-074 | 1 |

First remaining blocker: `stage3:ACC-007`, owner `ACCEPTANCE_ADAPTER`, actual result `Native evidence incomplete: missing authorization evidence`. It corresponds to REQ-003, all roles reading the asset catalog/detail. Successful role-specific HTTP requests exist, but the current native checker did not accept the evidence as complete authorization proof. This report does not conclude that the checker or adapter is correct or incorrect; that requires the bounded diagnosis below.

The immediate reason Stage 4/5 were not reached is the non-repairable-owner return in [acceptance_revalidation.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:166). After Stage 3 findings are collected, an owner outside REPAIRABLE_OWNERS returns before state reset and dedicated browser execution. Both native stages say `executed: false`, `status: BLOCKED`, `reason: Prerequisite not reached.` No manual bypass or framework change was made.

The 31 browser BLOCKED count is derived upstream accounting, not 31 executed failures or native Stage 4 obligation rows. The run did not establish clean-state Stage 4 or dedicated desktop/mobile Visual QA acceptance.

### Binding Validation Is Not Stage 4

The native host binding validator used a real served runtime and produced Playwright, screenshot, network and console evidence. Its aggregate binding status was PASS, permitting freeze, but its 20 internal checks contain three CUSTOMER_CODE observations:

| Host validation check | Observation |
| --- | --- |
| loginAndLogout-desktop | Required hook is hidden. |
| assetFeedback-desktop | Required hook is hidden. |
| approvalFailure-desktop | Approval-failure feedback assertion did not pass. |

These observations remain disclosed and unresolved. They were not promoted into the later dedicated Stage 4 findings because that stage was never reached. The final native repair list contains zero customer-owned findings, but that must not be presented as proof that the customer has no remaining defects. For the report's overall customer-finding count, three unresolved host-validation observations remain; dedicated browser confirmation is unavailable. One earlier engineering finding was recovered.

The frozen browser manifest carries 14 semantic hooks. Audit of 384 recorded actions associated with hook-covered obligations found zero inferred primary selectors. The generic host guard forbids replacing covered hooks with inferred text/CSS selectors. This establishes binding-validation behavior, not dedicated Stage 4 acceptance.

## Delivery And Fresh Restore

Delivery Produced = YES. Delivery Verified = NO. Native status is COMPLETED_WITH_FINDINGS; `acceptedSourceHash` is null. This is an inspectable, portable artifact with known limitations, not an accepted customer release.

- [Generated customer source](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/asset-borrowing-canonical-e2e-20260908T061017Z/customer)
- [Portable archive](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/portable-delivery/asset-borrowing-canonical-e2e-20260908T061017Z.zip)
- [Freshly restored source](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/restores/asset-borrowing-canonical-e2e-20260908T061017Z)

Fresh restore executed independent Maven build/tests, frontend build and actual Docker runtime startup. Backend and frontend probes each returned HTTP 200. The fresh PostgreSQL runtime initialized successfully. This is engineering/runtime smoke verification, not full restored business acceptance or a separately verified demo-data completeness audit.

Restore project: `bb_acceptance_8e738a00aa8940319111`.

Resolved backend URL: `http://127.0.0.1:55004`; frontend URL: `http://127.0.0.1:55005`. These are recorded verification coordinates, not currently running endpoints. Authority was `OWNED_DOCKER_COMPOSE_PORT`, implementing RUN_OWNED_RUNTIME_CONTEXT. Original runtime URLs were not used. Host 8080 was not required. Cleanup PASS: the run-owned app/frontend/database containers, network and database volume were removed.

| Identity | SHA-256 |
| --- | --- |
| Repaired measured customer source | faa10cb2879001e219a256ecc8f4aee4e395200c6eb78d44b204d5faaf8d59ac |
| Archive | b839b9224ecb77d8b102213e4507f70722182e0f71db27c1e394bb16d87e3fec |
| Packaged functional source | 115318522bfacfee03dbf167c19035d5f6a32b44771f54c9bbe91f4fdb79c52a |
| Restored functional source | 115318522bfacfee03dbf167c19035d5f6a32b44771f54c9bbe91f4fdb79c52a |

The customer-boundary tree hash and delivery functional hash have different defined file scopes. The archive hash was independently rechecked, the measured customer tree still matches its native source hash, and packaged/restored functional hashes match each other. No accepted-source identity is claimed.

## Final Health And Integrity

Pre-E2E and post-cleanup full regression: 631 PASS, one existing opt-in skip. This is the 625-pass baseline plus six new proof tests. Final suite counts: Stage 1 131, Stage 2 220, Stage 3 23, Stage 4 28, Stage 5 14, UI diversity 8, Stage 6 151, Stage 7 56 PASS plus one skip.

Final Maven test and package PASS; the Maven log reports 26 tests, zero failures/errors. Frontend build, Python/Node syntax, `git diff --check`, and `git fsck --full` all PASS. No final-health failure was patched. Full-suite tests do not substitute for missing live customer Stage 4/5 acceptance.

The post-run integrity audit independently verified 11,946 protected repository files unchanged relative to the frozen working tree, zero unexpected new files outside the measurement/report scope, unchanged external inputs, native freeze hashes, all four adapter manifest hashes and binding module hash, and unchanged historical restore evidence. Resolved-requirement identity uses the framework's semantic-field hash, not a hash of its JSON envelope. No native artifacts were altered to satisfy audit checks.

Docker inventory returned to the exact pre-E2E identities/configuration: 45 containers, 23 networks, 44 volumes, zero added/removed/changed resources. Unrelated services, including the host-8080 occupant, were preserved. No global prune occurred. Build images/cache were not globally pruned. Canonical launcher processes exited.

Framework Functional Changes During E2E = 0

Acceptance Truth Mutations = 0

Manual Customer Source Edits = 0

Whole-App Regeneration Attempts = 0

AI-Generated Images Used = 0

## Plain Answers

1. Did canonical orchestration survive a fresh real system? Yes. All lifecycle producers completed and delivery was produced.
2. Did Stage 3 execute meaningfully? Yes. 45 obligations produced real HTTP evidence and 32 passed native acceptance.
3. Did dedicated Stage 4 finally execute? No. Stage 3 adapter-evidence blockers triggered the existing owner gate.
4. Did Stage 5 execute? No.
5. Did Stage 6 recover real customer defects? Yes. One Compose runtime-binding defect was repaired and independently revalidated.
6. Did delivery get produced? Yes, with findings and without full verification.
7. Did fresh restore pass? Yes for independent build/tests and runtime HTTP smoke, not full business acceptance.
8. What is the largest remaining bottleneck? Stage 3 evidence-completeness contract fulfillment, whose non-repairable findings prevent dedicated Stage 4/5 reach.

## Evidence And Next Action

- [Machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/single-system-canonical-e2e-stage5-restore-result.json)
- [Native canonical result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/canonical-result.json)
- [Final integrity audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/final-integrity-audit.json)
- [Final health receipts](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/final-health/verification-result.json)
- [Native API acceptance](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/initial-acceptance/revalidation/stage3/backend-blackbox-acceptance-result.json)
- [Host binding observations](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/bindings/host-freeze/host-binding-validation.json)
- [Delivery and restore evidence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/delivery/result.json)

Recommended next action: `DIAGNOSE_STAGE3_EVIDENCE_COMPLETENESS_BLOCKER`.

Bound the diagnosis to the generated evidence/native completeness contract, beginning with ACC-007 and its effect on dedicated Stage 4/5 reach. Determine ownership before proposing a correction; do not weaken the authorization oracle or count successful requests as complete evidence without validating the contract. This next action was not executed. No campaign is recommended from this incomplete live reach result.

SINGLE-SYSTEM CANONICAL E2E TO STAGE5 + RESTORE INCOMPLETE
