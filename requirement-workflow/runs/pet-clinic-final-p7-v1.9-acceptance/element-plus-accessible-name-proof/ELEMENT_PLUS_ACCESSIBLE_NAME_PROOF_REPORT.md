# Element Plus Accessible-Name Proof Report

Experiment Mode = ISOLATED_PROOF
Framework Logic Changes = 0
Customer Functional Source Changes = 0
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO
Vue Version = 3.5.41
Element Plus Version = 2.14.4
ElInput Proven Accessible-Name Strategy = EL_INPUT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_INPUT
ElSelect Proven Accessible-Name Strategy = EL_SELECT_ARIA_LABEL_ATTR_OR_PROP_ON_OWNED_EL_SELECT
ElUpload Proven Accessible-Name Strategy = EL_UPLOAD_SCOPED_IMPERATIVE_FILE_INPUT_ARIA
ElUpload Outer aria-label Reaches Generated File Input = NO
Proven Strategies Verified Against Rendered DOM = YES
Proven Strategies Verified Against P6 Semantics = YES
Multiple Upload Instance Ownership Safety Verified = YES
Recommended Next Step = IMPLEMENT_P7_V1_10_PROVEN_ELEMENT_PLUS_STRATEGIES

## Scope

This was an isolated component-library behavior experiment. It did not modify P6, P7, orchestrator, P8, or customer functional source.

Experiment fixture:

- `requirement-workflow/experiments/element-plus-accessible-name-proof/`

Proof artifacts:

- `element-plus-accessible-name-proof.json`
- `element-plus-accessible-name-proof.yaml`
- `rendered-dom-capture.json`

The fixture uses the customer project's installed `node_modules`, not a different package install.

## P6 Contract

P6 V1.1 collects `button,input,select,textarea,[role="button"]`.

P6 accepts a non-empty name from:

- `aria-label`
- `title`
- associated `<label for="id">`
- closest `<label>` ancestor
- `innerText`
- `value`

P6 does not currently count `placeholder` or `aria-labelledby`.

Evidence: `requirement-workflow/visual-validator/visual_qa_agent.py:679-691`, `1069-1082`, and `1648-1722`.

## Local Element Plus Evidence

Installed versions:

| Package | Declared | Installed |
| --- | --- | --- |
| Vue | `^3.5.12` | `3.5.41` |
| Element Plus | `^2.8.4` | `2.14.4` |
| Vite | `^8.2.2` | `8.2.2` |

Element Plus input:

- `ElInput` has `inheritAttrs: false`.
- The native generated input merges filtered attrs and binds `"aria-label": __props.ariaLabel`.
- Evidence: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/node_modules/element-plus/es/components/input/src/input.vue_vue_type_script_setup_true_lang.mjs:58-64`, `414-429`.

Element Plus select:

- `ElSelect` declares `ariaLabel` through `useAriaProps(["ariaLabel"])`.
- The internal combobox input binds `"aria-label": _ctx.ariaLabel`.
- Evidence: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/node_modules/element-plus/es/components/select/src/select.mjs:298-304` and `select2.mjs:200-218`.

Element Plus upload:

- `ElUploadContent` has `inheritAttrs: false`.
- It creates a visible root with `role="button"`.
- It creates the generated `input[type=file].el-upload__input` with no aria-label, title, label id, or generic attr forwarding.
- Evidence: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/node_modules/element-plus/es/components/upload/src/upload-content.vue_vue_type_script_setup_true_lang.mjs:23-28`, `136-166`.

## Strategy Matrix

| Component | Strategy | Rendered Target Result | P6 Result | Status |
| --- | --- | --- | --- | --- |
| ElInput | placeholder only | `input.el-input__inner` has no accepted name | FAIL | DISPROVEN |
| ElInput | `aria-label` attr | internal input receives `aria-label="Search resources"` | PASS | PROVEN |
| ElInput | `ariaLabel` prop | internal input receives `aria-label="Search via prop"` | PASS | PROVEN |
| ElInput | `title` attr | internal input receives `title="Search title"` | PASS | PROVEN |
| ElInput | native label ancestor | internal input has closest-label text `Search label` | PASS | PROVEN |
| SearchInput-like wrapper | no attr forwarding | internal input remains unnamed | FAIL | DISPROVEN |
| SearchInput-like wrapper | explicit ariaLabel prop forwarding | internal input receives `aria-label="Forwarded wrapper label"` | PASS | PROVEN |
| ElSelect | placeholder only | internal input remains unnamed | FAIL | DISPROVEN |
| ElSelect | `aria-label` attr | internal input receives `aria-label="Filter resources"` | PASS | PROVEN |
| ElSelect | `ariaLabel` prop | internal input receives `aria-label="Filter via prop"` | PASS | PROVEN |
| ElSelect | `title` attr | title does not reach internal input | FAIL | DISPROVEN |
| ElSelect | native label ancestor | internal input has closest-label text | PASS | PROVEN |
| ElUpload | baseline | generated file input remains unnamed | FAIL | DISPROVEN |
| ElUpload | outer `aria-label` | generated file input remains unnamed | FAIL | DISPROVEN |
| ElUpload | native label ancestor | generated file input has closest-label text | PASS | PROVEN |
| ElUpload | scoped imperative file input aria | owned generated file input receives `aria-label` | PASS | PROVEN |

## Customer-Shape Results

SearchInput shape:

- A wrapper that drops attrs fails.
- A wrapper that declares and forwards an `ariaLabel` prop to the owned `ElInput` passes.
- Therefore P7 must patch the actual owning `SearchInput.vue` wrapper, not only a parent component invocation.

FilterBar shape:

- Direct `ElSelect` `aria-label` or `ariaLabel` reaches the internal generated `input.el-select__input`.
- `title` on `ElSelect` does not reach the internal input and is not sufficient for P6.

EntityMediaEditor shape:

- `aria-label` on `<el-upload>` does not reach the generated file input.
- A closest native label ancestor passes P6.
- A scoped imperative root-ref strategy also passes P6 and avoids a page-global first-match query.

## Multiple-Instance Safety

The upload imperative strategy was tested with two upload instances:

| Instance | Scoped Root | Generated File Input Label | Owner Marker | P6 |
| --- | --- | --- | --- | --- |
| A | `data-upload-scope="A"` | `Upload scoped A` | `A` | PASS |
| B | `data-upload-scope="B"` | `Upload scoped B` | `B` | PASS |

No global first-match query was used. Each instance queried only within its own component root.

## Recommended P7 V1.10 Entries

| Component Type | Recommended Strategy |
| --- | --- |
| `ELEMENT_PLUS_INPUT` | Patch the owning `ElInput` source node with `aria-label`/`ariaLabel`, or patch the wrapper to forward an explicit `ariaLabel` prop, then require DOM target verification. |
| `ELEMENT_PLUS_SELECT` | Patch the owning `ElSelect` source node with `aria-label`/`ariaLabel`, then require DOM target verification. Do not use `title` for select. |
| `ELEMENT_PLUS_UPLOAD` | Prefer an ownership-scoped component-root ref that sets `aria-label` on only the generated `input[type=file].el-upload__input`; native label ancestor also passes P6 but changes surrounding structure more broadly. |

## Global Verdict

Reliable strategies are available for all three Element Plus control types under the installed stack. The next framework step should be P7 V1.10 strategy implementation using these proven mechanics, with the existing V1.9 DOM-target verification gate preserved.
