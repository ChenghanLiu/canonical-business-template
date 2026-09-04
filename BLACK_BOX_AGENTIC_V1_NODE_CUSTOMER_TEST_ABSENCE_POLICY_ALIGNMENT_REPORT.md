# Node Customer-Test Absence Policy Alignment

1. **Old Node behavior:** backend verification unconditionally ran `npm test -- --runInBand`, even without a test script. It had no independent Node dependency/build/syntax step. The separate customer-test phase already skipped missing scripts but executed the npm placeholder.
2. **New Node behavior:** detect Node as before, install dependencies, verify a declared build or JavaScript syntax, then independently evaluate and execute declared customer tests.
3. **Missing test script:** NOT_PRESENT. No `npm test` is invoked by the test phase.
4. **Default npm placeholder:** NOT_PRESENT, using exact equality with `echo "Error: no test specified" && exit 1`. No arbitrary shell parsing or heuristic matching.
5. **Real failing declared test:** FAIL. Nonzero test exits are not suppressed.
6. **Build without customer tests:** YES, when dependency installation and build/syntax checks pass.
7. **Dependency failures:** preserved as failing verification, including npm lifecycle/lock failures.
8. **Build failures:** preserved, including a failing declared build or invalid JavaScript syntax.
9. **Runtime failures:** preserved by the unchanged runtime verifier and unchanged Stage-2 gate.
10. **Canonical Stage-2 finding:** YES for genuine test failure; `stage2:customerTests`, owner CUSTOMER_CODE, with the existing evidence reference and Stage-6 routing.
11. **Python behavior:** unchanged.
12. **Maven behavior:** unchanged.
13. **Cross-stack policy:** conceptually consistent: absent customer tests alone are not a build defect.
14. **Master Prompt changed:** NO.
15. **R3 changed/restarted:** NO. Historical run and customer-source fingerprints match.
16. **Stage-6 real revalidation proven:** NO. The existing default revalidator remains synthetic.
17. **Next:** `REPLACE_STAGE6_SYNTHETIC_REVALIDATOR_WITH_REAL_ACCEPTANCE_REVALIDATION`. Mandatory before a future live repair smoke or clean benchmark; not executed here.

Task = ALIGN_NODE_CUSTOMER_TEST_ABSENCE_WITH_GENERIC_BUILD_VERIFICATION_POLICY

Task Type = BOUNDED_GENERIC_CROSS_STACK_VERIFIER_POLICY_FIX

## Implementation

The only production change is [boundary.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:468).

- Structured package.json parsing supplies the scripts map. Missing scripts are allowed; malformed package metadata, non-object scripts, and malformed/empty declared commands fail explicitly.
- Existing Node detection remains package.json-based, with the existing Maven/Python precedence unchanged.
- Dependency verification uses `npm ci --no-audit --no-fund` when package-lock.json or npm-shrinkwrap.json exists, otherwise `npm install --no-audit --no-fund`. An invalid lock fails; there is no fallback install to hide it.
- A declared build runs through `npm run build`. Tests do not substitute for that command.
- There was no legitimate no-build fallback in the old Node verifier. The bounded addition uses the existing command runner with `node --check` on .js/.mjs/.cjs source files. It excludes node_modules, .git, .cache, coverage and symlinks. Each command retains the supplied verifier timeout. It does not infer or run the application's start command.
- With neither a declared build nor checkable JavaScript, verification returns the existing UNSUPPORTED_BUILD_SYSTEM status, not an unverified PASS. Transpiled-language projects should declare their build.
- Customer tests execute separately, once via `npm test`, without the forced Jest-specific argument. Missing scripts and only the exact canonical npm placeholder are absent. Similar-looking noncanonical commands still execute and their failures remain FAIL.
- The same package-script policy applies in the existing backend/frontend customer-test loop. Absent backend tests cannot mask failing frontend tests.
- No new status vocabulary, finding format, repair rule, prompt instruction, or domain-specific production behavior was added.

The backend result records dependencyInstallStatus, buildStatus, syntaxValidationStatus and command evidence. The existing top-level customerTests result remains the authority for customer-test execution: PASS, FAIL or NOT_PRESENT. Node build verification does not execute the declared test command.

Syntax verification is not runtime or business acceptance. Customer-owned tests remain supporting evidence; independent Stage 3/4 acceptance and Stage 5 quality evaluation remain separate. This task does not claim that missing tests are ideal.

## Regression Evidence

The [24 focused tests](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_node_test_policy.py:56) passed in 6.003 seconds. They require real Node/npm executables; missing tools do not silently skip the suite.

