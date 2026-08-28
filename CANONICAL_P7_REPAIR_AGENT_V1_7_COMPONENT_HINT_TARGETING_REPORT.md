# Canonical P7 Repair Agent V1.7 Component-Hint Targeting Report

## Scope

Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`

Read-only customer benchmark: `/Users/liuchenghan/Desktop/pet-clinic-orchestrated-p6-v1.1`

Acceptance lineage inspected: `requirement-workflow/runs/pet-clinic-orchestrated-p6-v1.1-acceptance`

No customer functional source was modified during this hardening pass.

## Root Cause

P6 V1.1 correctly emitted stable component and logical-element evidence for the two remaining `/resources` accessibility findings:

- `P6-RG-001`: `RESOURCES_FILTER_SELECT_INPUT`, `groupComponentHints=["FilterBar.vue"]`
- `P6-RG-002`: `RESOURCES_SEARCH_TEXT_INPUT`, `groupComponentHints=["FilterBar.vue"]`

P7 V1.6 still selected `frontend/src/views/user/ResourcesView.vue` from route-level source mapping. The actual source owner is `frontend/src/components/ui/FilterBar.vue`, which renders the `SearchInput` and `el-select` controls that generate the failing Element Plus DOM inputs. `FilterBar.vue` also was not present in the P7 customer write allowlist.

Root-cause artifact:

`requirement-workflow/runs/pet-clinic-orchestrated-p6-v1.1-acceptance/p7-v1.7-targeting-hardening/v1.6-target-selection-gap.yaml`

## Implementation

P7 V1.7 adds a bounded target candidate layer:

- consumes `componentHint`, `sourceHint`, `groupComponentHints`, `allowedPathHints`, `logicalElement`, and `targetLogicalElements`
- resolves hinted Vue component files under `frontend/src`
- ranks direct component/source hints before route fallback
- traces logical controls and generated Element Plus selectors back to source anchors such as `SearchInput/el-input`, `el-select`, and `el-upload`
- records `targetOwnershipHypothesis` and `rankedTargetCandidates` in the generated repair plan
- keeps V1.6 full-fidelity BrowserSample replay behavior unchanged

Preview artifacts:

- `requirement-workflow/runs/pet-clinic-orchestrated-p6-v1.1-acceptance/p7-v1.7-targeting-hardening/v1.7-targeting-preview.yaml`
- `requirement-workflow/runs/pet-clinic-orchestrated-p6-v1.1-acceptance/p7-v1.7-targeting-hardening/v1.7-targeting-preview.json`

## Preview Result

| Repair Group | V1.6 Target | V1.7 Selected Target | Candidate Type | Confidence |
| --- | --- | --- | --- | --- |
| `P6-RG-001` | `frontend/src/views/user/ResourcesView.vue` | `frontend/src/components/ui/FilterBar.vue` | `DIRECT_COMPONENT_HINT` | `HIGH` |
| `P6-RG-002` | `frontend/src/views/user/ResourcesView.vue` | `frontend/src/components/ui/FilterBar.vue` | `DIRECT_COMPONENT_HINT` | `HIGH` |

## Validation

P7 focused tests:

`python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py`

Result: `OK`, 29 tests.

P6 compatibility tests:

`python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py`

Result: `OK`, 32 tests.

Orchestrator compatibility tests:

`python3 -m unittest requirement-workflow/orchestrator/tests/test_workflow_orchestrator.py`

Result: `OK`, 14 tests.

Shared workflow tests:

`python3 -m unittest discover requirement-workflow/tests`

Result: `OK`, 30 tests.

Customer source immutability hashes before and after preview/hardening:

- `FilterBar.vue`: `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`
- `ResourcesView.vue`: `cb6892899288e977feead0449ae8318aee9e0596af5b2f69fad26848ca9ab693`

## Required Acceptance Lines

P7 Version = 1.7

P6 V1.1 Modified = NO

Orchestrator V1.0 Modified = NO

P7 V1.6 Full-Fidelity Replay Preserved = YES

Component Hints Consumed As First-Class Target Evidence = YES

Logical Elements Consumed As Target Anchors = YES

Source Ownership Trace Implemented = YES

Page Route Component Is Default Repair Root = NO

Generated Framework DOM Can Be Traced To Source Component = YES

Customer Functional Source Changes During Hardening = 0

Third Repair Round Executed = NO

Full Orchestrated Acceptance Performed = NO
