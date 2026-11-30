# Stable acceptance hook contract

Status: COMPLETE

Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`

No V3, other benchmark, customer generation or historical adapter regeneration ran.
The pre-implementation audit/design is `STABLE_ACCEPTANCE_HOOK_DESIGN.md`.

## Audit and implementation

Before: frozen obligation IDs fed generated bindings.cjs callbacks. Authoring selected
one of five explicit strategies (text, label, role/name, testId, CSS), optional
fallbacks and an independent control witness. `freeze_bindings` ran inspect and
host validation; `adapter_runner.cjs` executed real Playwright and native Stage 4
validators remained authoritative. The generation prompt carried the plan but no
shared selector assignment. Generic browser/session/evidence execution was already
host-owned and remains so.

After: `acceptance_hooks.assign_hooks` derives compact ASCII hook roots from frozen
obligation identity. Collision groups are ordered by frozen ID and receive stable
suffixes. No translated visible copy, random ID or domain vocabulary is involved.
The unchanged frozen plan hash binds the implementation contract. Prompt compilation
embeds the exact contract and its hash before the whole-app generation call, and
records it in the existing generation prompt manifest.

Automatic primary roots cover REQUIRED positive typed browser ACTION obligations.
API-only, pure VISUAL, PROPERTY/aggregate and negative-absence observations are not
forced into action selectors. This is deliberate applicability, not an obligation
exclusion: their existing acceptance and deterministic observation logic remain.
No obligation was added, removed, reworded or rerouted by hook assignment.

For each covered action the generator materializes its exact data-testid. Supporting
fields, actions and observables use the same prescribed derivation from the root,
surface kind and UTF-8-encoded stable implementation key. Exact primary IDs and
the supporting derivation are assigned before generation. Concrete form field keys
and page coordinates are declared once by generation because the frozen WHAT-to-prove
plan intentionally has no implementation field/route catalog. The binding author
imports those keys and never independently names or guesses selector IDs.

The small customer `acceptance-hooks.json` declaration contains only a contract hash
and surface metadata: obligation, kind/key, derived ID, page prefix, actor and
repeated/single scope. It contains no executable workflow, assertion, route program
or second business-truth model. This bridges generation and acceptance without
requiring frontend source/DOM selector inference. Before authoring, Stage 2 checks
the declaration through its existing customer finding/repair handoff. No repair
router or budget was changed. Early real revalidation checks it again.

`adapter_runtime.binding_authoring_prompt` supplies the frozen plan, the exact same
contract and validated declarations alongside the existing SDK authoring guidance.
`freeze_bindings` imports them into the existing API/browser/visual/state manifests,
runs host validation, and binds declaration hashes to that receipt. A changed
declaration or binding cannot reuse stale host validation. Source hashes are checked
around hook-aware binding validation. No separate selector engine/framework was
introduced: `hook_lookup.cjs` is a helper inside the existing host Playwright runner.

## Runtime and ownership

Generated callbacks use `ctx.hook(obligationId, kind, key, recordKey?)` with the
existing click/fill/text/expectText/validateControl operations. Hook-covered browser
workflows cannot substitute inferred text/CSS selectors. A primary hook must actually
be exercised; a vacuous callback does not satisfy that contract.

Host witnesses use the actual served page, with bounded attachment waiting, exact
DOM identity, expected cardinality, visibility, enabled/editable state where needed,
accessible role/name, and action trial-click interactability. A verified page/actor
context is required. Page prefix is checked against the actual browser URL; actor
meaning stays in the frozen customer callback, which must navigate and perform
fresh identity readback with assertions. The host does not invent login semantics
or claim that a string label alone independently proves business authorization.
All existing Stage 3/4 authorization obligations remain mandatory.

| Condition | Owner/result |
| --- | --- |
| Required declared hook missing, duplicated, hidden, disabled or inaccessible | CUSTOMER_CODE / FAIL / repairable |
| Binding references a different or undeclared hook, substitutes selectors, omits required witnesses, or uses the wrong context | ACCEPTANCE_BINDING / BLOCKED |
| Correct declared hook exists in exact served DOM but deterministic locator disagrees/fails | FRAMEWORK / BLOCKED |
| Host browser cannot launch | Existing ENVIRONMENT behavior |

Host validation attempts every declared surface. A real customer failure may stop
a workflow early and is retained for independent Stage 4/repair, not converted to
an assertion PASS. Without such a failure, omitted witnesses block binding freeze.
Missing required hooks cannot be silently recovered by finding a same-text button.
The existing two-round Stage 6 route accepts customer-owned hook findings; frozen
hook declarations/IDs remain authoritative during repair and rebuild/revalidation.

Repeated rows use real stable runtime business keys encoded under the root; no
list index or unguaranteed seed database ID is required. Exact-token aliases via
data-acceptance-hooks allow one real control/row to support multiple obligations
without duplicating UI controls. Modal portals and responsive DOM placement do not
affect identity. Native/ARIA interactive roles, including component menuitems, remain
accessible. Layout, styling, component library and frontend framework remain free.

## S1 and complexity

The historical S1 generated synthetic witness and its missing-charset evidence were
not edited or rerun. Hook-covered authoring no longer needs to synthesize HTML to
infer an accessible-name selector. The current deterministic host already had zero
synthetic selector-discovery steps, so this task does not claim to have deleted a
nonexistent host subsystem. The historical fixture remains preserved; its standalone
encoding regression still passes. Unrelated readiness checks are retained.

Measured equivalent generated-style fixtures are `repair/tests/fixtures/selector-before.cjs`
and `selector-after.cjs`. Both run in real Playwright against the same served fixture,
fill the field, make one real POST and assert the observed counter readback. They
are deterministic comparison fixtures, not transcripts from a new model/customer run.

| Measurement | Before | After |
| --- | ---: | ---: |
| Inferred selector strategies available for a hook-covered workflow | 5 | 0 |
| Deterministic contract-hook lookup paths for that workflow | 0 | 1 |
| Generated selector responsibilities: primary choice, fallbacks, independent witness | 3 | 0 |
| Current host synthetic selector-discovery steps | 0 | 0 |
| Historical S1 synthetic discovery check needed for covered authoring | 1 | 0 |
| Equivalent workflow binding physical LOC | 18 | 9 |

Five legacy selector strategies remain for historical and non-hook observations;
they were not falsely counted as deleted framework code. Remaining generated work
is ordered workflow code, login/identity assertions, selecting declared implementation
keys, acquiring runtime record identity and non-hook observations. The contract
removes selector guessing, not the need to implement honest business assertions.

Net framework physical LOC added: 271 (174 in the two new modules, 97 integration
lines). This includes comments and embedded generation instructions and excludes
tests/docs/reports. Integration counts come from this task's edit blocks, not the
already-dirty repository HEAD. Metadata and host validation grow while generated
selector responsibility shrinks; LOC reduction alone is not the success criterion.
Auditable counts are in `requirement-workflow/runs/stable-hook-contract-20260907/complexity-measurement.json`.

## Verification and preservation

Final receipt: `requirement-workflow/runs/stable-hook-contract-20260907/full-2/verification-result.json`.
All 24 new focused tests pass; full regression is 530 run = 529 passed + one existing
skip. Final full verification duration: 275.941 seconds.

| Suite | Passed | Skipped |
| --- | ---: | ---: |
| Stage 1 | 87 | 0 |
| Stage 2/generation | 219 | 0 |
| Stage 3 | 23 | 0 |
| Stage 4 | 28 | 0 |
| Stage 5 | 14 | 0 |
| UI diversity | 8 | 0 |
| Stage 6 / host bindings, including hook regressions | 106 | 0 |
| Stage 7 | 44 | 1 |

The existing skip is the opt-in live fresh-restore smoke. No campaign or live
whole-app generation was substituted for these tests. Maven test/package, frontend
build, Python/Node syntax, git diff --check and git fsck --full all pass. Existing
Stage 2 real compile/HTTP repair and shared budget regressions still pass.

Hook coverage tests include generation identity/materialization, priority over
text/CSS, missing and wrong hooks, deterministic locator fault injection, duplicate
cardinality, inaccessible buttons/unlabelled inputs, menuitems, modal portals,
runtime-keyed rows, shared-control aliases, frozen metadata tampering, missing
context/witnesses, real multi-step HTTP workflow, Chinese/English copy changes,
repair-style UI changes with unchanged bindings, and responsive layouts at
390/1024/1440 px. Original failure during fixture development was the test placing
freeze receipts inside the binding source root; the fixture was corrected to obey
the existing boundary, not by relaxing production protection.

Historical V1/V2 and B-series evidence plus S1 source/adapters have matching
before/after regression fingerprints, excluding generated build/dependency/cache
directories. No historical S1/V2 files, frozen assumptions or acceptance criteria
were edited. Existing unrelated dirty-worktree changes were left intact.

## Required final accounting

```text
Acceptance Selector Model = FROZEN_SEMANTIC_HOOKS + DETERMINISTIC_HOST_RUNTIME
Stable Hook Authority = Frozen obligation identity + framework derivation
Hooks Assigned Before Customer Generation = YES
Generator Invents Hook IDs Independently = NO
Binding Author Invents Hook IDs Independently = NO
Customer UI Layout Remains Free = YES
Fixed Customer UI Template Required = NO
Stable Hook Is Primary Browser Selector = YES
Visible Text Is Primary Selector = NO
Deep CSS Is Primary Selector = NO
Generated Framework DOM IDs Are Primary Selector = NO
nth-child Is Primary Selector = NO
Missing Required Hook Owner = CUSTOMER
Wrong Hook In Generated Binding Owner = ACCEPTANCE_BINDING
Correct Hook + Deterministic Lookup Failure Owner = FRAMEWORK
Acceptance Adapter Model Preserved = YES
FROZEN_BINDINGS + DETERMINISTIC_HOST_RUNTIME Preserved = YES
Immutable Acceptance Preserved = YES
Stage 2 Unified Repair Preserved = YES
Stage 6 Repair Budget = 2
Stage 7 Delivery Contract Changed = NO
Domain-Specific Hook Rules Added = 0
Chinese-Specific Hook Rules Added = 0
Hook Materialization Regression = PASS
Hook Preferred Over Text/CSS Regression = PASS
Missing Hook Customer Ownership Regression = PASS
Wrong Binding Hook Regression = PASS
Framework Hook Lookup Ownership Regression = PASS
Accessibility Preservation Regression = PASS
Modal Hook Regression = PASS
Repeated Row Hook Regression = PASS
Repair Hook Stability Regression = PASS
Chinese Copy Independence Regression = PASS
English Copy Independence Regression = PASS
Responsive DOM Independence Regression = PASS
Generated DOM ID Independence Regression = PASS
Full Regression = PASS
Regression Tests Passed = 529
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

Primary-selector statements refer to hook-covered workflows. Applicability and
supporting-field assignment timing are specified above; no universal DOM-to-business
semantic proof or measured live model failure-rate reduction is claimed.

## Next action

`RUN_NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN_V3_WITH_STABLE_HOOKS`

Recommended only, not executed.

STABLE ACCEPTANCE HOOK CONTRACT COMPLETE
