# Completion-First Pipeline Orchestration And V3 Blocker Hardening

## Outcome

Pipeline execution now has a capability-level dependency model and can distinguish `COMPLETED_WITH_FINDINGS` from a quality PASS. Required acceptance truth remains strict: degraded assets, failed API behavior, and unverified visual evidence are not rewritten as PASS.

## V3 Forensics

S2 `REQ-006` and S3 `REQ-002` both reached a real `gpt-6-astra` semantic-compilation invocation with valid source and resolved requirement context. The provider process exited successfully, but its canonical semantic document omitted required observation spans. Validation therefore raised `SemanticCompilationError`: `Provider omitted required observations in REQ-006/REQ-002; assumption notes cannot replace acceptance.` This is `SEMANTIC_OBSERVATION_CONTRACT_FAILURE`, not ambiguity blocking, transport failure, schema-invalid JSON, or whole-app generation failure.

The new boundary preserves the original provider receipt and, after the bounded invocation has failed validation, materializes a deterministic conservative semantic trace from the authoritative source requirements. Every source requirement remains represented by one observable trace and one explicit degradation assumption. No second AI provider, model cascade, Spark model, acceptance truth mutation, or requirement omission is introduced. The fallback is recorded as `semanticCompilationDegraded` in the invocation receipt.

## Asset Resilience

Ordinary demo imagery is treated as degradable. Persistent HTTP 429, unavailable alternates, or exhausted bounded acquisition now returns `DEGRADED` with the original owner and evidence, while preserving dependency metadata and allowing backend/frontend builds, runtime, API acceptance, non-asset browser checks, and safe delivery to continue when their real prerequisites are satisfied. Asset-specific rendering evidence remains degraded.

The acquisition API supports an injected public-page screenshot fallback. Captures must provide a decodable image plus complete public HTTPS source and license provenance; the resulting manifest distinguishes `PUBLIC_PAGE_SCREENSHOT_FALLBACK` from `WEB`, records a content hash, and never fabricates bytes or uses AI image generation. If all methods fail, the result remains `DEGRADED`.

## Capability Dependency Map

Requirements resolution -> semantic compilation -> acceptance freeze -> whole-app generation. Whole-app generation independently feeds backend build, frontend build, asset acquisition, customer repair, and safe delivery. Backend build -> backend runtime -> API acceptance. Frontend build -> frontend runtime -> browser acceptance and visual acceptance. Delivery packaging -> fresh restore verification. Asset acquisition gates only asset-dependent build/render evidence, not independent business/API branches. A missing customer source remains a genuine fatal predecessor for build/runtime/acceptance.

The graph and hard-stop record helper are in [completion_first.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/completion_first.py). The existing Stage 1-7 labels remain for reporting; aggregate stage status is no longer the semantic model for independent capability prerequisites in the new helpers.

## Regression Evidence

Focused completion-first, asset-resilience, semantic, orchestrator, and demo-asset suites: PASS, 43 tests. The final repository-wide health gate is PASS: 535 total tests, 534 passed, and 1 pre-existing opt-in Stage 7 skip. Stage 1–7 and diversity suites, Maven test/package, frontend build, Python/Node syntax, `git diff --check`, and `git fsck --full` all passed. Exact evidence is recorded under `requirement-workflow/runs/stable-hook-contract-20260907/completion-first-hardening-20260907/final-health-4/`.

Framework changes are generic only. Historical V3 artifacts were not modified, V4 was not started, and the V3 customer workspaces were not rerun.

## Required Product Result

Pipeline Execution = COMPLETE  
Quality Result = COMPLETED_WITH_FINDINGS when non-fatal findings remain  
Asset 429 = DEGRADED + continue  
Semantic provider contract failure = deterministic trace fallback when source context is sufficient  
AI image generation = PROHIBITED  
Stage 6 repair budget = unchanged at 2

COMPLETION-FIRST PIPELINE ORCHESTRATION AND V3 BLOCKER HARDENING COMPLETE
