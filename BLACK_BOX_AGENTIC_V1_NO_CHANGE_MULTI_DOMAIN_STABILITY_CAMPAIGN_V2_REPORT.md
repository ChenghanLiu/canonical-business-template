# Black-Box Agentic V1 No-Change Multi-Domain Stability Campaign V2

## Result

- Campaign: `no-change-multi-domain-stability-campaign-v2-20260907T040608Z`
- Mode: `MEASUREMENT_MODE`; framework frozen after the pre-V2 green gate.
- Final status: `INCOMPLETE`.
- Total wall-clock duration: approximately 4,447 seconds (74 minutes 07 seconds), from `2026-09-07T04:06:08Z` to `2026-09-07T05:20:15Z`.

## Phase A and B

- Pre-generation provider contract fixed: `YES`.
- Canonical file authority is now explicit: valid canonical files remain authoritative; identical structured stdout is redundant; ordinary CLI narration is treated as logs; conflicting complete JSON fails closed.
- Requirement-resolution boundary validated: `YES` on focused provider, resolver, multilingual, invalid-JSON, schema-invalid, and conflict fixtures.
- Provider Output Authority Root Cause: two semantic producers (canonical file and structured stdout) were allowed to disagree.
- Provider Output Authority Fix: canonical-file authority with validated identical-stdout redundancy, log-only narration, and fail-closed conflicting JSON.
- Duplicate Semantic Output Producers Removed: `YES` for the normal resolver/compiler prompt contract.
- Semantic JSON Equality Normalized: `YES`.
- Conflicting authoritative outputs still fail closed: `YES`.
- S3 V1 unresolved requirement root cause: ordinary ambiguity classification reached a blocking boundary without a consequential business decision being present.
- Ordinary ambiguity resolution defect confirmed: `NO` for the historical V1 S3 items after diagnosis; V2 exposed four new fresh-input ordinary ambiguity blockers.
- Legitimate HUMAN_REQUIRED confirmed: `YES` as a boundary contract, but `0` V2 decisions.
- Provider conflict recurrence in V2: `0`.
- Historical V1 artifacts remained unchanged.
- Pre-V2 and final frozen regression gates both passed: 493 checks with one existing Stage 7 skip.

## System Outcomes

### S1: Community rooms and shared facilities, Simplified Chinese

- Stage 1 froze: 24 source requirements, 22 required, 59 obligations.
- Exactly one whole-app `gpt-6-astra` generation ran and passed invocation capture.
- Generated backend was Java/Spring Boot/Maven. Maven build, frontend build, customer tests, Docker configuration, real local web assets, and frontend HTTP delivery passed.
- Owned backend runtime verification returned HTTP 500 and cleanup passed. This was the first campaign blocker and is recorded as `CUSTOMER_CODE`.
- Fresh adapters were authored. Correcting the host dependency path made 12 of 13 host checks pass; the remaining check found an adapter-owned stateful browser mutation with no independent selector witness. Stage 3 onward were not reached.
- S1 result: `BLOCKED`.

### S2: Internal supply request and fulfillment, English

- Fresh Stage 1 stopped before generation with blocking ambiguities in `REQ-003`, `REQ-020`, and `REQ-021`.
- No generation, adapters, API acceptance, browser acceptance, visual QA, repair, delivery, or restore ran.
- S2 result: `BLOCKED`.

### S3: Campus laboratory repair work orders, Simplified Chinese

- Fresh Stage 1 stopped before generation with a blocking ambiguity in `REQ-019`.
- No generation, adapters, API acceptance, browser acceptance, visual QA, repair, delivery, or restore ran.
- S3 result: `BLOCKED`.

## Required Metrics

- V2 attempts: `3`.
- Systems reaching generation: `1`.
- Systems reaching Stage 3 or later: `0`.
- Systems reaching full pass: `0`.
- Framework changes during V2: `0`.
- Domain-specific framework changes during V2: `0`.
- Framework hash: `3a0cc473984d4ea747063b12dde1e0bfeca407d7b59234769055a040fea856a6` before and after.
- Manual customer source edits: `0`.
- Manual acceptance edits: `0`.
- Acceptance truth mutations: `0`.
- Repair rounds: `0`.
- Customer failures after repair: `0`.
- Portable delivery: `NOT_REACHED`.
- Fresh restore: `NOT_REACHED`.
- Ordinary ambiguity incorrectly unresolved: four fresh-input blockers were reported by Stage 1 (three in S2, one in S3); they were not reclassified or fixed during frozen measurement mode.
- New generic framework blocker: `NO`.

## Required Summary

- Pre-Generation Provider Contract Fixed = `YES`
- Requirement Resolution Boundary Fixed/Validated = `YES`
- V2 Systems Attempted = `3`
- Systems Reaching Whole-App Generation = `1/3`
- Systems Reaching Business Acceptance = `0/3`
- Systems Fully Passed = `0/3`
- Framework Functional Changes During V2 = `0`
- Framework Tests Changed During V2 = `0`
- Generation Prompt Changed During V2 = `0`
- Acceptance Prompt Changed During V2 = `0`
- Framework Hash Stable = `YES`
- Canonical File/Stdout Conflict Recurrence = `NO`
- Ordinary Ambiguity Incorrectly Unresolved = `YES`
- Legitimate HUMAN_REQUIRED Decisions = `0`
- Framework Blockers = `0`
- Acceptance Binding Blockers = `1`
- Environment Blockers = `0`
- Customer Failures After Bounded Repair = `0`
- Portable Delivery + Fresh Restore = `0/3`
- Stability Classification = `PROMISING_BUT_UNSTABLE`
- Controlled Customer Demo Recommendation = `NO_GO_CONTINUE_STABILIZATION`

## Health Evidence

The final frozen gate passed Stage 1 through Stage 7 framework suites, UI diversity, Maven test, Maven package, frontend build, Python syntax, Node syntax, `git diff --check`, and `git fsck --full`. Docker was available for S1 and owned runtime cleanup passed.

Machine results are in [no-change-multi-domain-stability-campaign-v2-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/no-change-multi-domain-stability-campaign-v2-result.json). Per-system evidence is in [stability-v2-s1-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/no-change-multi-domain-stability-campaign-v2-20260907T040608Z/stability-v2-s1-result.json), [stability-v2-s2-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/no-change-multi-domain-stability-campaign-v2-20260907T040608Z/stability-v2-s2-result.json), and [stability-v2-s3-result.json](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/no-change-multi-domain-stability-campaign-v2-20260907T040608Z/stability-v2-s3-result.json).

## Recommendation

Run one bounded generic review of the four fresh Stage 1 ambiguity classifications, then add only generic multilingual regression coverage if the review proves a resolution-classification defect. Keep this V2 lineage closed and immutable; do not execute that recommendation in this campaign.

PRE-GENERATION CONTRACT STABILIZATION + NO-CHANGE MULTI-DOMAIN STABILITY CAMPAIGN V2 INCOMPLETE
