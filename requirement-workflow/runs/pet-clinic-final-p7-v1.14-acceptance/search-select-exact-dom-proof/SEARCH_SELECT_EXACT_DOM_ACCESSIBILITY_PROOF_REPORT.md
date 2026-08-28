# Search Select Exact-DOM Accessibility Proof Report
Experiment Mode = CUSTOMER_SHAPE_ISOLATED_PROOF
P7 V1.14 Modified = NO
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Additional Repair Rounds Executed = 0
Additional Full Acceptance Runs = 0
Upload Success Principle Used As Control = YES
Search Customer-Shape Baseline Failure Reproduced = YES
Search Declarative Strategy Reaches Exact P6 Native Target = YES
Search Ownership-Scoped Exact-DOM Strategy Proven = YES
Search Multi-Instance Safety = PASS
Search Lifecycle Safety = PASS
Search P6-Equivalent Result = PASS
Select Customer-Shape Baseline Failure Reproduced = YES
Select Declarative Strategy Reaches Exact P6 Native Target = YES
Select Ownership-Scoped Exact-DOM Strategy Proven = YES
Select Multi-Instance Safety = PASS
Select Lifecycle Safety = PASS
Select P6-Equivalent Result = PASS
Search P6 Target Assessment = P6_TARGET_CONFIRMED
Select P6 Target Assessment = P6_TARGET_CONFIRMED
Search Proof Status = PROVEN_EXACT_DOM_STRATEGY
Select Proof Status = PROVEN_EXACT_DOM_STRATEGY
Existing Proof Registry Scope Requires Refinement = PARTIAL
Recommended Next Action = A

## Stack
- vue: `3.5.41`
- elementPlus: `2.14.4`
- vite: `8.2.2`
- typescript: `5.9.3`
- vueTsc: `2.2.12`

## Upload Control Principle
- ownershipScope: EntityMediaEditor component root wrapper
- ownedRoot: div.p7-upload-accessible-scope with component-owned ref
- exactNativeTarget: input[type="file"].el-upload__input
- assignmentMechanism: scope.querySelector inside owned root, then set aria-label and owner marker
- lifecycleBehavior: onMounted and onUpdated reapply after Element Plus renders generated file input
- multiInstanceSafety: scoped root query; no page-global first-match query
- p6Result: PASS/VERIFIED in V1.14 repair replay

## P6 Target Contract
- search: `RESOURCES_SEARCH_TEXT_INPUT` targets `input.el-input__inner` selector `#el-id-1730-10` with empty aria/title/label/text in final V1.14 evidence; assessment `P6_TARGET_CONFIRMED`.
- select: `RESOURCES_FILTER_SELECT_INPUT` targets `input.el-select__input` selector `#el-id-1730-11` with empty aria/title/label/text in final V1.14 evidence; assessment `P6_TARGET_CONFIRMED`.

## Proof Matrix
| Control | Declarative Source Mechanic | Declarative Target Effect | Declarative P6 Result | Exact-DOM Source Mechanic | Exact-DOM Target Effect | Exact-DOM P6 Result | Ownership Safe | Multi-Instance Safe | Lifecycle Safe |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RESOURCES_SEARCH_TEXT_INPUT | SearchInput wrapper -> ElInput aria-label | native input received aria-label in isolated fixture | PASS | owned root -> input.el-input__inner -> set aria-label | owned native input receives distinct aria-label/data-proof-owner | PASS | PASS | PASS | PASS |
| RESOURCES_FILTER_SELECT_INPUT | FilterBar owned ElSelect aria-label | internal combobox input received aria-label in isolated fixture | PASS | owned root -> input.el-select__input[role=combobox] -> set aria-label | owned internal input receives distinct aria-label/data-proof-owner | PASS | PASS | PASS | PASS |

## Key DOM Evidence
- Search baseline: selector `#el-id-3730-25`, class `el-input__inner`, aria-label ``, owner ``, P6-equivalent `FAIL`.
- Search declarative: selector `#el-id-3730-27`, class `el-input__inner`, aria-label `Search resources declarative`, owner ``, P6-equivalent `PASS`.
- Search exact A updated: selector `#el-id-3730-28`, class `el-input__inner`, aria-label `Search resources A updated`, owner `search-a`, P6-equivalent `PASS`.
- Search exact B updated: selector `#el-id-3730-29`, class `el-input__inner`, aria-label `Search resources B updated`, owner `search-b`, P6-equivalent `PASS`.
- Select baseline: selector `#el-id-3730-31`, class `el-select__input`, aria-label ``, owner ``, P6-equivalent `FAIL`.
- Select declarative: selector `#el-id-3730-32`, class `el-select__input`, aria-label `Filter resources`, owner ``, P6-equivalent `PASS`.
- Select exact A updated: selector `#el-id-3730-33`, class `el-select__input`, aria-label `Filter resources A updated`, owner `select-a`, P6-equivalent `PASS`.
- Select exact B updated: selector `#el-id-3730-34`, class `el-select__input`, aria-label `Filter resources B updated`, owner `select-b`, P6-equivalent `PASS`.

## Lifecycle Evidence
- Search exact A remount changed native input id from initial to remount and restored the updated aria-label; Search exact B persisted through all snapshots.
- Select exact A remount changed native input id from initial to remount and restored the updated aria-label; Select exact B persisted through open, close, and value change.
- The exact-DOM strategy uses component-owned roots only; strategy source contains no `document.querySelector`, page-global first-match selector, polling loop, sleep, or unbounded observer.

## Declarative Finding
The isolated customer-shaped fixture shows the declarative Search and Select strategies can reach the exact native targets under the installed stack. This does not erase the frozen V1.14 transaction evidence, where those same repair classes were rolled back after exact replay failure. It means later hardening should separate general Element Plus public API capability from a customer-runtime proof requirement and can use the exact-DOM strategy as the robust repair mechanic.

## Recommendation
A. IMPLEMENT_P7_V1_15_SEARCH_SELECT_EXACT_DOM_STRATEGIES. Do not change P6 based on this proof; both targets are legitimate native controls and the exact-DOM strategy satisfies them cleanly.
