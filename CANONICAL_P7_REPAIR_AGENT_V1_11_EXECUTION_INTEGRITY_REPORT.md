# Canonical P7 Repair Agent V1.11 Execution Integrity Report

P7 Version = 1.11
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
P8 V1.0 Modified = NO
Customer Functional Source Changes During Hardening = 0
Proven Element Plus Strategy Registry Changed Semantically = NO
Upload Vue Template-Ref Type Integration Hardened = YES

## V1.10 Divergence Diagnosis

The authoritative V1.10 diagnosis found two separate execution-context failures:

- `ACCOUNT_PET_UPLOAD_INPUT`: the proven Element Plus upload strategy was not disproven. The generated Vue SFC patch failed strict TypeScript because the template ref callback could pass `Element | ComponentPublicInstance | null` while P7 generated a helper accepting only `Element | null`.
- `RESOURCES_SEARCH_TEXT_INPUT` and `RESOURCES_FILTER_SELECT_INPUT`: the P7 source patches reached compiled Vue VNode props, but the browser served stale `index-BOaW6a17.js` instead of the current dist asset. P6 therefore evaluated an old application bundle.

## Upload TypeScript Integration

Selected type-safe solution:

- Generate a helper that accepts `unknown`.
- Narrow native `HTMLElement` directly.
- If the value is a component-like object with `$el`, narrow `$el` to `HTMLElement`.
- Keep the existing ownership-scoped wrapper query: `scope.querySelector('input[type="file"].el-upload__input')`.
- Do not use `any`.
- Do not use page-global `document.querySelector('input[type=file]')`.

Multiple upload ownership remains scoped because each `<el-upload>` is wrapped in its own `p7-upload-accessible-scope` and registered by index. The generated code sets the semantic only on the file input found under that owned wrapper.

Upload Generated Patch Build Gate = PASS

Disposable customer-shape smoke:

- Temporary copy of `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.10/frontend`.
- Applied V1.11 generated upload patch to `EntityMediaEditor.vue`.
- Ran `npm run build`.
- Result: `vue-tsc --noEmit && vite build` exited `0`.

## Runtime Freshness Root Cause

V1.10 treated current source hashes as sufficient evidence for a fresh runtime. That was insufficient: the real browser loaded an old asset from nginx while local `frontend/dist` contained a newer asset.

Actual reference customer deployment model:

- `frontend/Dockerfile` builds with Node and copies `/workspace/dist` into nginx at `/usr/share/nginx/html`.
- `docker-compose.yml` builds the frontend image from `./frontend` and does not bind-mount `frontend/dist`.
- Therefore restart alone is not sufficient when dist changes; the minimum refresh is `docker compose build frontend && docker compose up -d frontend`.

Reference customer identity observed during hardening:

- Current local dist entry: `/assets/index-DQPeoKDV.js`
- Current local dist hash: `57d8eed314d4407c976dad6c273e51140fb75a16fab5c10e492a318388493d54`
- Served runtime entry: `/assets/index-BOaW6a17.js`
- Served runtime hash: `d068ac1fb9d580bc5652c607f0e079024232e4785ea6c8430f8f26fba527a147`

## Asset Identity Model

V1.11 records:

- `sourceIdentity`: current patched source file hashes plus patch hash.
- `buildIdentity`: whether build passed and whether `frontend/dist/index.html` exists.
- `distAssetIdentity`: entry script(s) referenced by built `frontend/dist/index.html`, with file hash and size.
- `servedAssetIdentity`: entry script(s) referenced by the live frontend root HTML, with fetched asset hash and content type.
- `browserLoadedAssetIdentity`: entry script(s) reported by the P6 BrowserSample page itself.

Runtime freshness statuses include:

- `FRESH`
- `STALE_DIST_NOT_DEPLOYED`
- `STALE_RUNTIME_HTML`
- `STALE_SERVED_ASSET`
- `STALE_BROWSER_ASSET`
- `ASSET_IDENTITY_MISMATCH`
- `UNVERIFIABLE`

## Runtime Refresh Mechanism

P7 now detects the frontend deployment model from the customer project. For copied nginx image artifacts it uses the bounded refresh operation:

```bash
docker compose build frontend
docker compose up -d frontend
```

This runs only against the current repair customer runtime during repair execution. P7 does not rerun P4 and does not rematerialize the customer.

## KEEP Gate Change

Build PASS Alone Can Authorize Accessibility KEEP = NO
Fresh Browser Alone Proves Fresh Application Bundle = NO
Patched Source Hash Alone Proves Fresh Runtime = NO

V1.11 accessibility KEEP requires:

`functional/structural source patch -> build PASS -> runtime freshness FRESH -> exact DOM target resolved -> DOM propagation VERIFIED -> P6 exact check PASS -> regression guard PASS`

If runtime freshness fails, P7 records `RUNTIME_FRESHNESS_FAILED` and blocks KEEP. It does not collapse stale runtime into `DOM_PROPAGATION_FAILED` / `ACCESSIBILITY_PROP_NOT_PROPAGATED`.

## Failure Classification

V1.11 distinguishes:

- `PATCH_BUILD_FAILED`
- `PATCH_BUILD_TYPE_ERROR`
- `RUNTIME_FRESHNESS_FAILED`
- `DOM_PROPAGATION_FAILED` via existing DOM target statuses/failure reasons
- `P6_CHECK_FAILED`
- `REGRESSION_GUARD_FAILED`

The upload V1.10 failure now classifies as `PATCH_BUILD_TYPE_ERROR` when the build output contains `vue-tsc` / `error TS...`.

## Bounded Integration Smoke

Upload smoke: PASS.

Search/select freshness preview:

- V1.10 source strategy: PROVEN
- V1.10 source patch reached compiled VNode: YES
- V1.10 runtime asset fresh: NO
- V1.11 expected behavior: refresh runtime, attest dist/served/browser identity, then run P6 replay.

The dry preview artifacts are in:

`requirement-workflow/runs/pet-clinic-final-p7-v1.10-acceptance/p7-v1.11-execution-integrity-hardening/`

## Regression Preservation

Focused P7 tests: PASS, 51 tests.

P6 V1.1 compatibility: preserved by not modifying P6 and continuing to use its BrowserSample collector and single-check replay contract.

Orchestrator V1.0 compatibility: preserved by not changing orchestrator inputs, repair budgets, or phase orchestration.

P8 V1.0 compatibility: preserved by not modifying P8.

Reference customer source hashes after hardening match the authoritative V1.10 diagnosis for:

- `EntityMediaEditor.vue`
- `SearchInput.vue`
- `FilterBar.vue`

## Next Acceptance Recommendation

Run the same bounded P7 V1.11 acceptance lineage against the existing V1.10 reference customer or a fresh equivalent target. Do not change P6 semantics. The expected behavioral difference is that upload compiles, and search/select replay is blocked or refreshed based on runtime freshness rather than misclassified as proven strategy non-propagation.
