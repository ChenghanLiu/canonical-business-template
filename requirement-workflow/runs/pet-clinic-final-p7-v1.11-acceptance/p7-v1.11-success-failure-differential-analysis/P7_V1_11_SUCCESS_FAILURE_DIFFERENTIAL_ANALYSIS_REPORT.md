# P7 V1.11 Success-Failure Differential Analysis Report
Diagnostic Mode = READ_ONLY
P7 V1.11 Modified = NO
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Additional Repair Rounds Executed = 0
Additional Full Acceptance Runs = 0
Select Used As Success Control = YES
RESOURCES_FILTER_SELECT_INPUT Success Mechanism = TRANSACTIONAL_RUNTIME_STATE_DRIFT_LEFT_SELECT_PATCHED_BUNDLE_SERVED
RESOURCES_SEARCH_TEXT_INPUT First Divergence Stage = RUNTIME_REFRESH/SERVED_ASSET
ACCOUNT_PET_UPLOAD_INPUT First Divergence Stage = DIST_ASSET/SERVED_ASSET
V1.10 Upload Type Error Resolved In V1.11 = YES
Search Runtime Asset Fresh = NO
Upload Runtime Asset Fresh = NO
Runtime Freshness Attestation Correct = PARTIAL
Transactional Runtime State Drift Detected = YES
Final Source/Runtime Consistency = DRIFT
RESOURCES_SEARCH_TEXT_INPUT Primary Root Cause = TRANSACTIONAL_RUNTIME_STATE_DRIFT
ACCOUNT_PET_UPLOAD_INPUT Primary Root Cause = TRANSACTIONAL_RUNTIME_STATE_DRIFT
Global Root Cause Classification = TRANSACTIONAL_RUNTIME_STATE_DRIFT
P6 Accessibility Contract Implicated = PARTIAL
Recommended Next Action = A

## Verdict

Select is a success control only at the served-runtime level. P7 did not keep its source patch, yet the final/current runtime bundle contains select `aria-label` semantics. Search and upload failed because their patched bundles did not become the served/browser runtime observed by P6. The first concrete divergence is runtime/served asset identity, sharpened to transactional runtime state drift after group rollback.

## Three Lineages

### ACCOUNT_PET_UPLOAD_INPUT

| Round | Finding | Group | Owner | Component | Strategy | Mechanic | Build | Runtime freshness | Dist | Served | DOM propagation | Outcome | Full P6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | P6-ACCESSIBILITY-BASIC-854982B3 | P6-RG-001 | `frontend/src/components/ui/EntityMediaEditor.vue` | ELEMENT_PLUS_UPLOAD | ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME | EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA | PASS | STALE_RUNTIME_HTML | ['/assets/index-Cj92kk3G.js'] | [] | BLOCKED_ENVIRONMENT | ROLLED_BACK_UNVERIFIABLE | REPAIR_REQUIRED |
| 2 | P6-ACCESSIBILITY-BASIC-854982B3 | P6-RG-001 | `frontend/src/components/ui/EntityMediaEditor.vue` | ELEMENT_PLUS_UPLOAD | ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME | EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA | PASS | STALE_RUNTIME_HTML | ['/assets/index-Cj92kk3G.js'] | ['/assets/index-T3RUUwNb.js'] | BLOCKED_ENVIRONMENT | ROLLED_BACK_UNVERIFIABLE | REPAIR_REQUIRED |

### RESOURCES_FILTER_SELECT_INPUT

| Round | Finding | Group | Owner | Component | Strategy | Mechanic | Build | Runtime freshness | Dist | Served | DOM propagation | Outcome | Full P6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | P6-ACCESSIBILITY-BASIC-60E6CB46 | P6-RG-002 | `frontend/src/components/ui/FilterBar.vue` | ELEMENT_PLUS_SELECT | ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME | EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT | PASS | STALE_RUNTIME_HTML | ['/assets/index-BRm6SAMv.js'] | ['/assets/index-DoUMwQsS.js'] | BLOCKED_ENVIRONMENT | ROLLED_BACK_UNVERIFIABLE | REPAIR_REQUIRED |
| 2 | P6-ACCESSIBILITY-BASIC-3C6F9E56 | P6-RG-002 | `frontend/src/components/ui/FilterBar.vue` | ELEMENT_PLUS_SELECT | ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME | EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT | PASS | STALE_RUNTIME_HTML | ['/assets/index-BRm6SAMv.js'] | [] | BLOCKED_ENVIRONMENT | ROLLED_BACK_UNVERIFIABLE | REPAIR_REQUIRED |

