# Canonical P7 Repair Agent V1.9 DOM Target Accessibility Report

P7 Version = 1.9
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
P8 V1.0 Modified = NO
Customer Functional Source Changes During Hardening = 0
DOM Target Propagation Verification Implemented = YES
Accessibility KEEP Requires DOM Target Propagation = YES
Accessibility KEEP Requires P6 PASS = YES
Functional Source Patch Alone Can Authorize KEEP = NO
Element Plus Input Strategy DOM-Verified = YES
Element Plus Select Strategy DOM-Verified = YES
Element Plus Upload Strategy DOM-Verified = YES
ElUpload Outer aria-label Considered Sufficient For File Input = NO
Ownership-Scoped Upload Repair Strategy Supported = YES
Marker/Comment/No-Effect Rejection Preserved = YES
P7 V1.8 Ownership Trace Preserved = YES
P7 V1.6 Full-Fidelity Replay Preserved = YES
Repair Attempt Budget Increased = NO
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO

## Source Evidence

- Diagnosis source: `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.8-acceptance/element-plus-accessibility-propagation-analysis/`.
- Gap record: `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.8-acceptance/p7-v1.9-dom-target-hardening/v1.8-dom-propagation-gap.yaml`.
- Preview output: `requirement-workflow/runs/pet-clinic-orchestrated-p7-v1.8-acceptance/p7-v1.9-dom-target-hardening/preview-output/`.

## V1.8 Gap

V1.8 chose the correct source owners but did not require proof that the generated DOM node checked by P6 received a valid name:

| Logical element | Source owner | P6 DOM target | V1.8 patch | Observed gap |
| --- | --- | --- | --- | --- |
| `ACCOUNT_PET_UPLOAD_INPUT` | `frontend/src/components/ui/EntityMediaEditor.vue` | `input.el-upload__input[type=file]` | `aria-label` on `<el-upload>` | Outer upload label did not reach generated file input. |
| `RESOURCES_FILTER_SELECT_INPUT` | `frontend/src/components/ui/FilterBar.vue` | `input.el-select__input` | `aria-label` on `<el-select>` | Live replay still observed empty name fields. |
| `RESOURCES_SEARCH_TEXT_INPUT` | `frontend/src/components/ui/SearchInput.vue` | `input.el-input__inner` | `:aria-label` on `<el-input>` | Live replay still observed empty name fields. |

P6 V1.1 checks `button,input,select,textarea,[role="button"]` and accepts `aria-label`, `title`, associated labels, inner text, and value. Placeholder and `aria-labelledby` remain outside the current P6 collector contract.

## V1.9 Hardening

P7 now records source patch intent separately from the rendered DOM target using `domVerificationTargets` and `patchIntentContracts`. Accessibility KEEP now requires:

- functional source patch classification,
- fresh P6 BrowserSample replay,
- `domTargetPropagation.status = VERIFIED`,
- P6 replay PASS,
- bounded regression guard PASS.

Functional source patches that do not propagate are classified as `FUNCTIONAL_BUT_NOT_PROPAGATED` and receive `ACCESSIBILITY_PROP_NOT_PROPAGATED` or `DOM_TARGET_NOT_FOUND` failure reasons. Unsafe global file-input selectors are rejected as `UNSAFE_GLOBAL_DOM_QUERY`.

## Component Strategies

| Component | First mechanic | Retry mechanic | KEEP proof |
| --- | --- | --- | --- |
| Element Plus input | `EL_INPUT_ARIA_LABEL_API` | `EL_INPUT_LABEL_ASSOCIATION` after propagation failure | Internal `input.el-input__inner` has a P6-recognized name. |
| Element Plus select | `EL_SELECT_ARIA_LABEL_API` | `EL_SELECT_LABEL_ASSOCIATION` after propagation failure | Internal `input.el-select__input` has a P6-recognized name. |
| Element Plus upload | `EL_UPLOAD_OWNED_LABEL_ASSOCIATION` | Same ownership-scoped label strategy | Generated `input.el-upload__input[type=file]` has `associatedLabel`. |

`<el-upload aria-label="...">` is intentionally not considered sufficient for the generated file input.

## Implementation Evidence

- Version and failure taxonomy: `requirement-workflow/repair/repair_agent.py`.
- Plan model additions: `domVerificationTargets` and `patchIntentContracts`.
- DOM verification logic: `verify_dom_target_propagation`.
- Upload repair mechanic: `repair_element_plus_upload`.
- KEEP gate: `keep_eligibility_for` requires verified DOM target propagation for accessibility repairs.
- Result metrics: `domTargetPropagationChecksPlanned`, `domTargetPropagationChecksExecuted`, `domTargetPropagationVerified`, `domTargetPropagationNotPropagated`, `domTargetPropagationTargetNotFound`, and `domTargetPropagationBlocked`.
- Plan schema updated: `requirement-workflow/schemas/p7-repair-plan.schema.yaml`.
- Result schema updated: `requirement-workflow/schemas/p7-repair-result.schema.yaml`.
- P7 docs updated: `requirement-workflow/repair/README.md` and `requirement-workflow/phases/07-autofix/README.md`.

## Preview Result

Preview was generated against a temporary copy of `/Users/liuchenghan/Desktop/pet-clinic-orchestrated-p7-v1.8`; the reference customer target was not modified.

| Metric | Value |
| --- | --- |
| Preview status | `PARTIAL` |
| Groups attempted | `3` |
| Groups kept | `0` |
| Customer files changed in reference target | `0` |
| DOM target checks planned | `3` |
| DOM target checks executed | `3` |
| DOM target verified | `0` |
| DOM target not propagated | `3` |

The preview confirms the hardened behavior: when evidence still shows the intended P6 DOM targets with empty accessible-name fields, P7 rolls back and does not authorize KEEP.

## Validation

- `python3 -m py_compile requirement-workflow/repair/repair_agent.py requirement-workflow/repair/tests/test_repair_agent.py`
- `python3 -m unittest requirement-workflow.repair.tests.test_repair_agent` -> 43 tests passed.
- `python3 -m py_compile requirement-workflow/visual-validator/visual_qa_agent.py requirement-workflow/orchestrator/workflow_orchestrator.py`
- `python3 -m unittest discover -s requirement-workflow/visual-validator/tests -p 'test_visual_qa_agent.py'` -> 36 tests passed.
- `python3 -m unittest discover -s requirement-workflow/orchestrator/tests -p 'test_workflow_orchestrator.py'` -> 14 tests passed.

## Reference Customer Integrity

Reference customer functional source hashes after hardening:

- `SearchInput.vue`: `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970`
- `FilterBar.vue`: `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`
- `EntityMediaEditor.vue`: `7c9edca6389cc77ca9b6efc0b48518217acf8a2ebdd33f0432b33e1741a6b9a0`

These match the known post-V1.8 reference hashes; no customer functional source was changed during V1.9 hardening.

## Final Status

V1.9 implements DOM-target-verified accessibility hardening while preserving the V1.8 ownership trace, V1.6 full-fidelity replay requirement, existing P6 behavior, orchestrator behavior, P8 behavior, and repair attempt budgets.
