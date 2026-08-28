# P7 V1.7 Post-Targeting Failure Analysis

Analysis Mode = READ_ONLY
Code Changes Performed = 0
Customer Functional Source Changes = 0
Third Repair Round Executed = NO
Final Accessibility Findings Analyzed = 3
P7 V1.7 Selected Correct Owning Component = MIXED
FilterBar.vue Selected Where Ownership Confirmed = YES
Patches Applied To Non-Owning Components = 2
Round 2 Used Fresh P6 Failure Evidence = YES
Round 2 Repair Strategy Materially Different = NO
Runtime Asset Freshness = CONFIRMED
P7 Local Replay / Full P6 Agreement = CONSISTENT
Component API Awareness Gap = YES
Third Finding Origin = PREEXISTING_BUT_PREVIOUSLY_NOT_DETECTED
Global Root Cause = MIXED_P7_REPAIR_MECHANICS
Recommended Next Step = OTHER: HARDEN_P7_COMPONENT_API_AWARE_REPAIR_STRATEGY_AND_SHARED_COMPONENT_OWNERSHIP

## Final Findings

| Logical control | Final finding | Selector | Owner | P7 selected | Targeting |
| --- | --- | --- | --- | --- | --- |
| `ACCOUNT_PET_UPLOAD_INPUT` | `P6-ACCESSIBILITY-BASIC-854982B3` / `854982b3e71a2c55` | `input.el-upload__input[type=file]` | `EntityMediaEditor.vue` (`el-upload`) | `AccountCenterView.vue` | `PARTIAL_TARGET` |
| `RESOURCES_SEARCH_TEXT_INPUT` | `P6-ACCESSIBILITY-BASIC-C0FD40BD` / `c0fd40bd22c18e65` | `#el-id-4126-10`, rendered as `input.el-input__inner` | `SearchInput.vue` (`el-input`), called by `FilterBar.vue` | `FilterBar.vue` | `PARTIAL_TARGET` |
| `RESOURCES_FILTER_SELECT_INPUT` | `P6-ACCESSIBILITY-BASIC-48985976` / `48985976b512a1a0` | `#el-id-4126-11`, rendered as `input.el-select__input` | `FilterBar.vue` (`el-select`) | `FilterBar.vue` | `CORRECT_TARGET` |

All three have `checkId=P6-ACCESSIBILITY-BASIC`, `role=OWNER`, viewport `1440x900`, and `failureSemantics=NO_ASSOCIATED_LABEL`.

## Lineage

`ACCOUNT_PET_UPLOAD_INPUT` is original and stable across all rounds: same `findingId`, fingerprint, logical element, and root key.

The two resource controls are original roots but re-expressed under new ids because Element Plus runtime ids changed between captures. Their root keys stayed stable:

- `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_SEARCH_TEXT_INPUT`
- `ACCESSIBLE_NAME|/resources|FilterBar.vue|RESOURCES_FILTER_SELECT_INPUT`

The third finding is not a P7 regression. It was already present in `p6-round-0`; the final run still has three because current P6 reports both resource controls atomically plus the account upload input.

## Target Selection

For `RESOURCES_FILTER_SELECT_INPUT`, P7 V1.7 selected the correct owning file, `frontend/src/components/ui/FilterBar.vue`, with high confidence. The source declaration is:

```vue
<el-select :model-value="category" :placeholder="term('category')" clearable @update:model-value="$emit('update:category', String($event || ''))">
```

For `RESOURCES_SEARCH_TEXT_INPUT`, P7 selected `FilterBar.vue`, which owns the placement but not the actual generated input. `FilterBar.vue` calls:

```vue
<SearchInput :model-value="search" ... />
```

The actual `el-input` is in `frontend/src/components/ui/SearchInput.vue`.

For `ACCOUNT_PET_UPLOAD_INPUT`, P7 selected `AccountCenterView.vue`, but that page only instantiates `EntityMediaEditor`. The actual `el-upload` is in `frontend/src/components/ui/EntityMediaEditor.vue`, which was not in the P7 customer write allowlist.

## Patch Mechanics

