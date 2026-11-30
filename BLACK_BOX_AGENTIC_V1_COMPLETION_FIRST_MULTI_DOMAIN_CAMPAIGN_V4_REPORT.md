# Black-Box Agentic V1 Completion-First Multi-Domain Campaign V4

## Direct Answers

1. Two of three produced inspectable customer artifacts.
2. Two of three reached whole-app generation.
3. Zero reached API acceptance.
4. Zero reached browser acceptance.
5. Zero reached Visual QA.
6. Zero required Stage 6.
7. Zero recovered by Stage 6.
8. Zero produced delivery artifacts.
9. Zero fully passed.
10. Completion-first was better than V3 for generation and inspectable artifacts, but acceptance reach was not improved in this run.
11. Yes. Asset degradation, provider outcomes, and missing acceptance artifacts remained truthful.
12. No unnecessary whole-pipeline hard stop was observed after successful generation; S1 stopped on a campaign-input setup defect and S2/S3 stopped at an acceptance-binding prerequisite that could not safely be invented.

## V3 Comparison

| Metric | V3 | V4 | Delta |
|---|---:|---:|---:|
| Systems reaching generation | 1/3 | 2/3 | +1 |
| Inspectable artifacts | 1/3 | 2/3 | +1 |
| Systems reaching API acceptance | 0/3 | 0/3 | 0 |
| Systems reaching browser acceptance | 0/3 | 0/3 | 0 |
| Systems reaching Visual QA | 0/3 | 0/3 | 0 |
| Delivery artifacts produced | 0/3 | 0/3 | 0 |
| Full E2E PASS | 0/3 | 0/3 | 0 |
| Unnecessary hard stops | 0 | 0 | 0 |

## Per-System Results

- S1: Stage 1 PASS; generation NOT_REACHED because the fresh campaign fixture omitted `requirements/input-scope.md`; no customer artifact.
- S2: Stage 1 PASS; whole-app generation PASS; Maven/backend, frontend build, runtime startup, and HTTP readiness evidence reached `COMPLETED_WITH_FINDINGS` with degraded assets; adapter generation was NOT_REACHED because the fresh adapter-generation prompt was not materialized.
- S3: Same Stage 1 and Stage 2 outcome as S2; fresh customer source exists at `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/s3-property-repair-zh/customer`.

Both generated systems have source hashes and generated backend/frontend structure. No manual customer source edits, acceptance truth mutations, AI-generated images, or repair rounds occurred.

## Metrics

Pipeline Completion Rate = 2/3  
Inspectable Artifact Rate = 2/3  
Business Acceptance Reach Rate = 0/3  
Full Acceptance Pass Rate = 0/3  
Delivery Production Rate = 0/3  
Fresh Restore Execution Rate = 0/3  
Full E2E PASS Rate = 0/3

Asset failures killed whole pipelines = 0. Semantic provider failures with safe fallback still hard-stopped = 0. Model-inferred primary selectors for hook-covered obligations = 0 measured. Stable-hook failures and binding execution were NOT_REACHED for S2/S3 because the campaign adapter prompt artifact was absent.

## Frozen Framework And Integrity

Framework baseline and final hash: `371d09a6ec285011d4320c63160c3fcaaebc77360838c6bd98bfcf38cadee351`. Framework functional/test changes, prompt changes, stable-hook contract changes, repair-policy changes, and acceptance truth mutations during V4: `0`. Historical V3 artifacts were not modified. V4 did not repair the framework.

## Assessment

Completion-first produced more useful outcomes than V3 in this sample because two systems reached generation and created inspectable applications, compared with one in V3, while preserving degraded asset truth. It did not yet demonstrate more business acceptance because the fresh campaign runner lacked the required adapter-prompt materialization step. This is a generic campaign orchestration defect to harden before another frozen measurement; it must be fixed between lineages, followed by a new three-system campaign.

Completion-First Classification = `MIXED_BUT_NET_POSITIVE`  
Product Readiness = `PROMISING_BUT_UNSTABLE`  
Controlled Customer Demo Recommendation = `NO_GO_CONTINUE_STABILIZATION`

Per-system machine results are in `requirement-workflow/runs/completion-first-multi-domain-campaign-v4-20260907T100000Z/completion-first-v4-s{1,2,3}-result.json`; campaign result is `completion-first-multi-domain-campaign-v4-result.json`.
