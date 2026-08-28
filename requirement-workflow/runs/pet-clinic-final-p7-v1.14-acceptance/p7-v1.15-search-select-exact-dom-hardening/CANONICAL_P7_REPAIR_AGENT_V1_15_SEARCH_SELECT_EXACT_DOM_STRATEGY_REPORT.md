# Canonical P7 Repair Agent V1.15 Search Select Exact-DOM Strategy Report
P7 Version = 1.15
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
P8 V1.0 Modified = NO
Customer Functional Source Changes During Hardening = 0
Docker Runtime Identity Semantics Changed = NO
Transactional Runtime Semantics Changed = NO
Running Image Observer Semantics Changed = NO
Upload Proven Strategy Semantics Changed = NO
Search Exact-DOM Strategy Integrated = YES
Select Exact-DOM Strategy Integrated = YES
Search/Select Strategy Proof Status = PROVEN
Search/Select Exact-DOM Strategy Uses Page-Global Query = NO
Search/Select Multi-Instance Safety Preserved = YES
Search/Select Lifecycle Safety Preserved = YES
Search/Select P6-Equivalent Fixture = PASS
Old Search/Select Declarative Strategy Preferred For Customer Shape = NO
Speculative Accessibility Strategy Fallback Allowed = NO
Repair Attempt Budget Increased = NO
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO

## Scope
- Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
- Customer reference inspected but not modified: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.14`
- Modified framework surface: P7 repair agent and P7 repair-agent tests only.
- No P6, orchestrator, P8, Docker/runtime identity, transaction semantics, rollback semantics, observer semantics, upload semantics, or customer functional source changes were made.

## Integrated Strategies
| Control | Owner Shape | Strategy | Native Target | Page-Global Query | Status |
| --- | --- | --- | --- | --- | --- |
| RESOURCES_SEARCH_TEXT_INPUT | frontend/src/components/ui/SearchInput.vue | SEARCH_INPUT_EXACT_DOM_ACCESSIBLE_NAME | input.el-input__inner | NO | INTEGRATED |
| RESOURCES_FILTER_SELECT_INPUT | frontend/src/components/ui/FilterBar.vue | ELEMENT_PLUS_SELECT_EXACT_DOM_ACCESSIBLE_NAME | input.el-select__input | NO | INTEGRATED |

## Proof Basis
- Source proof directory: `requirement-workflow/runs/pet-clinic-final-p7-v1.14-acceptance/search-select-exact-dom-proof/`
- Search Proof Status = PROVEN_EXACT_DOM_STRATEGY
- Select Proof Status = PROVEN_EXACT_DOM_STRATEGY
- Search/Select baseline failure reproduced = YES
- Search/Select exact-DOM strategy proven = YES
- Multi-instance/lifecycle/P6-equivalent = PASS
- Isolated declarative Search/Select reached native targets, but V1.14 transaction evidence still requires customer-shape exact-DOM hardening rather than unconstrained declarative preference.

## Code Evidence
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/repair/repair_agent.py:180-199`: Search exact-DOM strategy registry entry
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/repair/repair_agent.py:219-238`: Select exact-DOM strategy registry entry
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/repair/repair_agent.py:1273-1282`: ownership-scoped exact-DOM strategy selector
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/repair/repair_agent.py:3335-3480`: exact-DOM helper, scoped wrapper, and applicability gate
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/repair/repair_agent.py:1665-1701`: unsafe global input query rejection and exact-DOM functional classification

## Dry Strategy Preview
- Search preview changed in memory only: before `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970`, preview `8f16c2aa1b567548521fe7a72958f51d8d7a44cdc2f1af608dc22bb55c1887fb`.
- Select preview changed in memory only: before `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`, preview `f345e8ad2f1be69b858aaf35c6f6ce0a97b72d4f6973c0180902b7ec576458fb`.
- Search preview contains exact native selector and no `document.querySelector`; TypeScript helper uses `unknown` and `HTMLElement`, not `any`.
- Select preview contains exact native selector, scoped wrappers, multi-instance indexes, and no `document.querySelector`.

## Validation
- python3 -m py_compile requirement-workflow/repair/repair_agent.py -> PASS
- python3 -m unittest requirement-workflow/repair/tests/test_repair_agent.py -> PASS, tests: 71
- python3 -m unittest requirement-workflow/visual-validator/tests/test_visual_qa_agent.py requirement-workflow/orchestrator/tests/test_workflow_orchestrator.py -> PASS, tests: 50

## Customer Mutation Check
- `frontend/src/components/ui/SearchInput.vue` hash after hardening: `9e52f71972c7779caaa9c372f18cff755a656dc680edecb125f8d1df26dc7970`
- `frontend/src/components/ui/FilterBar.vue` hash after hardening: `d1815323218a4bdc6abae925ff768b3d981f88d86d33c92536853928f07362a8`
- `frontend/src/components/ui/EntityMediaEditor.vue` hash after hardening: `8be57f542ea1e0a340c50d92cb60ecbbbf507e6b02302e6aa03a59bf3dc5126c`
- Customer hashes match recorded pre-hardening values: YES

## Conclusion
P7 V1.15 now prefers the proven ownership-scoped exact-DOM SearchInput/FilterBar strategies only for the proven customer shapes, rejects unsafe page-global input queries, and preserves the generic Element Plus declarative proof entries as context-constrained knowledge rather than broad authorization.