The P7 journals did not preserve unified diffs, but the attempted post-patch hashes can be exactly reproduced. Both changed files match a single source mutation:

```diff
 <template>
+  <!-- P7-V1.2-accessible-control-fix -->
```

Hashes proved this:

- `AccountCenterView.vue`: after hash `6f513637116f1db0a18e97b20b09cbe72f150a72b4d611a6ec45fde416e29e49`
- `FilterBar.vue`: after hash `a9b368f6f0c895a0b41800643676c07ee2eb08f80a0fedf94a9bdb0f55e24d6e`

No attempted patch added a usable accessible-name API to `SearchInput.vue`, `EntityMediaEditor.vue`, `el-input`, `el-select`, or `el-upload`.

## Why The Patch Failed

P7’s `validatorCheckContexts` lost the selector even though P6 findings and handoff contexts contain selectors. The plan shows `selector=""` and `elementIdentity=""` for all three replay contexts. Because of that, `repair_accessibility()` skipped the Element Plus-specific branches and fell back to the generic marker patch.

The local target check then passed because it only checks for `aria-label` or the marker string in source. The authoritative live P6 replay failed because it evaluates the generated interactive input, where `accessibleName`, `ariaLabel`, `title`, `associatedLabel`, and `visibleText` remained empty.

## Validation Evidence

Round 1 and round 2 both collected fresh full-fidelity BrowserSamples. Runtime freshness is confirmed because live sample `assetIdentity.files` matched the post-patch hashes.

Round 2 sample evidence still showed:

- account: `input.el-upload__input[type=file]`, empty accessible name fields;
- resources: `input.el-input__inner`, empty accessible name fields;
- resources: `input.el-select__input`, empty accessible name fields.

P7 attempt history says attempt 2 was not materially different from attempt 1 for every group. Each group ended `ROLLED_BACK_INEFFECTIVE` with `PATCH_DID_NOT_AFFECT_RENDERED_PATH` followed by `ROOT_CAUSE_MISIDENTIFIED`. The repair-result notes say `identical failed retry rejected`.

## Answers To Hard Gate

1. Exact final logical controls: `ACCOUNT_PET_UPLOAD_INPUT`, `RESOURCES_SEARCH_TEXT_INPUT`, `RESOURCES_FILTER_SELECT_INPUT`.
2. Source owners: `EntityMediaEditor.vue`, `SearchInput.vue` via `FilterBar.vue`, and `FilterBar.vue`.
3. P7 selected: `AccountCenterView.vue`, `FilterBar.vue`, `FilterBar.vue`.
4. Round 1 patch: inserted only `<!-- P7-V1.2-accessible-control-fix -->` after `<template>`.
5. Patch affected real generated controls: no.
6. Live P6 evidence: fresh full-fidelity BrowserSamples with empty accessible name fields for each generated input.
7. Round 2 changed: nothing material; same patch signatures.
8. Round 2 materially different: no.
9. Local replay and full P6: consistent in outcome hierarchy; source-only local criteria passed, authoritative live replay and full P6 failed.
10. Source patch reached runtime: yes, asset hashes matched post-patch hashes.
11. Three findings now instead of two: the account upload finding was already present in the resumed `p6-round-0`; this is coverage/atomic reporting, not a retained P7 regression.
12. Remaining weakness: mixed, but mainly P7 repair mechanics and component API awareness; upload/search also need shared component ownership.
13. P6 contract now sufficient: mostly yes; P6 findings/handoff include useful selectors and component hints, but P7 drops selector into empty validator contexts.
14. Orchestrator behavior correct: yes; it reused checkpoints, reran P6, invoked P7 twice, and stopped when the repair budget was exhausted.

## Verdict

The controlling failure is not browser launch, orchestrator resume, or full-P6 fidelity. P7 V1.7 can now select `FilterBar.vue` where ownership is clear, but its repair implementation still uses a generic source-marker pattern and source-only success check. The future hardening should be narrow: preserve selector/control identity into repair attempts, understand Element Plus component APIs, and allow shared child component owners when the rendered control is generated below the selected page/component.
