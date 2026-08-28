# P7 V1.10 Proven Strategy Context Divergence Report

Diagnostic Mode = READ_ONLY
P7 V1.10 Modified = NO
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Additional Repair Rounds Executed = 0
Additional Full Orchestrated Acceptance Runs = 0
Acceptance DOM Propagation Verified = 0
Acceptance DOM Propagation Not Propagated = 6

## Acceptance Facts

- P7 Version = 1.10
- Repair Rounds Executed = 2
- Final P5 Status = PASS
- Final P6 Status = REPAIR_REQUIRED
- Final P6 Findings = 3
- P8 Invoked = NO
- Framework Changes During Acceptance = 0
- Customer Manual Functional Patches = 0
- ACCOUNT_PET_UPLOAD_INPUT = STILL_OPEN
- RESOURCES_SEARCH_TEXT_INPUT = STILL_OPEN
- RESOURCES_FILTER_SELECT_INPUT = STILL_OPEN

## Exact Patch Reconstruction

| Logical Element | Rounds | Repair Group | Owner File | Strategy | Proof Match | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| ACCOUNT_PET_UPLOAD_INPUT | 1, 2 | P6-RG-001 | frontend/src/components/ui/EntityMediaEditor.vue | ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME / EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA | SEMANTIC_MATCH | Build failed under customer vue-tsc |
| RESOURCES_SEARCH_TEXT_INPUT | 1, 2 | P6-RG-003 | frontend/src/components/ui/SearchInput.vue | ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME / SEARCHINPUT_WRAPPER_EXPLICIT_PROP | SEMANTIC_MATCH | Source/VNode propagated; browser served stale bundle |
| RESOURCES_FILTER_SELECT_INPUT | 1, 2 | P6-RG-002 | frontend/src/components/ui/FilterBar.vue | ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME / EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT | EXACT_MATCH | Source/VNode propagated; browser served stale bundle |

### ACCOUNT_PET_UPLOAD_INPUT

Before hash: `7c9edca6389cc77ca9b6efc0b48518217acf8a2ebdd33f0432b33e1741a6b9a0`

After hash: `ec6933b05953739bdef35c680da7258457609ca08ce1561bbb51d7f6b5004d2b`

Patch signature: `fd238e9de62bb05db1f2f6a2a9eb438842ebae68a1d1e86db360d421772924a3`

Semantic patch signature: `27f7fb7db5dbf8e3381fb4a5d96eaaa747a1303aa0d59f35792550ceb7ea752d`

Minimal semantic diff:

```diff
-import { computed, onMounted, reactive, ref, watch } from 'vue'
+import { computed, onMounted, reactive, ref, watch, nextTick, onUpdated } from 'vue'
+
+const p7UploadAccessibleScopes = ref<HTMLElement[]>([])
+function p7RegisterUploadScope(el: Element | null, index: number) {
+  if (el instanceof HTMLElement) p7UploadAccessibleScopes.value[index] = el
+}
+function p7ApplyUploadAccessibleNames() {
+  nextTick(() => {
+    p7UploadAccessibleScopes.value.forEach((scope, index) => {
+      const fileInput = scope.querySelector('input[type="file"].el-upload__input')
+      if (fileInput) {
+        fileInput.setAttribute('aria-label', index === 0 ? 'Upload profile image' : 'Upload profile image ' + String(index + 1))
+        fileInput.setAttribute('data-p7-a11y-owner-scope', String(index))
+      }
+    })
+  })
+}
+onMounted(p7ApplyUploadAccessibleNames)
+onUpdated(p7ApplyUploadAccessibleNames)
...
-    <el-upload
+    <div class="p7-upload-accessible-scope" data-p7-a11y-mechanic="EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA" :ref="el => p7RegisterUploadScope(el, 0)">
+    <el-upload
...
     </el-upload>
+    </div>
```

Customer component facts:

- `EntityMediaEditor.vue` uses `<script setup lang="ts">`.
- Imports before patch: `computed`, `onMounted`, `reactive`, `ref`, `watch`.
- Existing refs: `items`, `pending`, `loading`, `uploading`.
- Existing lifecycle: `watch(..., load)` and `onMounted(load)`.
- Upload instances in source: one `<el-upload>` inside an entity media editor.
- Upload DOM ownership: `AccountCenterView.vue` delegates to shared `EntityMediaEditor.vue`; `EntityMediaEditor.vue` owns the generated Element Plus file input.
- Existing upload markup uses `drag`, `:auto-upload="false"`, `:show-file-list="false"`, `:multiple="multiple"`, accepted image MIME types, and `:on-change="selectFile"`.

The acceptance build error was:

```text
src/components/ui/EntityMediaEditor.vue(137,147): error TS2345:
Argument of type 'Element | ComponentPublicInstance<...> | null' is not assignable to parameter of type 'Element | null'.
```

The exact attempted callback expression was:

```vue
:ref="el => p7RegisterUploadScope(el, 0)"
```