| Case | Observed outcome |
| --- | --- |
| Valid source, start script, no test script | Dependency PASS, syntax PASS, customer tests NOT_PRESENT; no repair finding |
| Exact canonical npm no-test placeholder | NOT_PRESENT; no npm test invocation or repair finding |
| Real passing test | PASS; executed once, no forced runner arguments |
| Real failing test | FAIL; backend build remains independently PASS |
| Similar-looking noncanonical failing command | FAIL; not mistaken for placeholder |
| Implicit test.js but no scripts.test | NOT_PRESENT; package scripts remain authority |
| Failing dependency-install lifecycle, no tests | Backend FAIL before build/syntax |
| Invalid dependency lock | FAIL; no fallback installation |
| Failing declared build, no tests | Backend FAIL |
| Successful declared build, no tests | Backend PASS; tests NOT_PRESENT |
| Invalid JavaScript, no build/test scripts | Backend FAIL from real node --check |
| No build and no checkable source | UNSUPPORTED_BUILD_SYSTEM; not false PASS |
| Nested .mjs/.cjs source | Real syntax verification PASS; dependency code excluded |
| Lockfile present | Real npm ci PASS |
| Malformed metadata/empty declared scripts | FAIL, not test absence |
| Missing backend tests plus failing frontend tests | Customer tests FAIL |
| Dependency timeout/missing build executable | Existing environment failure statuses preserved |
| Generic missing-test fixture through Stage-2 executor | PASS_TO_BLACK_BOX_VALIDATION, no findings |
| Real test failure through Stage-2 executor and Stage-6 loader/router/bundle | Canonical finding preserved; REPAIR_REQUIRED; no repair execution |
| Successful build, no tests, failed runtime startup | Stage 2 FAIL; runtime finding preserved; cleanup requested |

The executor integration uses a synthetic in-process provider that writes only temporary fixtures. Actual Node/npm build/test commands execute. No Codex process is invoked. The failed-test fixture exits 9; that exit code remains reachable through the finding's JSON Pointer reference to the saved customerTests result. The generic missing-test fixture has no customer/domain-specific names or rules.

Runtime regression uses the existing runtime verifier with deterministic Docker-command responses: compose up fails, cleanup succeeds. This proves failure accounting and cleanup invocation, not live container reachability. Repair and default-revalidator calls are guarded against execution in these new integration tests.

## Full Verification

Final full Stage 1-7 regression: **231 tests, 230 passed, 1 skipped, 0 failures, 0 errors**, in **42.404 seconds**.

| Suite | Tests | Result |
| --- | ---: | --- |
| Stage 1 | 16 | PASS |
| Stage 2 | 101 | PASS |
| Stage 3 | 19 | PASS |
| Stage 4 | 24 | PASS |
| Stage 5 visual/diversity | 20 | PASS |
| Stage 6 | 20 | PASS |
| Stage 7 | 31 | 30 PASS, 1 existing opt-in skip |
| Focused Node policy, included in Stage 2 | 24 | PASS |
| Existing backend verifier, included in Stage 2 | 11 | PASS, including Python/Maven regressions |
| Existing canonical finding handoff, included in Stage 2 | 23 | PASS |

The skipped test is `test_live_fresh_restore_runtime_and_reachability`; its existing bounded live delivery smoke opt-in was not enabled. No benchmark, live generation, live repair or delivery was run.

The first full regression had one failure: the old Stage-7 isolated Node build fixture contained only a test script, without any build script or JavaScript source. It assumed test execution was build verification. The fixture now includes actual source and explicitly asserts successful dependency and syntax verification. Its standalone regression passed, then the final full suite passed. Production delivery code and its acceptance rules were not changed.

Additional executed checks:
- `mvn test` in backend: PASS, 26 tests, no failures/errors.
- `mvn package` in backend: PASS, including 26 tests and application repackaging.
- `npm run build` in frontend: PASS, vue-tsc and Vite.
- Python syntax: PASS, all 37 black-box Python files compiled in memory without bytecode output.
- Relevant Node syntax: PASS, real synthetic source fixtures and `node --check frontend/dist/assets/index-CRR0xrCq.js` on the freshly built framework frontend bundle.
- `git diff --check`: PASS.
- `git fsck --full`: PASS.
- Changed/new Python-file whitespace: PASS, all four files.

Builds retain nonblocking tool warnings, including the existing frontend chunk-size warning. These were not changed as part of this policy task.

The full regression loaded every test module in the Stage 1, generation, backend_acceptance, browser_acceptance, visual_qa, ui_diversity, repair and delivery test groups through Python unittest. The focused command was:

```sh
python3 -B -m unittest discover -s requirement-workflow/blackbox/generation/tests -p test_node_test_policy.py -v
```

