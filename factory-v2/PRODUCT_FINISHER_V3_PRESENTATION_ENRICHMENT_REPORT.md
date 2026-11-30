# Product Finisher V3 Presentation Enrichment

Status: FOUNDATION PASS. No customer benchmark or real provider invocation performed.

## Requested Results

1. Presentation-only entity media mechanism implemented: YES.
2. Mechanism: `starter/frontend/src/presentation/entity-media.ts` plus
   `starter/frontend/src/components/ui/EntityImage.vue`, supplied by native `factory/finishing.py`.
3. Stable identity: type + existing ID/code/key, encoded as a tuple. Numeric/string ID
   representations match, including zero; types and delimiter-containing codes stay distinct.
   Display names are not keys. Business entities and seed data are not changed.
4. Backend image field added: NO.
5. Database/migrations changed: NO.
6. API changed: NO.

## Foundation Changes

- The empty optional map contains only local raster path, purpose and provenance reference.
  Unknown/invalid mappings return undefined; remote/data URLs and unsafe paths are rejected.
- EntityImage provides a stable 4:3 cover crop, Golden tokens, bounded radius, configurable
  localized labels, representative-image disclosure and missing/broken-image icon fallback.
  A replacement valid path restores the image without changing its geometry.
- Older accepted frontends receive absent helpers; existing mappings are not overwritten.
  The existing frontend-only promotion, frozen inputs and one-call regression path remain.
- Permanent contract distinction: required upload/image CRUD/avatar editing is business
  data for Builder/backend/database/API/frontend CRUD, never simulated with a presentation map.
- Substantial user-facing restructuring is explicitly allowed, including table replacement,
  current/history separation, regrouped actions/filters and readable existing values.
  Required information, actions, routes, role visibility, API values and Functional Floor remain.
- Approximately 3-6 meaningful images is guidance, not a minimum/quota. Zero to two or none
  is valid. Intentional reuse is allowed. Host limits now permit six requests/six assets;
  the 90-second batch budget, three-candidate limit and byte/decode/network safety remain.
- Discovery demonstrates local representative imagery, metadata, stable-ID scoped repeated
  actions and an unmapped fallback. Six references remain; there are ten published captures.
  Existing current-work/personal-history and efficient admin-table compositions are retained.
- No new provider role, agent, judge, classifier, count/coverage gate or Finisher repair loop.

## Verification

Evidence: `validation/presentation-enrichment-v3-20261001T042322Z/`.

- Focused suite: 79 tests PASS, no skips.
- Full Factory V2 provider-free suite: 262 tests; 261 PASS, one opt-in real MySQL test SKIPPED;
  zero failures/errors. Test execution took 120.642 seconds (receipt wall time 120.782 seconds).
- Actual Vue/Playwright: six references, ten desktop/mobile captures, plus two entity-media
  fixture captures. Stable ID/name-change behavior, scoped repeated actions, missing/broken
  fallback, fixed geometry, local-only requests and unchanged business values all PASS.
- ProductHero v2 palette/tone/action/contrast/rendering regressions PASS without source changes.
- Maven offline test/package PASS (five tests); frontend typecheck/build PASS. Existing large
  bundle warning remains advisory. Python/Node syntax, Compose configuration, diff check and
  `git fsck --full` PASS. No Docker runtime was started for this task.
- Before/after preservation receipts match for all 16 protected groups, covering 41,630
  source/evidence files or symlink identities across protected trees. Generated dependency,
  build and cache directories are excluded; symlinks are recorded without following them.
- Immutable functional BEFORE, Finisher V1/V2 AFTERs and historical runs are unchanged.
  Requirements, backend, V1, Builder, Fixer, provider/runner and Functional Floor are unchanged.
  Existing tracked worktree diff and Git HEAD are unchanged; V2 was already untracked.
- Real Builder calls = 0; real Fixer calls = 0; real Finisher calls = 0.
  Real customer generations = 0; AI-generated product images = 0.

## Requested Coverage

| Items | Evidence |
| --- | --- |
| 1-6 | Real entity-media browser fixture: stable IDs, metadata-only lookup, absent/invalid paths, no hotlinks, fallback |
| 7-8 | Native finishing preservation tests and before/after source/requirements hashes |
| 9-12 | Contract tests; six-selection cap, zero/one valid, NO_MEDIA/media-policy regressions |
| 13-16 | Discovery/Workflow/Management fixtures, bounded reference tests and actual browser captures |
| 17-22 | Explicit restructuring/business-field/honesty/user-admin contract tests |
| 23-25 | Existing single-call/failure-boundary tests and unchanged three provider roles |
| 26-27 | Real scoped Playwright actions with repeated identical action hooks |
| 28-31 | ProductHero v2, six-reference, media-acquisition and native one-pass regressions |
| 32-35 | Protected Floor/Builder/Fixer/runner hashes and normal no-finisher runner regressions |

This verifies the foundation, not a new customer's product quality. No acceptance oracle
was weakened. Controlled decoder fixtures are test data, not customer artwork. The existing
attributed reference photo was reused; no new external acquisition or AI image call occurred.

STOPPED after the authorized upgrade. A future separately authorized benchmark must use the
unchanged functional BEFORE, not either historical Finisher AFTER.
