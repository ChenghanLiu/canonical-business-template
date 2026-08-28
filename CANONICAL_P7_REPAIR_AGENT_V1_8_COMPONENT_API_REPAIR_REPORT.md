# Canonical P7 Repair Agent V1.8 Component API Repair Report

## Scope

Framework-only hardening was performed inside `/Users/liuchenghan/Desktop/canonical-business-template`.

No Orchestrator, P1, P2, P3, P4, P5, P6, P8, or customer functional source changes were made for this hardening pass.

Diagnostic source:

`requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.7-acceptance/p7-v1.7-post-targeting-failure-analysis/`

Customer benchmark/reference was inspected only as evidence:

`/Users/liuchenghan/Desktop/pet-clinic-orchestrated-p7-v1.7`

## V1.7 Failure Mechanics

| Finding | Logical element | V1.7 selected target | Actual owner | Framework control | V1.7 patch | Functional |
| --- | --- | --- | --- | --- | --- | --- |
| `P6-ACCESSIBILITY-BASIC-854982B3` | `ACCOUNT_PET_UPLOAD_INPUT` | `AccountCenterView.vue` | `EntityMediaEditor.vue` | `ELEMENT_PLUS_UPLOAD` | template comment marker | No |
| `P6-ACCESSIBILITY-BASIC-C0FD40BD` | `RESOURCES_SEARCH_TEXT_INPUT` | `FilterBar.vue` | `SearchInput.vue` | `ELEMENT_PLUS_INPUT` | template comment marker | No |
| `P6-ACCESSIBILITY-BASIC-48985976` | `RESOURCES_FILTER_SELECT_INPUT` | `FilterBar.vue` | `FilterBar.vue` | `ELEMENT_PLUS_SELECT` | template comment marker | No |

The V1.7 local source check accepted marker comments, but fresh authoritative P6 BrowserSample replay still observed empty accessible-name fields on the generated Element Plus inputs.

## Implementation

Changed framework files:

- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`

Created hardening artifacts:

- `CANONICAL_P7_REPAIR_AGENT_V1_8_COMPONENT_API_REPAIR_REPORT.md`
- `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.7-acceptance/p7-v1.8-component-api-hardening/v1.7-repair-mechanics-gap.yaml`

V1.8 changes:

- Bumped P7 version from `1.7` to `1.8`.
- Added bounded Vue ownership tracing with `MAX_OWNERSHIP_TRACE_DEPTH = 3`.
- Added allowlist support for ownership-proven shared child components `SearchInput.vue` and `EntityMediaEditor.vue`.
- Preserved direct owner ranking so `FilterBar.vue` remains selected for `RESOURCES_FILTER_SELECT_INPUT`.
- Added control classification for `NATIVE_INPUT`, `ELEMENT_PLUS_INPUT`, `ELEMENT_PLUS_SELECT`, `ELEMENT_PLUS_UPLOAD`, and `ICON_BUTTON`.
- Added component-aware accessible-name repair mechanics for Element Plus input/select/upload source declarations.
- Added nested P6 selector extraction for shapes such as `actual.control.selector`.
- Added `patchEffect` and `semanticPatchSignature` attempt evidence.
- Added rejection before build/browser replay for `COMMENT_ONLY`, `MARKER_ONLY`, `WHITESPACE_ONLY`, and `NO_EFFECT` patches.
- Added controlled failure reason `NON_FUNCTIONAL_PATCH`.

## Regression Fixtures

Added/updated tests cover:

- marker-only accessibility patch rejection before BrowserSample replay;
- comment/whitespace-equivalent semantic patch rejection through the same classifier path;
- `ResourcesView -> FilterBar -> SearchInput -> el-input` ownership;
- direct `FilterBar.vue -> el-select` ownership;
- `AccountCenterView -> EntityMediaEditor -> el-upload` ownership;
- preserved V1.6 full-fidelity BrowserSample invocation behavior;
- preserved V1.7 component hint ranking where the hint is the actual owner.

## Validation

Commands run:

```bash
python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py
python3 -m py_compile requirement-workflow/repair/repair_agent.py requirement-workflow/repair/tests/test_repair_agent.py
```

Result:

- P7 repair-agent unit suite: `33` tests passed.
- Python compile check: passed.

## Boundaries Preserved

- Framework changes by this pass were limited to P7 repair agent/docs/tests/schemas and the required report artifacts.
- Customer functional source changes during hardening: `0`.
- Orchestrator changes: `0`.
- P1/P2/P3/P4/P5/P6/P8 logic changes: `0`.
- Attempt budget increased: No.
- Repair-round budget increased: No.
- Third repair round run: No.
- Full orchestrated acceptance run: No.

## Verdict

P7 V1.8 now traces shared-child ownership to the component that creates the failed interactive control, applies a real component-API source repair, and rejects marker/comment/no-op patches before expensive replay can treat them as meaningful work.

P7 REPAIR AGENT V1.8 COMPONENT API REPAIR HARDENING COMPLETE
