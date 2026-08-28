# P7 V1.14 Success-Failure Differential Analysis Report
Diagnostic Mode = READ_ONLY
P7 V1.14 Modified = NO
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Additional Repair Rounds Executed = 0
Additional Full Acceptance Runs = 0
Upload Used As Success Control = YES
ACCOUNT_PET_UPLOAD_INPUT Final Status = RESOLVED
RESOURCES_SEARCH_TEXT_INPUT Final Status = STILL_OPEN
RESOURCES_FILTER_SELECT_INPUT Final Status = STILL_OPEN
V1.14 Final Transaction Consistency = CONSISTENT
Running Image Observation Failures = 0
Search First Divergence From Upload Success Path = DOM_PROPAGATION
Select First Divergence From Upload Success Path = DOM_PROPAGATION
Search Patch Matches Proven Strategy = PARTIAL
Select Patch Matches Proven Strategy = SEMANTIC
Search Accessibility Semantic Reached Native Input = NO
Select Accessibility Semantic Reached P6 Target = NO
Original ElSelect Proof Target Matches V1.14 P6 Target = PARTIAL
Search P6 Target Assessment = STABLE_LOGICAL_TARGET_DYNAMIC_SELECTOR_UNAFFECTED_BY_PATCH
Select P6 Target Assessment = STABLE_LOGICAL_TARGET_DYNAMIC_SELECTOR_UNAFFECTED_BY_PATCH
Search Round 2 Materially Different = NO
Select Round 2 Materially Different = NO
RESOURCES_SEARCH_TEXT_INPUT Primary Root Cause = Declarative wrapper/ElInput API patch did not propagate an accessible name to the generated native input observed by P6; retry repeated identical source mechanics.
RESOURCES_FILTER_SELECT_INPUT Primary Root Cause = Declarative aria-label on ElSelect did not propagate an accessible name to the generated internal select input observed by P6; retry repeated identical source mechanics.
Global Root Cause Classification = PROOF_TO_RUNTIME_DOM_PROPAGATION_GAP_NOT_DOCKER_NOT_BUILD
Search Architectural Owner = P7 Element Plus input repair strategy and wrapper propagation proof contract
Select Architectural Owner = P7 Element Plus select repair strategy and P6 target/proof contract
Recommended Next Action = B

## Verdict
V1.14 was transactionally consistent and correctly refused to keep ineffective Search/Select repairs. The remaining gap is the proven-strategy-to-customer-runtime DOM propagation contract for Element Plus Input/Select, not Docker freshness, build provenance, or rollback.

## Compact Stage Matrix
| Stage | ACCOUNT_PET_UPLOAD_INPUT | RESOURCES_SEARCH_TEXT_INPUT | RESOURCES_FILTER_SELECT_INPUT |
| ----- | ----- | ----- | ----- |
| OWNER_SELECTION | PASS: selected frontend/src/components/ui/EntityMediaEditor.vue owning Element Plus upload root | PASS/PARTIAL: selected SearchInput.vue via shared child trace although P6 componentHint remains FilterBar.vue | PASS: selected FilterBar.vue direct component hint owning el-select |
| STRATEGY_SELECTION | PASS: ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME / PROVEN | PASS: ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME / PROVEN | PASS: ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME / PROVEN |
| SOURCE_PATCH_GENERATION | PASS: scoped wrapper and onMounted/onUpdated generated-file-input aria setter | PASS: SearchInput.vue prop + :aria-label generated | PASS: aria-label added to owned <el-select> |
| PATCH_MATCHES_PROOF | SEMANTIC: matches scoped imperative upload proof mechanic | PARTIAL: resembles wrapper-explicit-prop proof but does not demonstrate native input propagation in the customer SFC/template path | SEMANTIC: matches aria-label-on-ElSelect proof mechanic, but customer runtime proof did not reach P6 target |
| LOCAL_BUILD | PASS | PASS | PASS |
| DOCKER_BUILD_PROVENANCE | PASS: DOCKER_INTERNAL_BUILD, image observation matched | PASS: DOCKER_INTERNAL_BUILD, image observation matched | PASS: DOCKER_INTERNAL_BUILD, image observation matched |
| RUNNING_IMAGE | PASS | PASS | PASS |
| RUNTIME_FRESHNESS | FRESH | FRESH | FRESH |
| DOM_TARGET_RESOLUTION | PASS: input.el-upload__input[type=file] | FAIL: P6 replay target #el-id-* remained in missingControlNames with no ariaLabel | FAIL: P6 replay target #el-id-* remained in missingControlNames with no ariaLabel |
| DOM_PROPAGATION | VERIFIED | TARGET_NOT_FOUND | TARGET_NOT_FOUND |
| P6_SINGLE_CHECK | PASS | FAIL | FAIL |
| REGRESSION_GUARD | PASS | PASS | PASS |
| GROUP_OUTCOME | KEPT_PENDING_FULL_REVALIDATION | ROLLED_BACK_INEFFECTIVE | ROLLED_BACK_INEFFECTIVE |
| FULL_P6 | RESOLVED after round 1 and absent from final P6 | STILL_OPEN | STILL_OPEN |