### RESOURCES_SEARCH_TEXT_INPUT

| Round | Finding | Group | Owner | Component | Strategy | Mechanic | Build | Runtime freshness | Dist | Served | DOM propagation | Outcome | Full P6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | P6-ACCESSIBILITY-BASIC-3F7957C4 | P6-RG-003 | `frontend/src/components/ui/SearchInput.vue` | ELEMENT_PLUS_INPUT | ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME | EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT | PASS | STALE_RUNTIME_HTML | ['/assets/index-DQPeoKDV.js'] | [] | BLOCKED_ENVIRONMENT | ROLLED_BACK_UNVERIFIABLE | REPAIR_REQUIRED |

## Why Select Succeeded

P7 attempted the direct Element Plus select patch in `FilterBar.vue`:

```diff
-<el-select :model-value="category" :placeholder="term('category')" clearable ...>
+<el-select aria-label="Filter resources" :model-value="category" :placeholder="term('category')" clearable ...>
```

The final source hash is still `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`, so this patch was not kept in source. The served/current runtime bundle `index-DoUMwQsS.js` contains the compiled select prop `{"aria-label":"Filter resources"}`. Final P6 therefore did not report `RESOURCES_FILTER_SELECT_INPUT`. This is runtime success, not source consistency.

Generated DOM evidence is limited: final P6 did not capture the select node. The served bundle VNode proves the prop path, and the previous proof showed `input.el-select__input role=combobox aria-label="Filter resources"`; direct V1.11 final DOM capture is unavailable.

## Search Differential

| Stage | Select | Search | First Difference? |
| --- | --- | --- | --- |
| OWNER_SELECTION | FilterBar.vue owns el-select | SearchInput.vue owns el-input wrapper; FilterBar call-site delegates | NO |
| STRATEGY_SELECTION | ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME / PROVEN | ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME / PROVEN | NO |
| SOURCE_PATCH | FilterBar.vue changed from d18153 to 1fb987; adds aria-label="Filter resources" to el-select | SearchInput.vue changed from 9e52f7 to e8016b; adds ariaLabel prop and :aria-label fallback to el-input | NO |
| SOURCE_EFFECT | Compiled/served bundle contains el-select aria-label | Intended source patch not present in final served bundle; FilterBar call-site in served bundle passes no ariaLabel to SearchInput | NO |
| BUILD | npm run build PASS; dist /assets/index-BRm6SAMv.js | npm run build PASS; dist /assets/index-DQPeoKDV.js | NO |
| DIST_ASSET | BRm6 dist created with select aria-label semantics | DQPeo dist created for SearchInput patch, but not retained/served | NO |
| RUNTIME_REFRESH | Refresh PASS but P7 freshness marked STALE_RUNTIME_HTML | Refresh PASS but served asset after refresh UNVERIFIABLE; before refresh was select bundle | YES |
| SERVED_ASSET | Served DoUM/BRm6-like bundle contains select aria-label | Served DoUM bundle does not contain SearchInput ariaLabel binding | YES |
| BROWSER_LOADED_ASSET | Full P6 round 2 loaded DoUM bundle | Same DoUM bundle loaded, but it lacks SearchInput patch | YES |
| RUNTIME_FRESHNESS | Strict identity failed though semantic select patch was present | Strict identity failed and semantic search patch absent | YES |
| DOM_TARGET_RESOLUTION | Final P6 did not report select target; not directly captured | Final P6 resolved #el-id-6496-10 input.el-input__inner | YES |
| DOM_PROPAGATION | No final finding; direct DOM capture unavailable | ariaLabel/title/label/name all empty | YES |
| P6_SINGLE_CHECK | P7 local replay not replayable; full P6 later no finding | P7 local replay not replayable; full P6 still finding | YES |
| REGRESSION_GUARD | PASS | PASS | NO |
| FULL_P6 | RESOLVED by runtime bundle state, not final source | STILL_OPEN | YES |

