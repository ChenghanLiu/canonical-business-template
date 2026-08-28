# Canonical P6 V1.1 Actionable Check Contract Report

P6 Version = 1.1
P6 Validation Strictness Weakened = NO
Login Check Structured Failure Semantics = YES
Accessibility Findings Atomic By Logical Control/Root = YES
Repair Groups Based On Root Cause Rather Than Check ID Alone = YES
Finding Fingerprint Stability Hardened = YES
P7 V1.6 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO

## Diagnosis Input

This hardening pass consumed the read-only analysis under `requirement-workflow/runs/pet-clinic-orchestrated-v1/two-round-repair-failure-analysis/` and inspected the original P6 round 0, round 1, and round 2 artifacts. The previous failure was not caused by stale orchestrator wiring: round 2 used the fresh P6 round 1 result, handoff, and browser evidence.

The remaining P6 customer-code findings were:

- `P6-LOGIN-UX-B2027AC4`: bad credential feedback was represented as a single boolean, so P7 could not distinguish missing interaction evidence, auth classification, rendering, redirect clearing, session-expired misclassification, or environment failure.
- `P6-ACCESSIBILITY-BASIC-D2D7CF1F`: two different `/resources` controls were bundled into one broad page-level finding, so P7 saw a vague accessibility repair group rather than atomic control/root contracts.

## Login Contract

`P6-LOGIN-UX` now emits structured invalid-credential semantics. The contract describes the expected flow: anonymous `/login`, controlled invalid credential submit, auth/backend response where practical, frontend classification where practical, final route, and visible feedback state.

The check distinguishes:

- `BAD_CREDENTIALS_RESPONSE_NOT_CLASSIFIED`
- `BAD_CREDENTIALS_CLASSIFIED_BUT_NOT_RENDERED`
- `BAD_CREDENTIAL_MESSAGE_RENDERED`
- `SESSION_EXPIRED_MISCLASSIFICATION`
- `LOGIN_REDIRECT_CLEARED_FEEDBACK`
- `LOGIN_REQUEST_FAILED_ENVIRONMENT`
- `UNKNOWN_LOGIN_FEEDBACK_FAILURE`

The expected state remains strict: visible user-facing bad-credential feedback must render on the login surface and must not be replaced by session-expired semantics. Backend/runtime failure is classified as environment recovery rather than a customer bad-credential UX defect.

The live BrowserSample collector keeps the same P7-compatible interface and now attempts a controlled invalid login on `/login` when practical. Supplied/legacy browser evidence remains supported; if no interaction trace exists, P6 reports that absence explicitly in `actualStructured` and `failureSemantics`.

## Accessibility Contract

`P6-ACCESSIBILITY-BASIC` now treats logical controls as first-class. Each missing accessible-name control records tag, type, className, selector, logicalElement, accessibleName, ariaLabel, title, associatedLabel, visibleText, componentHint, and failure reason.

Equivalent failures for the same logical control/root component can aggregate across viewports. Different controls, routes, or component roots are emitted separately unless shared root evidence supports grouping.

The pet-clinic `/resources` failure now expands into:

- `RESOURCES_SEARCH_TEXT_INPUT`, selector `input.el-input__inner[type=text]`, component hint `FilterBar.vue`
- `RESOURCES_FILTER_SELECT_INPUT`, selector `input.el-select__input[type=text]`, component hint `FilterBar.vue`

## Grouping And Lineage

Repair groups are now keyed by repair scope, repair class, root cause or repair group key, component/root hint, logical element, route, and affected files. P6 no longer groups by check ID alone.

New group fields include `groupRootCause`, `groupComponentHints`, `targetFindingIds`, `targetLogicalElements`, `targetContexts`, `allowedPathHints`, `groupingConfidence`, and `repairGroupKey`.

Fingerprints prefer check ID, logical element, route, role, component/root hint, selector, and root failure semantics. Viewport contexts can change after a partial repair without forcing a new root identity, while different logical controls remain distinct.

## Compatibility

P7 V1.6 was not modified. Orchestrator V1.0 was not modified. The BrowserSample collector name and single-check replay interface remain compatible. Existing result and handoff fields remain present, with V1.1 fields added additively.

P6 overall statuses remain compatible: `PASS`, `REPAIR_REQUIRED`, and `BLOCKED`.

## Pet Clinic Preview

Preview output was written to `requirement-workflow/runs/pet-clinic-orchestrated-v1/p6-v1.1-contract-hardening/` using the current orchestrated customer target and supplied round 2 BrowserSample evidence. No P7 repair was executed.

Preview status: `REPAIR_REQUIRED`.

Preview findings:

- Login: `LOGIN_BAD_CREDENTIAL_FEEDBACK`, `UNKNOWN_LOGIN_FEEDBACK_FAILURE`, root `LOGIN_INTERACTION_EVIDENCE`. This is expected for legacy evidence because the existing round 2 sample did not contain a controlled invalid-login submit trace.
- Accessibility: `RESOURCES_SEARCH_TEXT_INPUT`, `NO_ASSOCIATED_LABEL`, root `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_SEARCH_TEXT_INPUT`.
- Accessibility: `RESOURCES_FILTER_SELECT_INPUT`, `NO_ASSOCIATED_LABEL`, root `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_FILTER_SELECT_INPUT`.

Preview repair groups: 3. The two accessibility controls are no longer overgrouped into one broad check-level repair group.

Customer source digest before preview: `2acf876cb77d26422aabc7683064200de64da34016e6c1aacbe638490f6df4c9`.
Customer source digest after preview: `2acf876cb77d26422aabc7683064200de64da34016e6c1aacbe638490f6df4c9`.

## Tests

Focused P6 tests cover:

- good bad-credential UX pass
- session-expired misclassification
- classified-but-not-rendered feedback
- redirect-cleared feedback
- login environment failure
- one accessibility control across three viewports
- two different controls
- separate components
- shared component grouping across viewports
- icon button naming
- partial repair lineage
- P7 single-check replay compatibility

Compatibility tests passed for P7 repair agent, orchestrator, shared workflow artifact validation, validator, and delivery preparation.