## Exact Failed Patches
### RESOURCES_SEARCH_TEXT_INPUT
File: `frontend/src/components/ui/SearchInput.vue`

Before hash: `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970`

After hash: `e8016bf862394784331475ed33da7ba2d539963babf3dd9d9114b0baafa068fe`

```diff
--- before/frontend/src/components/ui/SearchInput.vue
+++ patched/frontend/src/components/ui/SearchInput.vue
@@ -1,8 +1,8 @@
 <script setup lang="ts">
 import { t } from '../../locales'
-defineProps<{ modelValue: string; placeholder?: string }>()
+defineProps<{ modelValue: string; placeholder?: string; ariaLabel?: string }>()
 defineEmits<{ 'update:modelValue': [value: string]; search: [] }>()
 </script>
 <template>
-  <el-input :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable @update:model-value="$emit('update:modelValue', String($event))" @keyup.enter="$emit('search')" />
+  <el-input :aria-label="ariaLabel || 'Search resources'" :model-value="modelValue" :placeholder="placeholder || t('actions.search')" clearable @update:model-value="$emit('update:modelValue', String($event))" @keyup.enter="$emit('search')" />
 </template>
```
### RESOURCES_FILTER_SELECT_INPUT
File: `frontend/src/components/ui/FilterBar.vue`

Before hash: `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`

After hash: `1fb9873b8c7fd1c397ed49a19819181d3ac4f13dcebfafabb5c6a2d52a933862`

```diff
--- before/frontend/src/components/ui/FilterBar.vue
+++ patched/frontend/src/components/ui/FilterBar.vue
@@ -8,7 +8,7 @@
 <template>
   <div class="filter-bar">
     <SearchInput :model-value="search" @update:model-value="$emit('update:search', $event)" @search="$emit('apply')" />
-    <el-select :model-value="category" :placeholder="term('category')" clearable @update:model-value="$emit('update:category', String($event || ''))">
+    <el-select aria-label="Filter resources" :model-value="category" :placeholder="term('category')" clearable @update:model-value="$emit('update:category', String($event || ''))">
       <el-option :label="term('catalog')" value="Equipment" />
       <el-option :label="t('admin.media')" value="Venue" />
       <el-option :label="term('reservation')" value="Service" />
```

## Lineage Summary
### ACCOUNT_PET_UPLOAD_INPUT
- Round 1 group `P6-RG-001` attempt 1: owner `frontend/src/components/ui/EntityMediaEditor.vue`, strategy `ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `VERIFIED`, P6 single `PASS`, guard `PASS`, outcome `KEPT_PENDING_FULL_REVALIDATION`, rollback `NONE`, transaction `CONSISTENT`.
### RESOURCES_SEARCH_TEXT_INPUT
- Round 1 group `P6-RG-003` attempt 1: owner `frontend/src/components/ui/SearchInput.vue`, strategy `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 1 group `P6-RG-003` attempt 2: owner `frontend/src/components/ui/SearchInput.vue`, strategy `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 2 group `P6-RG-002` attempt 1: owner `frontend/src/components/ui/SearchInput.vue`, strategy `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 2 group `P6-RG-002` attempt 2: owner `frontend/src/components/ui/SearchInput.vue`, strategy `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
### RESOURCES_FILTER_SELECT_INPUT
- Round 1 group `P6-RG-002` attempt 1: owner `frontend/src/components/ui/FilterBar.vue`, strategy `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 1 group `P6-RG-002` attempt 2: owner `frontend/src/components/ui/FilterBar.vue`, strategy `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 2 group `P6-RG-001` attempt 1: owner `frontend/src/components/ui/FilterBar.vue`, strategy `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.
- Round 2 group `P6-RG-001` attempt 2: owner `frontend/src/components/ui/FilterBar.vue`, strategy `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`, proof `PROVEN`, mechanic `EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT`, build `PASS`, runtime `FRESH`, image `OBSERVED/MATCH`, DOM `TARGET_NOT_FOUND`, P6 single `FAIL`, guard `PASS`, outcome `ROLLED_BACK_INEFFECTIVE`, rollback `PATCH_DID_NOT_AFFECT_RENDERED_PATH,ROOT_CAUSE_MISIDENTIFIED`, transaction `CONSISTENT`.

