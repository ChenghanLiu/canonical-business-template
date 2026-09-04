# BLACK-BOX AGENTIC V1 STAGE 6 BOUNDED REPAIR REPORT

Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`
Commit/base state: `41a866c`
Prior Stage 1-5 status: PASS

## Summary

Stage 6 bounded repair is implemented as a generic, evidence-driven controller. It routes only customer-owned failures to a real Codex repair provider, permits changes only inside one validated customer workspace, caps execution at two rounds, and independently revalidates build, runtime, Stage 3, Stage 4, and Stage 5 evidence before granting PASS.

The repair agent receives frozen failure evidence and may change customer functional source and customer runtime configuration. Protected acceptance assets and the framework are hashed before repair and verified after each round. Framework, environment, and acceptance-adapter failures block without consuming repair budget.

## Implementation

- Repair controller: `requirement-workflow/blackbox/repair/bounded_repair.py`
- Package entry point: `requirement-workflow/blackbox/repair/__init__.py`
- Regression suite: `requirement-workflow/blackbox/repair/tests/test_bounded_repair.py`
- Repair artifacts per round: frozen evidence bundle, compiled repair prompt, prompt manifest, structured repair result, source hashes, changed-file inventory, and independent revalidation result
- Final artifacts: canonical bounded repair result and human-readable bounded repair report

The implementation collects obligation-level backend and browser failures plus blocking visual and template-collapse findings. It preserves HTTP/readback/auth evidence, screenshots, network and console evidence, responsive findings, and prior-round history in bounded form.

The Codex provider is rooted at the validated customer workspace. Symlinks escaping that workspace are rejected. Protected files and directories are snapshotted, the framework tree hash is verified after every round, and a structured repair result is validated against the expected round and customer workspace.

## Routing And Budget

`CUSTOMER_CODE` and `CUSTOMER_UI` findings are repairable. `FRAMEWORK`, `ENVIRONMENT`, `ACCEPTANCE_ADAPTER`, `BROWSER_ADAPTER`, and delivery-owned findings are blocking and consume zero rounds.

The V1 round limit is a hard maximum of two. A caller cannot configure three rounds. Zero repairable findings execute zero rounds. Each completed round records source hashes, changed files, remaining required findings, newly introduced regressions, protected-asset verification, and full revalidation evidence.

## Revalidation

A repair result is only an agent claim. PASS is granted only after the independent revalidator returns structurally valid results for all five gates: customer build, runtime startup, Stage 3 backend acceptance, Stage 4 browser acceptance, and Stage 5 visual/UI-diversity acceptance.

The regression suite proves one-round convergence, two-round convergence, budget exhaustion without a third round, regression detection, acceptance and framework tamper rejection, symlink escape rejection, and rejection of fake test-pass patches through behavioral revalidation.

## Verification

- Stage 6 focused regression: PASS, 19 tests
- Combined Stage 1-6 regression: PASS, 144 tests
- Python syntax: PASS
- `mvn test`: PASS, 26 tests
- `mvn package`: PASS
- `npm run build`: PASS
- `git diff --check`: PASS
- `git fsck --full`: PASS

The frontend build emitted only the existing large-chunk advisory; compilation and production bundling completed successfully.

Live Repair Smoke Executed = NO
Live Repair Smoke Reason = Optional live execution was intentionally omitted because deterministic provider, boundary, convergence, tamper, and full-revalidation tests cover the Stage 6 framework without spending a customer Codex generation run; no Stage 7 or final benchmark was run.

## Required Final Lines

Task = IMPLEMENT_BLACK_BOX_AGENTIC_V1_BOUNDED_REPAIR
Task Type = BLACK_BOX_AGENTIC_STAGE_6_IMPLEMENTATION
Architecture = REQUIREMENTS_DRIVEN_BLACK_BOX_AGENTIC_V1
Primary Repair Principle = CUSTOMER_BUGS_REPAIRED_IN_CUSTOMER_SOURCE

CUSTOMER_CODE Findings Eligible For Repair = YES
CUSTOMER_UI Findings Eligible For Repair = YES
FRAMEWORK Findings Consume Repair Budget = NO
ENVIRONMENT Findings Consume Repair Budget = NO
ACCEPTANCE_ADAPTER Findings Consume Repair Budget = NO

Repair Agent May Modify Customer Functional Source = YES
Repair Agent May Modify Customer Runtime Configuration = YES
Repair Agent May Modify Framework = NO
Repair Agent May Modify Frozen Acceptance Plan = NO
Repair Agent May Modify Backend Acceptance Tests = NO
Repair Agent May Modify Browser Acceptance Tests = NO
Repair Agent May Modify Visual Rules = NO

Maximum Repair Rounds = 2
Third Repair Round Possible = NO
Repair Budget Enforced = YES
Zero Repairable Findings Execute Zero Rounds = YES

Customer Build Revalidated After Repair = YES
Runtime Revalidated After Repair = YES
Stage 3 Revalidated After Repair = YES
Stage 4 Revalidated After Repair = YES
Stage 5 Revalidated After Repair = YES
Stage 3→Stage 4 State Isolation Preserved = YES
Full Final Acceptance Required Before PASS = YES

Backend Evidence Supplied To Repair = YES
Browser Evidence Supplied To Repair = YES
Visual Evidence Supplied To Repair = YES
Repair Result Alone Grants PASS = NO

Missing Dependency Can Be Repaired Without Framework Patch = YES
Port Configuration Can Be Repaired Without Framework Port Rule = YES
API Bug Can Be Repaired Without Response Extraction DSL = YES
UI Bug Can Be Repaired Without Selector DSL = YES
Visual Bug Can Be Repaired Without Fixed Layout Rules = YES
Single Customer Failure Causes Master Prompt Revision = NO
Domain-Specific Production Rules Added = 0

Custom Endpoint DSL Added = NO
Custom Response Extraction DSL Added = NO
Custom Runtime Role Mapping DSL Added = NO
Custom Selector DSL Added = NO
Custom Root-Cause DSL Added = NO
Generated Source Scanner Added = NO

Initial Required Findings = 1
Repair Rounds Executed = 1
Round 1 Remaining Findings = 0
Round 2 Remaining Findings = NOT_RUN
Final Required Findings = 0
Repair Budget Exhausted = NO

Stage 6 Generic Framework Complexity = LOW
Customer-specific Complexity Lives In Codex Prompt/Customer Source = YES
Open-ended Customer Semantic Modeling Introduced = NO

Recommended Next Action = IMPLEMENT_BLACK_BOX_AGENTIC_V1_PORTABLE_DELIVERY

BLACK-BOX AGENTIC V1 STAGE 6 BOUNDED REPAIR COMPLETE