Vue SFC template ref callbacks can receive a native `Element`, a component public instance, or `null`. P7 generated a helper typed only as `Element | null`, so strict customer `vue-tsc` rejected the patch. The isolated proof used a render-function `ref(null)` on a native wrapper and did not run the same strict SFC `vue-tsc` build gate.

Candidate type-safe mechanics, not implemented here:

- widen the callback parameter to `Element | ComponentPublicInstance | null`, then narrow `HTMLElement` or `$el`;
- accept `unknown`, then narrow to `HTMLElement`;
- use a typed wrapper HTMLElement ref whose callback contract cannot be a component instance;
- keep the ownership-scoped wrapper query, but make the callback-ref type compatible with Vue SFC strict mode.

Upload Build Failure Reproduced/Explained = YES
Upload Proof/Customer Type Context Equivalent = NO
ACCOUNT_PET_UPLOAD_INPUT Primary Root Cause = TYPE_SYSTEM_INTEGRATION_GAP

## Search Propagation

Customer current source before attempted patch:

```vue
defineProps<{ modelValue: string; placeholder?: string }>()
<el-input :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable ... />
```

P7 attempted:

```diff
-defineProps<{ modelValue: string; placeholder?: string }>()
+defineProps<{ modelValue: string; placeholder?: string; ariaLabel?: string }>()
...
-  <el-input :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable ... />
+  <el-input :aria-label="ariaLabel || 'Search resources'" :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable ... />
```

Before hash: `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970`

After hash: `e8016bf862394784331475ed33da7ba2d539963babf3dd9d9114b0baafa068fe`

Patch signature: `34b110a3be276569a875aad99183c3b5411c95a9de125489c835c437c594b0ae`

Semantic patch signatures: round 1 `c7141b7060a522130258d06240b34b8d6cb1bc21ad87720ad59a53852ee5f1df`; round 2 `0073514576430fc6d52d31310ce620a09c3ef16adfff270b424495dc59f3ed07`

| Stage | SOURCE_VALUE_PRESENT | Evidence |
| --- | --- | --- |
| FilterBar call site | NO | Parent calls `<SearchInput :model-value="search" ... />`; no aria prop. |
| SearchInput props/template | YES | P7 adds `ariaLabel?: string` and fallback `'Search resources'`. |
| Owned ElInput VNode props | YES | Diagnostic compile includes `"aria-label": _ctx.ariaLabel || 'Search resources'`. |
| Served runtime JS asset | NO | Browser served `index-BOaW6a17.js`, which contains no `Search resources`. |
| Generated native input DOM | NO | P6 sample reports `input.el-input__inner` with empty `ariaLabel`, `title`, `associatedLabel`, `visibleText`. |

First break: source patch/build output to served runtime JS asset.

Search Source-to-DOM Propagation Break Located = YES
RESOURCES_SEARCH_TEXT_INPUT Primary Root Cause = RUNTIME_STALE_BUNDLE

## Select Propagation

Customer current source before attempted patch:

```vue
<el-select :model-value="category" :placeholder="term('category')" clearable ...>
```

P7 attempted:

```diff
-<el-select :model-value="category" :placeholder="term('category')" clearable ...>
+<el-select aria-label="Filter resources" :model-value="category" :placeholder="term('category')" clearable ...>
```

Before hash: `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`

After hash: `1fb9873b8c7fd1c397ed49a19819181d3ac4f13dcebfafabb5c6a2d52a933862`

Patch signature: `43a9b4e2c9bc9c535d2f6a2a0082a1254d1cc83ebce76e44d4eed8911a70ccb7`

Semantic patch signatures: round 1 `48de2866b1b68ba2d0db8a78d733631d79714e392105c391285d51ecf4638777`; round 2 `c61219550f169ee7cf1949c97545d5a0377db0e02509929cb1afa15a1095dea6`

| Stage | SOURCE_VALUE_PRESENT | Evidence |
| --- | --- | --- |
| FilterBar template source | YES | P7 adds literal `aria-label="Filter resources"` on owned `el-select`. |
| Compiled Vue VNode props | YES | Diagnostic compile emits `"aria-label": "Filter resources"` on `_component_el_select`. |
| ElSelect component props / runtime asset | NO in served runtime | Served active JS is stale and does not contain the patched component. |
| Actual `input.el-select__input` DOM | NO | P6 sample reports empty `ariaLabel`, `title`, `associatedLabel`, `visibleText`. |

The isolated proof target and customer P6 target are the same kind of native node: `input.el-select__input`. The proof rendered:

```html
<input type="text" class="el-select__input" role="combobox" aria-label="Filter resources" ...>
```

The final P6 customer sample rendered the same target class but without an accessible name:

```text
tag=input type=text className=el-select__input selector=#el-id-9891-11 ariaLabel="" title="" associatedLabel="" visibleText=""
```

Because the stale runtime is confirmed, this pass does not prove an Element Plus select propagation failure in the real patched code. It proves the patched select source/VNode was not the code observed by P6.