## Source-To-DOM Trace
- `SearchInput.vue`: FilterBar line 10 renders <SearchInput>; SearchInput line 7 renders <el-input>. V1.14 patch added ariaLabel prop and :aria-label on <el-input>, but replay still saw input.el-input__inner/#el-id-* with empty ariaLabel/accessibility fields.
- `FilterBar.vue`: FilterBar line 11 owns <el-select>. V1.14 patch added aria-label="Filter resources" to that tag, but replay still saw input.el-select__input/#el-id-* with empty ariaLabel/accessibility fields.
- `EntityMediaEditor.vue`: Upload repair lines 104-131 imperatively labels the generated input[type=file].el-upload__input inside a scoped root; lines 146-161 wrap the owned upload component. Replay verified the target no longer appeared in missingControlNames.

## Hard Diagnostic Gate Questions
1. Was P7 V1.14 modified? Answer: NO
2. Was P6 V1.1 modified? Answer: NO
3. Was Orchestrator V1.0 modified? Answer: NO
4. Were customer functional sources changed during this diagnostic? Answer: NO
5. Were extra repair rounds executed? Answer: NO
6. Were extra full acceptance runs executed? Answer: NO
7. Did Docker/runtime freshness explain the failures? Answer: NO; all observed post-patch runtime checks were FRESH and running image observations matched intended images.
8. What is the first Search divergence from Upload? Answer: DOM_PROPAGATION: Search source/build/runtime passed, but native input remained unnamed in exact P6 replay.
9. What is the first Select divergence from Upload? Answer: DOM_PROPAGATION: Select source/build/runtime passed, but internal select input remained unnamed in exact P6 replay.
10. Did Search round 2 differ materially from round 1? Answer: NO; same patchSignature 34b110a3be276569a875aad99183c3b5411c95a9de125489c835c437c594b0ae.
11. Did Select round 2 differ materially from round 1? Answer: NO; same patchSignature 43a9b4e2c9bc9c535d2f6a2a0082a1254d1cc83ebce76e44d4eed8911a70ccb7.
12. Did Search accessibility semantic reach the native input? Answer: NO; P6 replay actualControl ariaLabel/accessibility fields stayed empty.
13. Did Select accessibility semantic reach the P6 target? Answer: NO; P6 replay actualControl ariaLabel/accessibility fields stayed empty.
14. Does the original ElSelect proof target match V1.14 P6 target? Answer: PARTIAL; both concern generated input.el-select__input, but V1.14 P6 targets dynamic #el-id-* controls and evidence lacks a matching proof target id.
15. Was owner selection globally wrong? Answer: NO; Search owner was partial/shared-wrapper, Select owner was direct, Upload owner was correct.
16. Was strategy selection unproven? Answer: NO; all three selected Element Plus strategies recorded PROVEN.
17. Was source patch generation non-functional? Answer: NO; patchEffect was FUNCTIONAL_SOURCE_PATCH for all attempts.
18. Was local build failing? Answer: NO; npm run build exitCode 0 for all attempts.
19. Were failures correctly rolled back? Answer: YES; Search and Select were ROLLED_BACK_INEFFECTIVE and final source contains only the kept Upload repair.
20. What is the recommended next action? Answer: B: implement a bounded P7 V1.15 proof/runtime strategy correction for Element Plus Input/Select propagation or P6 target interpretation before attempting further repairs.

## Primary Root Cause
Search and Select both passed owner selection, strategy selection, source patch generation, local build, Docker provenance, running image observation, runtime freshness, and regression guard. Both failed at the same first material stage: DOM propagation into the exact generated native Element Plus input target consumed by P6 BrowserSample replay. Upload is the success control because it labels the generated file input directly inside an owned scope, and P6 replay verified the target disappeared from missingControlNames.
