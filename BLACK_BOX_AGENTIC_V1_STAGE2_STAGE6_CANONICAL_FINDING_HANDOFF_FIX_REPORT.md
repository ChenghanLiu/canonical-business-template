# Canonical Finding Handoff Fix

1. **Authoritative contract:** [findings.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/findings.py:6), version `black-box-finding-v1`, with one constructor and strict validators.
2. **Canonical models:** 1 active model. Historical incompatible R3 evidence remains preserved, not accepted as a second model.
3. **Stage-2 production:** [stage2_findings()](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:545) constructs canonical findings from independent backend/frontend build, customer-test and runtime check failures; execute_stage2_generation persists them in its result.
4. **Pre-acceptance linkage:** obligationId and sourceRequirementIds can be absent. No fake acceptance links are created.
5. **Direct Stage-6 routing:** YES. [load_findings()](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:142) accepts the emitted Stage-2 result's findings without manual reshaping.
6. **Build/runtime evidence:** references point to the preserved check result and full logs. They survive loading, routing, bundling and prompt compilation.
7. **Stage 3/4/5 compatibility:** YES. Their existing collection path now uses the same constructor and preserves native evidence and acceptance links.
8. **Non-customer budget:** environment/framework/adapter findings block with zero repair rounds.
9. **Compatibility aliases:** none added; legacy id/owner/summary/source dictionaries fail validation.
10. **Fake obligation IDs:** none.
11. **Node missing-test policy:** unchanged and still OPEN.
12. **Synthetic/default revalidation:** unchanged and still OPEN.
13. **R3 modification/salvage:** none; customer and historical artifact fingerprints match.
14. **Next task:** `ALIGN_NODE_CUSTOMER_TEST_ABSENCE_WITH_GENERIC_BUILD_VERIFICATION_POLICY`.

Task = FIX_STAGE2_TO_STAGE6_CANONICAL_FINDING_HANDOFF

Task Type = BOUNDED_GENERIC_CLOSED_LOOP_INTEGRATION_FIX

## Architecture Before and After

Before:

```text
Stage 2 check failure
 -> manually assembled finding JSON
 -> incompatible keys
 -> Stage 6 BLOCKED, with context stripped from the reported finding
```

After:

```text
Stage 2 check failure -> stage2_findings ----+
Stage 3/4/5 existing failure collection ----+-> make_finding / validate_finding
                                          -> Stage 6 load / ownership route
                                          -> evidence bundle / repair prompt
```

There is one internal finding contract. Native API/browser/visual result artifacts remain evidence, not competing repair-finding schemas. No compatibility translation layer, new stage, or orchestration rewrite was introduced.

The former contract was implicit in Stage 6's dictionary constructors and summary allowlist. Moving this small contract to a neutral module removes the need for a generation producer to import repair orchestration. Only three production files changed: the new shared contract, existing Stage-2 boundary, and existing Stage-6 controller.

## Contract and Ownership

The contract requires:
- findingId: non-empty stable identity.
- stage: non-empty producer origin.
- failureOwner: a recognized existing owner value.
- expectedResult and actualResult: non-empty generic check expectations and observed failure.
- evidenceRefs: an array of evidence-reference strings.

Optional context consists of obligationId, sourceRequirementIds and an opaque JSON evidence object. Either a reference or inline evidence must exist. An absent/null obligation ID is valid. Unknown fields, malformed types, missing core fields, unsupported wrapper versions, invalid owners and duplicate finding IDs fail with FRAMEWORK_FINDING_CONTRACT_ERROR.

The authority for repairability is the shared REPAIRABLE_OWNERS set, consumed by Stage 6: CUSTOMER_CODE and CUSTOMER_UI are eligible. Existing non-repair owner labels remain recognized and blocked, including ENVIRONMENT, FRAMEWORK, ACCEPTANCE_ADAPTER, BROWSER_ADAPTER, DELIVERY and the existing CUSTOMER_RUNTIME label. This task does not broaden runtime-owner repair policy. The former browser-owner alias conversion was removed; its native owner remains non-repairable.

Stage-2 failed checks use their explicit failureOwner when provided. In its absence the producer classifies ordinary FAIL as CUSTOMER_CODE, environment-blocked/timeouts as ENVIRONMENT, and unsupported verifier systems as FRAMEWORK. This uses check outcomes, not customer source, package names, endpoints or business semantics. Malformed canonical core fields are never inferred by the consumer.

Existing PASS, NOT_PRESENT and NOT_RUN check statuses remain non-finding outcomes under the existing verifier policy. No Stage-2 success gate or test-absence rule was changed.

## Producer and Consumer Locations

