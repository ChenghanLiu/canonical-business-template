# Canonical P6 Visual + Browser QA Agent V1.1

P6 answers a different question than P5: P5 validates logical and semantic materialization, while P6 validates the running browser experience. P6 is read-only. It detects, classifies, evidences, groups, and hands off browser/visual issues for a future P7 repair phase.

## Boundaries

P5 owns requirement traceability, module completeness, authorization, data scope, business invariants, workflow correctness, persistence, and delivery applicability.

P6 owns route rendering, viewport behavior, horizontal overflow, centering/gutter drift, repeated card/media consistency, login UX, customer-visible identity/copy, role surface UX, media presentation, media semantics, chart rendering, console errors, network failures, and basic accessibility/usability.

P7 will own repairs. P6 never patches CSS, config, source code, schemas, media, or database state.

## V1.1 Actionable Finding Contract

P6 V1.1 keeps the V1 output files and status contract, but actionable findings are now repair contracts rather than prose-only messages. Where evidence supports it, a finding includes:

- stable `logicalElement`
- rendered `selector`
- role, route, finalRoute, and viewport context
- `componentHint` / `sourceHint` with confidence
- structured `expectedStructured` and `actualStructured`
- controlled `failureSemantics`
- `rootCauseKey` and `repairGroupKey`
- `evidenceRefs` pointing to browser samples
- one or more failing `contexts`

These fields are additive for P7 V1.6 compatibility. Existing fields such as `findingId`, `checkId`, `category`, `expected`, `actual`, `repairScope`, and `suggestedRepairClass` remain present.

## Login UX Semantics

`P6-LOGIN-UX` models the invalid credential flow:

1. anonymous user opens `/login`
2. invalid credentials are submitted
3. auth/backend response is observed where practical
4. frontend response classification is recorded where practical
5. visible login feedback state is sampled

The check distinguishes semantic states such as:

- `BAD_CREDENTIALS_RESPONSE_NOT_CLASSIFIED`
- `BAD_CREDENTIALS_CLASSIFIED_BUT_NOT_RENDERED`
- `BAD_CREDENTIAL_MESSAGE_RENDERED`
- `SESSION_EXPIRED_MISCLASSIFICATION`
- `LOGIN_REDIRECT_CLEARED_FEEDBACK`
- `LOGIN_REQUEST_FAILED_ENVIRONMENT`
- `UNKNOWN_LOGIN_FEEDBACK_FAILURE`

The pass/fail threshold is not weakened: bad credentials must produce visible user-facing bad-credential feedback on the login surface, without being replaced by session-expired semantics.

## Accessibility Atomicity

`P6-ACCESSIBILITY-BASIC` emits one logical finding per failing control/root component, aggregating only equivalent contexts such as the same control across multiple viewports. It does not group unrelated routes or different controls simply because they share the same check ID.

Each missing control records tag, type, className, selector, logicalElement, accessible name sources, component hint, and semantic reason such as `NO_ACCESSIBLE_NAME`, `NO_ASSOCIATED_LABEL`, or `ICON_ONLY_CONTROL_UNNAMED`.

P6 V1.1 also exposes additive target-specific evidence helpers for P7. Browser samples may include `accessibility.allControls` in addition to `missingControlNames`, and `evaluate_accessibility_target(...)` can report whether one exact logical target is present and passes the same accessible-name sources P6 already uses: visible text/value, `aria-label`, `title`, and associated labels. This does not change P6's overall PASS/FAIL result, finding generation, or failure threshold; findings are still generated from `missingControlNames`.

## Repair Grouping

Repair groups are based on a coherent repair hypothesis:

- repair scope
- repair class
- root cause key
- component/root source hint
- logical element
- route and affected files

P6 V1.1 explicitly avoids the forbidden pattern of grouping every `P6-ACCESSIBILITY-BASIC` finding together. Low-confidence mapping falls back to smaller atomic groups.

## Browser Evidence Architecture

The agent consumes deterministic browser evidence from `browser-evidence.json`. Evidence can be captured by the available real browser automation surface and includes page URL/route, role, viewport, visible text, DOM state, element geometry, images, charts, console events, network failures, accessibility basics, asset identity, cache strategy, and screenshot paths.

Screenshots are evidence only. Findings are based on deterministic DOM, geometry, console, and network measurements.

## Authoritative BrowserSample Collector

P6 exposes `collect_live_browser_sample(...)` as the callable BrowserSample interface for full P6 and P7 single-check replay. The collector returns normalized samples with:

- `sampleId`
- `collectorVersion`
- `sampleCollector = P6_BROWSER_SAMPLE_PIPELINE`
- role/route/finalRoute/viewport/auth state
- readiness, geometry, accessibility, console, network, media, and asset identity data

P7 must call this interface for post-patch evidence instead of implementing its own sampler. Source-compatibility diagnostics are rejected by this collector and cannot authorize a P7 KEEP decision.

## Cache Hygiene

Each independent P6 run should use a clean browser context/incognito equivalent, or cache-busted navigation. The benchmark evidence records `browserCacheStrategy` and served frontend asset identity so stale bundles do not masquerade as product defects.

## Check Registry

`visual_qa_agent.py` declares registry-based checks. Each check includes:

- `checkId`
- `category`
- `requiredInputs`
- `applicability`
- `executionMode`
- `severityOnFailure`
- `repairScopeHint`
- `repairClassHint`

Execution modes are `STATIC`, `BROWSER`, `GEOMETRY`, `DOM`, `CONSOLE`, `NETWORK`, and bounded visual evidence when provided.

## Outputs

P6 writes:

- `visual-validation-result.yaml`
- `visual-validation-result.json`
- `visual-validation-summary.md`
- `findings.yaml`
- `repair-handoff.yaml`
- `repair-handoff.json`
- `browser-evidence.json`
- `screenshots/`

## CLI

```bash
python3 requirement-workflow/visual-validator/visual_qa_agent.py \
  --project /path/to/customer \
  --p1-dir requirement-workflow/runs/example/p1 \
  --p2-dir requirement-workflow/runs/example/p2 \
  --p3-dir requirement-workflow/runs/example/p3 \
  --p4-dir requirement-workflow/runs/example/p4 \
  --p5-dir requirement-workflow/runs/example/p5 \
  --base-url http://localhost:8094 \
  --browser-evidence-file /path/to/browser-evidence.json \
  --output-dir requirement-workflow/runs/example/p6-v1-visual-validation \
  --json
```

## Read-Only Guard

P6 hashes representative customer functional files before and after validation and reports `customerFunctionalChangesByP6`. Environment recovery, cache cleanup, source edits, and repairs are outside P6.