Select Source-to-DOM Propagation Break Located = YES
RESOURCES_FILTER_SELECT_INPUT Primary Root Cause = RUNTIME_STALE_BUNDLE

## Runtime Freshness

The browser consistently loaded:

```text
http://localhost:8094/assets/index-BOaW6a17.js
```

Served asset hash:

```text
d068ac1fb9d580bc5652c607f0e079024232e4785ea6c8430f8f26fba527a147
```

The customer local `frontend/dist/index.html` references:

```text
/assets/index-DQPeoKDV.js
```

Local dist asset hash:

```text
57d8eed314d4407c976dad6c273e51140fb75a16fab5c10e492a318388493d54
```

Requesting `http://localhost:8094/assets/index-DQPeoKDV.js` returned `200` with `Content-Type: text/html` and 432 bytes, i.e. nginx fallback HTML, not the built JS file. The served `index-BOaW6a17.js` contains none of `Search resources`, `Filter resources`, `p7UploadAccessibleScopes`, or `EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA`.

Runtime Freshness Verdict = STALE_RUNTIME_CONFIRMED

## Proof Fixture Validity

| Strategy | Proof Source Structure | Customer Source Structure | Proof DOM Target | Customer P6 DOM Target | Same Target | Same Type Context | Generalizable |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ElInput aria label / SearchInput wrapper explicit prop | render-function `SearchInputLike`, explicit `ariaLabel` prop forwarded to `ElInput` | SFC `SearchInput.vue`, P7 adds `ariaLabel?: string` and `:aria-label` fallback | `input.el-input__inner` | `input.el-input__inner` | YES | PARTIAL | YES for source/runtime; not implicated |
| ElSelect aria label | render-function `h(ElSelect, { 'aria-label': 'Filter resources' })` | SFC `FilterBar.vue`, P7 adds `aria-label="Filter resources"` | `input.el-select__input` | `input.el-select__input` | YES | YES | YES for source/runtime; not implicated |
| ElUpload scoped imperative file input aria | render-function wrapper ref queried after mount | SFC wrapper callback ref generated by P7 around `el-upload` | `input[type=file].el-upload__input` | `input[type=file].el-upload__input` | YES | NO | PARTIAL; proof omitted strict SFC callback-ref typing |

ElInput Proof Target Matches Customer P6 Target = YES
ElSelect Proof Target Matches Customer P6 Target = YES
ElUpload Proof Target Matches Customer P6 Target = YES

Original proof statement that was too broad:

- For upload, "scoped imperative file input aria is proven" was true for the DOM behavior, but too broad as an integration claim because the proof did not include strict Vue SFC template-ref callback typing.

Original proof statements not shown false by this diagnosis:

- ElInput aria-label reaches `input.el-input__inner`.
- ElSelect aria-label reaches `input.el-select__input`.

Those two were not actually exercised by the browser during P7 replay because the served runtime was stale.

## Root Causes And Ownership

ACCOUNT_PET_UPLOAD_INPUT Primary Root Cause = TYPE_SYSTEM_INTEGRATION_GAP
RESOURCES_SEARCH_TEXT_INPUT Primary Root Cause = RUNTIME_STALE_BUNDLE
RESOURCES_FILTER_SELECT_INPUT Primary Root Cause = RUNTIME_STALE_BUNDLE
Global Root Cause Classification = MIXED

Subsystem ownership:

| Logical Element | Next Owner |
| --- | --- |
| ACCOUNT_PET_UPLOAD_INPUT | P7_PATCH_GENERATOR and TYPE_INTEGRATION |
| RESOURCES_SEARCH_TEXT_INPUT | runtime bundle freshness validation around P7/P6 replay handoff |
| RESOURCES_FILTER_SELECT_INPUT | runtime bundle freshness validation around P7/P6 replay handoff |

Was V1.10 strategy SELECTION wrong? NO

Was V1.10 strategy IMPLEMENTATION wrong? PARTIAL. Upload implementation was type-incompatible; search/select implementation reached compiled VNode props.

Was the isolated PROOF too narrow? PARTIAL. Upload proof was too narrow for customer strict SFC type integration; input/select proof remains credible.

Was P6 observing a different DOM target than the proof? NO. The native targets match for all three strategies. P6 target contract is implicated only because replay evidence accepted source hashes without proving patched runtime bundle freshness.

Strategy Selection Was Primary Failure = NO
Strategy Integration Was Primary Failure = PARTIAL
Proof Scope Was Too Broad = PARTIAL
P6 Target Contract Is Implicated = PARTIAL

## Next Step

Recommended Next Step = E

E = MULTI_PART_HARDENING_REQUIRED

Bounded scope:

- Harden P7 patch generation for Element Plus upload scoped imperative strategies with Vue SFC strict-mode compatible callback-ref typing.
- Harden P7/P6 replay handoff to require runtime asset freshness evidence: the browser-loaded JS asset must correspond to the patched build output, not only to source hashes.

P7 V1.10 PROVEN STRATEGY CONTEXT DIVERGENCE ANALYSIS COMPLETE