Search wrapper facts: final `SearchInput.vue` declares only `modelValue` and `placeholder`; no `ariaLabel`, no `useAttrs`, no `v-bind`, no explicit `inheritAttrs`, and no `:aria-label` on `el-input`. The served DoUM bundle likewise calls `SearchInput` without an aria prop and renders `el-input` without an accessible-name prop. Final P6 observed `#el-id-6496-10` with empty accessible-name fields.

## Upload Differential

| Stage | Select | Upload | First Difference? |
| --- | --- | --- | --- |
| OWNER_SELECTION | FilterBar owns el-select | EntityMediaEditor owns el-upload generated file input through AccountCenter delegation | NO |
| STRATEGY_SELECTION | PROVEN el-select aria-label attr | PROVEN scoped imperative generated file-input aria | NO |
| SOURCE_PATCH | Direct aria-label on el-select | Adds p7UploadScopeRoot(value: unknown), p7RegisterUploadScope, nextTick/onUpdated mutation, wrapper div ref | NO |
| TYPECHECK | PASS | PASS in V1.11; V1.10 TS2345 fixed by unknown + HTMLElement/$el narrowing | NO |
| BUILD | PASS BRm6 | PASS Cj92 | NO |
| DIST_ASSET | BRm6/DoUM-like runtime contained select semantics | Cj92 upload-patch dist created but not served in final/current runtime | YES |
| RUNTIME_REFRESH | Eventual running bundle contains select semantic patch despite strict stale status | Refresh did not produce served Cj92; final bundle lacks upload helper | YES |
| SERVED_ASSET | DoUM served with select aria-label | DoUM served without p7RegisterUploadScope/querySelector upload patch | YES |
| BROWSER_ASSET | P6 loaded DoUM | P6 loaded DoUM without upload helper | YES |
| RUNTIME_FRESHNESS | PARTIAL/FALSE_STALE semantic case | Correctly not fresh for upload patch | YES |
| OWNED_ROOT_RESOLUTION | N/A | No callback/helper in served bundle; root resolution did not execute | YES |
| FILE_INPUT_RESOLUTION | N/A | File input exists in P6 sample, but no patch code queried it | YES |
| DOM_MUTATION | Component prop path | No mutation code in served bundle; label NEVER_APPLIED | YES |
| DOM_PROPAGATION | Select finding absent in final P6 | File input aria/name fields empty in final P6 | YES |
| P6_SINGLE_CHECK | Not replayable locally, no final full-P6 finding | Not replayable locally, final full-P6 finding remains | YES |
| FULL_P6 | RESOLVED by runtime bundle state | STILL_OPEN | YES |

V1.10 upload type error is fixed in V1.11. The V1.11 helper accepts `unknown`, narrows `HTMLElement`, and narrows component `$el`; `npm run build` passed in both upload attempts. But the final served bundle lacks `p7RegisterUploadScope`, `p7ApplyUploadAccessibleNames`, and scoped `querySelector` upload code. The upload file input exists, but no patch callback executed, no owned root resolved, and no label was applied in the served runtime. Lifecycle loss is `UNKNOWN` for the patched bundle because that bundle was not observed; in the actual served runtime the label was `NEVER_APPLIED`.

## Runtime And Transactional Drift

Final source hashes: `{'FilterBar.vue': 'd1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8', 'SearchInput.vue': '9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970', 'EntityMediaEditor.vue': '7c9edca6389cc77ca9b6efc0b48518217acf8a2ebdd33f0432b33e1741a6b9a0'}`.

Final local dist: `{'indexHtmlHash': 'f4613edd65e4f493ffecb330a0c15e5de0ad9bd72e54d047befc6886b2feb044', 'entryScript': '/assets/index-BRm6SAMv.js', 'entryScriptHash': '9c420d52fd2f7e7069560aa857fec35aa392abac5327feb32206a2bf64a816ae'}`.

Final served runtime: `{'indexHtmlHash': '393d0e1c6216bb3dfe6a23701d8430793049c0f648818f737c29122490301d48', 'entryScript': '/assets/index-DoUMwQsS.js', 'entryScriptHash': '5c942831304011eddaeac3d743b78db75bc7b3a57586fdb3d0a2d378839f3ad5'}`.

