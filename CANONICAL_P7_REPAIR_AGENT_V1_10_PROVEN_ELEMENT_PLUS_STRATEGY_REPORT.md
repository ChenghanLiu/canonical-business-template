# Canonical P7 Repair Agent V1.10 Proven Element Plus Strategy Report

## Required Lines

P7 Version = 1.10

Proof Vue Version = 3.5.41

Proof Element Plus Version = 2.14.4

P6 V1.1 Modified = NO

Orchestrator V1.0 Modified = NO

P8 V1.0 Modified = NO

Customer Functional Source Changes During Hardening = 0

Proven Strategy Registry Implemented = YES

Speculative Element Plus Accessibility Fallback Allowed = NO

ElInput Proven Strategy Integrated = YES

SearchInput Wrapper Forwarding Strategy Integrated = YES

ElSelect Proven Strategy Integrated = YES

ElUpload Outer aria-label Strategy Selected = NO

ElUpload Ownership-Scoped File Input Strategy Integrated = YES

Multiple Upload Instance Safety Preserved = YES

P7 V1.9 DOM Propagation KEEP Gate Preserved = YES

Functional Source Patch Alone Can Authorize KEEP = NO

Marker/Comment/No-Effect Rejection Preserved = YES

Repair Attempt Budget Increased = NO

## Proof Input

Proof artifacts used:

- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/element-plus-accessible-name-proof/element-plus-accessible-name-proof.json`
- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/element-plus-accessible-name-proof/element-plus-accessible-name-proof.yaml`
- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/element-plus-accessible-name-proof/ELEMENT_PLUS_ACCESSIBLE_NAME_PROOF_REPORT.md`
- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/element-plus-accessible-name-proof/rendered-dom-capture.json`

The proof stack was Vue 3.5.41, Element Plus 2.14.4, and Vite 8.2.2. The P6 accessible-name contract recognizes `aria-label`, `title`, associated labels, closest label text, inner text, and value; it does not count placeholder-only or `aria-labelledby` for this proof path.

## Strategy Integration

P7 V1.10 adds `PROVEN_ELEMENT_PLUS_ACCESSIBILITY_STRATEGIES` in `requirement-workflow/repair/repair_agent.py` for:

- `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME`
- `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`
- `ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME`

Repair plan and result hypothesis metadata now include proof-backed `strategyId`, `proofStatus`, `proofReference`, `sourceMechanic`, safety requirements, and verification requirements for Element Plus input/select/upload accessibility findings.

Input repairs use the proven `aria-label` path on the owned `<el-input>`. SearchInput-like wrappers are repaired by declaring/forwarding `ariaLabel` rather than repeatedly patching a parent call site that can drop attrs.

Select repairs use the proven `aria-label` path on the owned `<el-select>`. Disproven title-only and nearby text variants are not selected.

Upload repairs use the proven ownership-scoped generated file-input labelling strategy. The patch wraps each owned `<el-upload>` in a scoped root, registers that root, and labels only the generated `input[type="file"].el-upload__input` inside that root. Outer `<el-upload aria-label>` remains explicitly not selected, and global file-input queries remain rejected.

Unknown Element Plus accessibility components fail closed through `NO_PROVEN_REPAIR_STRATEGY` rather than speculative repair.

## Safety Preservation

V1.9 DOM target propagation is preserved: accessibility KEEP still requires fresh P6 BrowserSample replay, DOM target propagation `VERIFIED`, P6 replay `PASS`, and regression guard `PASS`.

V1.8 non-functional patch rejection is preserved for marker-only, comment-only, whitespace-only, no-effect, and unsafe global DOM query patches.

V1.7 source ownership ranking is preserved; SearchInput and EntityMediaEditor can still outrank route-level parents when ownership evidence traces through shared child components.

V1.6 full-fidelity replay policy is preserved; source-derived compatibility evidence remains diagnostic and cannot authorize KEEP.

Rollback behavior and the existing attempt budget are unchanged.

## Dry Strategy Preview

Preview artifacts were created under:

`requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/p7-v1.10-proven-strategy-hardening/`

Preview selections:

- `ACCOUNT_PET_UPLOAD_INPUT` -> `frontend/src/components/ui/EntityMediaEditor.vue` -> `ELEMENT_PLUS_UPLOAD_FILE_INPUT_ACCESSIBLE_NAME`
- `RESOURCES_SEARCH_TEXT_INPUT` -> `frontend/src/components/ui/SearchInput.vue` -> `ELEMENT_PLUS_INPUT_ACCESSIBLE_NAME` with wrapper forwarding
- `RESOURCES_FILTER_SELECT_INPUT` -> `frontend/src/components/ui/FilterBar.vue` -> `ELEMENT_PLUS_SELECT_ACCESSIBLE_NAME`

The reference customer project `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9` was not modified.

Reference customer hashes verified after hardening:

- `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8  /Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/src/components/ui/FilterBar.vue`
- `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970  /Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/src/components/ui/SearchInput.vue`
- `7c9edca6389cc77ca9b6efc0b48518217acf8a2ebdd33f0432b33e1741a6b9a0  /Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.9/frontend/src/components/ui/EntityMediaEditor.vue`

## Validation

- P7 focused tests: `python3 -m unittest requirement-workflow.repair.tests.test_repair_agent` -> 45 tests, OK
- P6 compatibility tests: `python3 -m unittest discover -s requirement-workflow/visual-validator/tests -p 'test_visual_qa_agent.py'` -> 36 tests, OK
- Orchestrator compatibility tests: `python3 -m unittest discover -s requirement-workflow/orchestrator/tests -p 'test_workflow_orchestrator.py'` -> 14 tests, OK
- Python compile: `python3 -m py_compile requirement-workflow/repair/repair_agent.py requirement-workflow/repair/tests/test_repair_agent.py requirement-workflow/visual-validator/visual_qa_agent.py requirement-workflow/orchestrator/workflow_orchestrator.py` -> OK
- JSON preview validation: `python3 -m json.tool .../proven-strategy-preview.json` -> OK
- YAML preview/schema parse: Ruby `YAML.load_file` for preview plus P7 plan/result schemas -> OK

Python `PyYAML` is not installed in the active Python 3.6 environment, so YAML parsing was validated with Ruby's standard YAML parser.

## Files Changed

Framework/tooling source:

- `requirement-workflow/repair/repair_agent.py`
- `requirement-workflow/repair/tests/test_repair_agent.py`

Framework/tooling docs and schemas:

- `requirement-workflow/README.md`
- `requirement-workflow/phases/07-autofix/README.md`
- `requirement-workflow/repair/README.md`
- `requirement-workflow/schemas/p7-repair-plan.schema.yaml`
- `requirement-workflow/schemas/p7-repair-result.schema.yaml`

Hardening artifacts:

- `CANONICAL_P7_REPAIR_AGENT_V1_10_PROVEN_ELEMENT_PLUS_STRATEGY_REPORT.md`
- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/p7-v1.10-proven-strategy-hardening/proven-strategy-preview.json`
- `requirement-workflow/runs/pet-clinic-final-p7-v1.9-acceptance/p7-v1.10-proven-strategy-hardening/proven-strategy-preview.yaml`

Customer functional source changed during this hardening: none.
