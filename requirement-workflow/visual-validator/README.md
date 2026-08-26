# Canonical P6 Visual + Browser QA Agent V1

P6 answers a different question than P5: P5 validates logical and semantic materialization, while P6 validates the running browser experience. P6 is read-only. It detects, classifies, evidences, groups, and hands off browser/visual issues for a future P7 repair phase.

## Boundaries

P5 owns requirement traceability, module completeness, authorization, data scope, business invariants, workflow correctness, persistence, and delivery applicability.

P6 owns route rendering, viewport behavior, horizontal overflow, centering/gutter drift, repeated card/media consistency, login UX, customer-visible identity/copy, role surface UX, media presentation, media semantics, chart rendering, console errors, network failures, and basic accessibility/usability.

P7 will own repairs. P6 never patches CSS, config, source code, schemas, media, or database state.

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