## Cross-Stack Semantics

| Stack | No customer tests | Independent build behavior | Declared test failure |
| --- | --- | --- | --- |
| Python, unchanged | NOT_PRESENT | Dependency and compileall checks may PASS | Declared pytest failure remains FAIL |
| Maven, unchanged | No artificial requirement for discovered tests | Existing mvn test may PASS with zero tests | Nonzero Maven test command remains FAIL |
| Node, aligned | NOT_PRESENT for absent script or exact npm placeholder | Install plus declared build/syntax checks may PASS | Nonzero real npm test remains FAIL |

Maven still records a successful supporting test command as customerTests PASS/count=1, not NOT_PRESENT or a discovered-test count. This is conceptual consistency, not identical commands or a new status-normalization model. The existing isolated Maven no-test project regression executes real Maven and passes. Python's existing no-tests regression also passes unchanged.

## Scope and Immutability

Verified pwd: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`.

Existing modified files:
- requirement-workflow/blackbox/generation/provider/boundary.py
- requirement-workflow/blackbox/generation/tests/test_backend_build_verifier.py
- requirement-workflow/blackbox/delivery/tests/test_portable_delivery.py

New files:
- requirement-workflow/blackbox/generation/tests/test_node_test_policy.py
- node-customer-test-absence-policy-alignment-result.json
- BLACK_BOX_AGENTIC_V1_NODE_CUSTOMER_TEST_ABSENCE_POLICY_ALIGNMENT_REPORT.md

The baseline captured 635 framework source/report files, excluding runs and dependency/build/cache/git outputs. Direct content diffs were reviewed because the black-box subtree was already untracked; a clean tracked git diff alone was not treated as scope proof.

Fingerprints confirm no other existing framework files changed. All 11 historical R3 run files and all 21 R3 customer source/config/result files match the pre-edit hashes, excluding dependency/build/cache outputs. The authoritative diagnosis and handoff reports, requirements, acceptance artifacts and prompt modules remain unchanged.

AST comparison of existing boundary functions reports only verify_backend_build and run_customer_tests changed. detect_backend_kind, verify_python_backend, verify_runtime_startup, stage2_findings and execute_stage2_generation are unchanged. The entire canonical finding contract and Stage-6 implementation retain their original hashes.

No benchmark was resumed or restarted. No R3 package.json, findings, customer source, or historical evidence was edited. No manual acceptance oracle edits or customer-specific production rules were introduced.

## Remaining Gap

The Stage-6 default revalidator still returns synthetic PASS. This policy fix and deterministic finding handoff do not prove Repair -> Rebuild -> Runtime -> Stage 3/4/5 -> Final Acceptance. Runtime reachability behavior was also not strengthened here; the existing Stage-2 runtime function is unchanged.

Recommended next action, not executed:

`REPLACE_STAGE6_SYNTHETIC_REVALIDATOR_WITH_REAL_ACCEPTANCE_REVALIDATION`

Complete that bounded task before a future live repair integration smoke or clean benchmark.

## Required Conclusions

```text
Node Missing Test Script = NOT_PRESENT
Node Default npm No-Test Placeholder = NOT_PRESENT
Node Declared Passing Test = PASS
Node Declared Failing Test = FAIL
Node Backend May Pass Build Verification Without Customer Tests = YES
Node Dependency Install Failure Still Fails Verification = YES
Node Build Failure Still Fails Verification = YES
Node Runtime Failure Still Fails Verification = YES
Node Declared Test Failure Still Produces Customer Failure = YES
Python Customer Tests May Be NOT_PRESENT = YES
Maven Customer Tests May Be Absent Without Artificial Build Failure = YES
Node Customer Tests May Be NOT_PRESENT = YES
Cross-Stack Customer-Test Absence Policy Conceptually Consistent = YES
Missing Node Test Script Produces Repair Finding = NO
Real Declared Node Test Failure Can Produce Canonical Finding = YES
Stage 2→6 Canonical Finding Handoff Preserved = YES
Master Prompt Changed = NO
Canonical Finding Contract Changed = NO
Stage 6 Synthetic Revalidator Changed = NO
R3 Customer Changed = NO
R3 Historical Evidence Changed = NO
Benchmark Restarted = NO
Custom Print-Specific Rules Added = 0
Node-Specific Repair Semantics Added = NO
Second Test Status Model Added = NO
Domain-Specific Production Rules Added = 0
Known Remaining Defect: Stage 6 Synthetic Revalidator = OPEN
Full Repair→Real Revalidation Closed Loop Proven = NO
```

NODE CUSTOMER TEST ABSENCE POLICY ALIGNMENT COMPLETE