| Responsibility | Exact implementation |
| --- | --- |
| Contract/version/constructor/validation | [findings.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/findings.py:6) |
| Stage-2 finding production | [boundary.py:stage2_findings](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:545) |
| Persist findings with Stage-2 result | [boundary.py:execute_stage2_generation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:582) |
| Existing Stage-3/4/5 finding creation | [bounded_repair.py:collect_findings](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:98) |
| Stage-6 input loader | [bounded_repair.py:load_findings](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:142) |
| Ownership routing | [bounded_repair.py:route_findings](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:157) |
| Evidence bundling | [bounded_repair.py:evidence_bundle](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:164) |
| Full finding retention / bounded prompt excerpts | [bounded_repair.py:summarize_finding](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/bounded_repair.py:177) |

Future orchestration passes the framework-written stage2-generation-result.json to the existing Stage-6 --initial-findings argument. It must not create an alternative id/owner/summary dictionary.

The loader also retains the existing Stage-3/4/5 wrapper collection path. Explicit empty canonical findings are respected instead of triggering truthiness-based fallback. Malformed direct findings fail before provider invocation, and direct run_bounded_repair input is validated before output creation.

## Evidence and Identity

Stage-2 references use the actual evidence artifact path plus a JSON Pointer fragment, for example `<run>/stage2-generation-result.json#/backendBuild`. This resolves to an existing check object after the framework emits the result, independent of the caller's working directory. These are run-local references, not a new portable-delivery manifest or a customer API description.

The complete stdout/stderr and nested runtime command results remain in the Stage-2 artifact. Findings carry a bounded actual-result summary and references rather than copied large logs. The focused test resolves those references and checks the log content.

Stage-3/4 collection retains the complete native obligation result in opaque evidence, including side-effect/read-back data that the old summary allowlist dropped. Existing browser/network/console/screenshot references are preserved. Stage-5 collection retains visual/diversity measurements and includes screenshots stored on the visual result itself.

Evidence bundles keep complete inline evidence. Only prompt excerpts may be bounded; references remain present, and the full bundle is still available. There is no typed build/HTTP/browser/visual evidence ontology.

Stage-2 finding IDs are deterministic: stage2:backendBuild, stage2:frontendBuild, stage2:customerTests and stage2:runtimeStartup. Distinct checks cannot collide in one result; repeated failure of the same check preserves its ID. A passing rerun emits no finding for that check. This supports handoff/convergence bookkeeping without fake business obligations. Live repair and independent revalidation are not claimed.

## Verification

The final full suite completed successfully in 44.430 seconds: **207 tests, 206 passed, 1 skipped, 0 failures, 0 errors**.

| Suite | Tests | Outcome |
| --- | ---: | --- |
| New focused finding-handoff tests | 23 | All PASS; included in Stage 2 |
| Stage 1 | 16 | PASS |
| Stage 2 | 77 | PASS, including the 23 new tests |
| Stage 3 | 19 | PASS |
| Stage 4 | 24 | PASS |
| Stage 5 visual/diversity | 20 | PASS |
| Stage 6 | 20 | PASS |
| Stage 7 | 31 | 30 PASS; 1 existing opt-in live smoke skipped |
| Full Stage 1-7 | 207 | PASS with the documented skip |

The skipped test is the existing `test_live_fresh_restore_runtime_and_reachability`; its RUN_STAGE7_LIVE_SMOKE opt-in was not enabled. No fresh delivery or benchmark was run.

The new [integration test](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_finding_handoff.py:215) uses a synthetic generation provider and a deterministic failed command with the real Stage-2 executor/verifier dispatch. It verifies persisted finding production, Stage-6 loading, ownership routing and bundle preparation. It stops before Codex repair. Guarded provider/default-revalidator methods raise if unexpectedly invoked.

Other focused cases cover backend/runtime failure, no obligation IDs, stable/distinct finding IDs, environment/framework/adapter zero-round routing, Stage-3/4 linkage, Stage-5 evidence, malformed/legacy input rejection, wrapper version rejection, reference preservation into bundles/prompts, and full-evidence retention.

Existing Stage-6 test helpers were updated to the single contract's evidenceRefs/evidence fields; acceptance behavior and expected outcomes were not weakened. Their mocked revalidation tests remain controller tests, not proof that the default production revalidator executes real acceptance.

Additional checks:
- Python syntax: PASS, 36 black-box Python files compiled in memory.
- Relevant Node syntax: PASS, `node --check frontend/dist/assets/index-CRR0xrCq.js` on the freshly built framework frontend bundle; no Node source was changed.
- `mvn test`: PASS, 26 tests, zero failures/errors.
- `mvn package`: PASS, including 26 tests and application repackaging.
- `npm run build`: PASS, including vue-tsc and Vite.
- `git diff --check`: PASS.
- `git fsck --full`: PASS.
- Changed Python-file whitespace check: PASS for all 5 changed/new code and test files.

Because the existing black-box subtree is untracked in this workspace, review also compared changed files directly with their captured pre-edit contents and inspected new files. A clean tracked git diff alone was not used as proof of a narrow change.

## Scope Audit