This is `FINAL_SOURCE_RUNTIME_DRIFT`: final source is rolled back, local dist is select-patched `BRm6`, and the container serves select-patched `DoUM`. P7 group processing shows source rollback without evidence of a matching runtime rollback/redeploy. Runtime may remain as a previous group attempt, a kept+failed mixture, or a stale container artifact.

## P6 Final Findings

| Finding | Logical element | Route | Selector | Accessible fields |
| --- | --- | --- | --- | --- |
| P6-ACCESSIBILITY-BASIC-854982B3 | ACCOUNT_PET_UPLOAD_INPUT | /account | `input.el-upload__input[type=file]` | `{'accessibleName': '', 'ariaLabel': '', 'title': '', 'associatedLabel': '', 'visibleText': '', 'componentHint': 'AccountCenterView.vue', 'failureReason': 'NO_ASSOCIATED_LABEL'}` |
| P6-ACCESSIBILITY-BASIC-26B842DB | RESOURCES_SEARCH_TEXT_INPUT | /resources | `#el-id-6496-10` | `{'accessibleName': '', 'ariaLabel': '', 'title': '', 'associatedLabel': '', 'visibleText': '', 'componentHint': 'FilterBar.vue', 'failureReason': 'NO_ASSOCIATED_LABEL'}` |

Initial/final roots: upload is the same logical root throughout. Search is the same logical root as round 0, disappears in round 1, then reappears in round 2 with a new dynamic selector. Select is present in rounds 0 and 1, then absent in final P6 because the served bundle contains the select semantic patch.

## Hard Gate Answers

- 1 Why did Select succeed?: Because the final P6 runtime bundle contained the select aria-label semantic patch even though P7 rolled back source and did not keep the group.
- 2 First Search divergence: RUNTIME_REFRESH/SERVED_ASSET: the SearchInput patched dist was not the served/browser bundle.
- 3 First Upload divergence: DIST_ASSET/SERVED_ASSET: the upload patched dist was not the served/browser bundle.
- 4 V1.10 upload TS fixed?: YES, V1.11 build passed with unknown + HTMLElement/$el narrowing.
- 5 Search value reach SearchInput?: NO in served/final runtime; only intended attempted patch.
- 6 Search value reach ElInput VNode props?: NO in served/final runtime.
- 7 Search value reach browser input?: NO, final P6 fields empty.
- 8 Upload ref callback execute?: NO in served/final runtime; helper absent.
- 9 Upload correct owned root?: NO/NOT_EXECUTED in served/final runtime.
- 10 Upload generated file input found?: File input exists, but patch query did not execute in served/final runtime.
- 11 Was upload label ever applied?: NEVER_APPLIED in served/final runtime.
- 12 Was label later lost?: UNKNOWN for patched bundle; not observable because patch bundle was not served.
- 13 Same current runtime bundle?: Final P6 used one DoUM bundle for select/search/upload observations, but that bundle represented only select semantics, not final source or search/upload patches.
- 14 Freshness attestation truthful?: PARTIAL: true for exact hash mismatch, incomplete for semantic select case.
- 15 Runtime redeployed after rollback?: NO evidence; drift indicates source rollback without matching runtime rollback/redeploy.
- 16 Can group-by-group repair create drift?: YES, observed.
- 17 Was round 2 testing current source patch?: NO for final runtime consistency; P7 freshness failed.
- 18 Final runtime correspond to final source?: NO, DRIFT.
- 19 Are remaining failures deployment-model problems?: More precise: transactional runtime state drift plus freshness attestation gap, not generic deployment alone.
- 20 Exact bounded next change: A. HARDEN_P7_TRANSACTIONAL_RUNTIME_STATE

## Root Cause

- Search primary root cause: `TRANSACTIONAL_RUNTIME_STATE_DRIFT`
- Upload primary root cause: `TRANSACTIONAL_RUNTIME_STATE_DRIFT`
- Global root cause classification: `TRANSACTIONAL_RUNTIME_STATE_DRIFT`
- Recommended next action: `A. HARDEN_P7_TRANSACTIONAL_RUNTIME_STATE`

Recommended bounded scope: after every P7 group keep or rollback, force source, local dist, Docker image, served index, served asset, and browser-loaded asset into one attested state before validating the next group or final P6. Do not implement a generic rewrite.
