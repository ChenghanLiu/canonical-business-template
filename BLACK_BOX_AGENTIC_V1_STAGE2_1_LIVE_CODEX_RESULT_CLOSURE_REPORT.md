# Black-Box Agentic V1 Stage 2.1 Live Codex Result Closure Report

## Top Summary

1. Why was `generation-result.json` missing?

The live closure smoke failed before Codex agent execution because the provider invoked `codex exec` with `--ask-for-approval` in the wrong position for the installed CLI. The CLI exited with code `2` and never generated customer files or `generation-result.json`.

2. Was the problem prompt-side, provider-side, path-side, or customer-generation failure?

Primarily provider-side CLI mode. A secondary prompt/path contract weakness also existed: the compiled prompt did not embed one exact absolute canonical result path.

3. What exact change closed the boundary?

The provider command now places global Codex options before `exec`, and the compiler now embeds the planned customer workspace, exact canonical result path, and visible deterministic `compiledGenerationPromptHash` into the compiled prompt.

4. Is one canonical result path now enforced?

Yes. The canonical path is `<approved customer root>/<run-id>/customer/generation-result.json`.

5. Does framework still avoid synthesizing results?

Yes. Missing result files fail closed and are not fabricated.

6. Did the new live Codex smoke produce a valid result?

No. The single allowed Stage 2.1 live smoke exposed the provider CLI option-order bug and failed before generation.

7. Did backend build pass?

Repository backend regression passed. The live smoke backend build was not reached.

8. Did frontend build pass?

Repository frontend regression passed. The live smoke frontend build was not reached.

9. Did runtime startup pass?

Live smoke runtime startup was not reached.

10. Was business acceptance executed?

No.

11. Is Stage 2 now live-closure proven?

No. The boundary code is fixed and tested, but the one permitted live smoke did not reach valid customer generation.

12. What is the next stage?

Do not start Stage 3 until a fresh authorized live closure smoke passes. The intended next implementation stage after closure is `IMPLEMENT_BLACK_BOX_AGENTIC_V1_BACKEND_API_ACCEPTANCE`.

## Diagnosis

Diagnosis artifact:

`stage2-live-generation-result-diagnosis.json`

Observed Stage 2.1 live smoke:

- Run id: `stage21-live-smoke-20260902193348`
- Customer workspace: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage21-live-smoke-20260902193348/customer`
- Expected result path: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage21-live-smoke-20260902193348/customer/generation-result.json`
- Observed result path: none
- Provider cwd: customer workspace
- Codex exit status: `2`
- stderr summary: `error: unexpected argument '--ask-for-approval' found`
- Wrong-path evidence: none
- Result settle: `2.0` seconds, not found

Root cause classification:

`E_CODEX_CLI_OUTPUT_CAPTURE_BEHAVIOR_DIFFERS_FROM_ASSUMED_BEHAVIOR`

Secondary classifications:

- `A_PROMPT_DID_NOT_MAKE_ARTIFACT_EMISSION_SUFFICIENTLY_EXPLICIT`
- `C_PROVIDER_WORKING_DIRECTORY_OUTPUT_PATH_CONTRACT_WAS_NOT_EXPLICIT`

## Implemented Fix

- Added planned customer workspace and canonical result path helpers.
- The executor now computes the workspace and result path before prompt compilation.
- The compiled prompt now contains the exact absolute `generation-result.json` path.
- The compiled prompt now contains a visible deterministic `compiledGenerationPromptHash`.
- The result loader now validates the exact canonical path only.
- The result loader rejects missing, empty, malformed, schema-invalid, wrong-workspace, wrong-hash, and self-grading results.
- The provider records stdout/stderr summaries, result-settle timing, and wrong-path evidence.
- The provider no longer recursively searches the workspace for a result.
- The framework still does not synthesize a missing result.
- The Codex CLI command shape was corrected to:

```text
codex --ask-for-approval never --sandbox danger-full-access exec --cd <customer-workspace> --skip-git-repo-check -
```

## Test Summary

- canonical result-path tests: PASS
- missing-result tests: PASS
- wrong-path tests: PASS
- malformed-result tests: PASS
- schema-validation tests: PASS
- path-safety tests: PASS
- provider timing/capture tests: PASS
- Stage-2 regression tests: PASS
- Stage-1 regression tests: PASS
- combined Stage 1 + Stage 2.1 tests: PASS, `51` tests
- syntax validation: PASS
- `git diff --check`: PASS
- `git fsck --full`: PASS
- backend `mvn test`: PASS, `26` tests
- backend `mvn package`: PASS
- frontend `npm run build`: PASS

## Live Smoke Final Lines

Live Codex Closure Smoke Executed = YES
Live Codex Closure Smoke Used Compiled Master Prompt = YES
Live generation-result.json Present = NO
Live generation-result.json Schema Valid = NO
Framework Changes During Live Smoke = 0
Frozen Acceptance Plan Changes During Live Smoke = 0
Live Smoke Backend Build = NOT_REACHED
Live Smoke Frontend Build = NOT_REACHED
Live Smoke Runtime Startup = NOT_REACHED
Live Smoke Frontend Reachable = NOT_REACHED
Live Smoke Backend Reachable = NOT_REACHED

## Required Final Lines

Task = FIX_BLACK_BOX_AGENTIC_V1_LIVE_CODEX_GENERATION_RESULT_EMISSION_AND_CAPTURE
Task Type = BLACK_BOX_AGENTIC_STAGE_2_1_LIVE_INTEGRATION_CLOSURE
Original Live Smoke generation-result.json Present = NO
Original Root Cause Classification = E_CODEX_CLI_OUTPUT_CAPTURE_BEHAVIOR_DIFFERS_FROM_ASSUMED_BEHAVIOR
Canonical Generation Result Path Implemented = YES
Provider Deterministically Captures Canonical Result Path = YES
Framework Synthesizes Missing Generation Result = NO
Recursive Workspace Search For Result = NO
Generation Result Schema Validation = REQUIRED
Codex Exit Code Alone Grants Success = NO
Business Acceptance Executed In Stage 2.1 = NO
Custom Runtime Interface DSL Added = NO
Generated Source Scanner Added = NO

BLACK-BOX AGENTIC V1 STAGE 2.1 LIVE CODEX RESULT CLOSURE INCOMPLETE