Existing modified files:
- requirement-workflow/blackbox/generation/provider/boundary.py
- requirement-workflow/blackbox/repair/bounded_repair.py
- requirement-workflow/blackbox/repair/tests/test_bounded_repair.py

New implementation/test files:
- requirement-workflow/blackbox/findings.py
- requirement-workflow/blackbox/generation/tests/test_finding_handoff.py

The only other additions are this report and the requested [machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/stage2-stage6-canonical-finding-handoff-fix-result.json).

Before/after fingerprints confirmed all 11 R3 run files and all 21 R3 customer source/config/result files were unchanged, with dependency/build/cache outputs excluded from source comparison. The original diagnosis artifacts, requirements, acceptance artifacts and generation prompt modules also remain unchanged.

Exact function-body comparisons confirm verify_backend_build, run_customer_tests, verify_python_backend, verify_runtime_startup and default_revalidator are unchanged. The existing default revalidator selection is unchanged. Only post-check finding production/consumption changed.

Code review found no second active finding model, field alias layer, customer-specific rule, fake acceptance linkage, Node-specific repair rule, new DSL, or unrelated generation/delivery/browser/visual behavior rewrite.

## Remaining Known Gaps

1. **Node missing-test policy remains OPEN.** The current backend verifier still invokes npm test even when no test script exists. This task does not repair the R3 backend or imply R3 would now pass Stage 2.
2. **Stage-6 synthetic/default revalidator remains OPEN.** It still returns synthetic PASS. Receiving and routing a finding correctly does not prove Repair -> Rebuild -> real Stage 3/4/5 -> Revalidate.

Required next action:

`ALIGN_NODE_CUSTOMER_TEST_ABSENCE_WITH_GENERIC_BUILD_VERIFICATION_POLICY`

The next known dependency after Node-policy alignment is `REPLACE_STAGE6_SYNTHETIC_REVALIDATOR_WITH_REAL_ACCEPTANCE_REVALIDATION`. The order remains handoff -> Node policy -> real revalidation -> focused live repair integration smoke -> fresh benchmark. None of these later actions was executed here.

## Required Conclusions

“PROVEN” below means the deterministic integration through Stage-6 routing/bundling established in this task. No new live generation or repair run is implied.

```text
Canonical Finding Model Count = 1
Stage 2 Canonical Finding Producer Implemented = YES
Stage 2 Uses Canonical Stage 6 Finding Contract = YES
Stage 3 Compatible With Canonical Finding Contract = YES
Stage 4 Compatible With Canonical Finding Contract = YES
Stage 5 Compatible With Canonical Finding Contract = YES
Pre-Acceptance Finding Without Obligation ID Supported = YES
Fake Obligation IDs Required = NO

Stage 2 CUSTOMER Finding Routes To Stage 6 = YES
Stage 2 ENVIRONMENT Finding Consumes Repair Budget = NO
Stage 2 FRAMEWORK Finding Consumes Repair Budget = NO
Stage 2 ACCEPTANCE_ADAPTER Finding Consumes Repair Budget = NO

Stage 2 Build Evidence Preserved Into Repair Bundle = YES
Stage 2 Runtime Evidence Preserved Into Repair Bundle = YES
Stage 3 Acceptance Linkage Preserved = YES
Stage 4 Acceptance Linkage Preserved = YES
Stage 5 Visual Evidence Remains Supported = YES
Large Typed Evidence Ontology Added = NO

Second Finding Schema Added = NO
Compatibility Field Alias Layer Added = NO
Custom Print-Specific Finding Rules Added = 0
Node-Specific Repair Semantics Added = NO
Endpoint/Response/Role/DTO DSL Added = NO
Domain-Specific Production Rules Added = 0

Node Missing npm test Policy Changed In This Task = NO
Stage 6 Synthetic Revalidator Changed In This Task = NO
R3 Customer Modified = NO
R3 Findings Rewritten = NO
Benchmark Restarted = NO

Stage 2→6 Pre-Acceptance Handoff Integration Test = PASS
Stage 2 Build Failure Handoff = PASS
Stage 2 Runtime Failure Handoff = PASS
Stage 3 Finding Compatibility = PASS
Stage 4 Finding Compatibility = PASS
Stage 5 Finding Compatibility = PASS
Full Stage 1–7 Regression = PASS
Python Syntax Validation = PASS
git diff --check = PASS
git fsck --full = PASS

Known Remaining Defect: Node Missing-Test Policy = OPEN
Known Remaining Defect: Stage 6 Synthetic Revalidator = OPEN
Canonical Finding Handoff Defect = CLOSED

Generate→Build Failure→Canonical Finding→Stage 6 Routing = PROVEN
Stage 6 Repair→Real Stage 3/4/5 Revalidation = NOT_PROVEN_IN_THIS_TASK
```

STAGE 2→6 CANONICAL FINDING HANDOFF FIX COMPLETE
