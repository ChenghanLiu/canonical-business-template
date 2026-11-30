# Black-Box Agentic V1 Stage-1 Semantic Scalability Diagnosis

Date: 2026-09-20

## Scope and Safety

This task audited the failed run `requirement-workflow/runs/customer-demo-20260919T093537Z` and applied one generic Stage-1 semantic provenance correction. The historical run was not modified. No Lending campaign was resumed, no WholeAppGenerator was started, and no customer workspace was generated.

## Root Cause

The failed run had a structurally present semantic candidate of about 330 KiB with 138 obligations and 328 ambiguity records. The first candidate failed required observation coverage. Its bounded recovery provider then failed to materialize a corrected canonical file. The provider boundary reported the broad message `Missing/unsafe/oversized canonical semantic result`, which obscured that the actual first semantic failure was omitted required observations and the recovery failure was missing output.

The semantic prompt required one source ID and one quote per atom while also requiring every source fragment to be covered. That made provenance, inherited context, deduplication, and genuine ambiguity compete for the same representation. The provider consequently represented ordinary provenance/context as ambiguity records and could not satisfy recovery without duplicating facts.

## Generic Correction

- Preserved the legacy one-source semantic contract for existing fixtures.
- Added a compact multi-source obligation form using unique `sourceRequirementIds` and exact per-source `sourceQuotes`.
- Added explicit `sourceAccounting` with `BUSINESS_OBSERVABLE` and `NON_BUSINESS_CONTEXT` classifications.
- Kept required business sources subject to observable-obligation coverage.
- Allowed explicitly classified non-business context to remain accounted without inventing acceptance obligations.
- Kept genuine ambiguity records separate from deduplication and provenance.
- Preserved the 1,000-item collection bound and 2 MiB canonical semantic-result limit.
- Split missing, unsafe, and oversized canonical-result errors while retaining the existing lowercase test contract.
- Updated plan, traceability, and quality validation to preserve compact provenance.

## Controlled Stage-1 Verification

Command:

`PYTHONPATH=requirement-workflow/blackbox <managed-python> -B requirement-workflow/blackbox/compiler.py --input /Users/liuchenghan/Desktop/rq.md --output requirement-workflow/runs/rq-stage1-semantic-compression-20260920T203232Z`

Result: `Black-Box Stage 1: PASS`

- 390 source requirements
- 116 acceptance obligations
- 390 explicit source-accounting entries
- 323 business-observable sources
- 67 non-business-context sources
- 1 genuine ambiguity
- 0 unaccounted required requirements
- acceptance-plan hash: `ebe01e1b5ad958d98cc90a022e326f3ab72d4f7cba33cb0ddb2d514ca1ef5ff`

The prior failed shape was 138 obligations and 328 ambiguities. The new result is bounded by unique semantic behavior and retains source provenance instead of manufacturing ambiguity.

## Regression and Health Verification

Full framework verification passed in `requirement-workflow/runs/stage2-resilience-20260906T092329Z/semantic-compression-full-regression-20260920T203232Z/`:

- Stage 1: 155 tests passed
- Stage 2: 308 tests passed
- Stage 3: 24 tests passed
- Stage 4: 33 tests passed
- Stage 5: 17 tests passed
- UI diversity: 8 tests passed
- Stage 6: 264 tests passed
- Stage 7: 65 tests run, 1 pre-existing opt-in skip
- Maven test: PASS
- Maven package: PASS
- frontend build: PASS
- Python syntax: PASS
- Node syntax: PASS
- `git diff --check`: PASS
- `git fsck --full`: PASS

Focused semantic/provenance regression: 50 tests passed, including compact multi-source provenance, explicit context accounting, genuine ambiguity preservation, distinct semantic identity, legacy compatibility, and collection bounds.

## Delivery Applicability

The failed run never produced `CUSTOMER_SOURCE`; its acceptance, repair, and delivery artifacts were dependency-propagated failures. Therefore no candidate application could truthfully reach FINAL_ACCEPTANCE or delivery in that lineage. The canonical graph correctly requires final acceptance and repair evidence before portable delivery. Delivery was not attempted, and this task does not claim a customer demo pass.

## Checkpoint

Framework regression and the `rq.md` Stage-1 gate are green. The next lifecycle boundary, if separately authorized, is a fresh canonical customer lineage starting after this generic framework change. This task intentionally stops before WholeAppGenerator and before any real customer generation.
