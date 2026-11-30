# Evidence Routing Limitation Inventory

Task: CONSOLIDATE_EVIDENCE_ROUTING_AND_PROVE_RESTORE_RUNTIME_ISOLATION
Inventory completed before production edits on 2026-09-07.

Historical authority: requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z/execution/initial-acceptance/revalidation/stage3/raw-adapter-evidence.json. Detailed payload/source references remain in requirement-workflow/runs/binding-restore-hardening-20260907/blocked-case-forensics.json. These inputs are read-only.

## Exact Five Limitations

| Obligation | Producer | Consumer | Evidence / required capability | Current path and exact failure | Ownership / scope / issue type |
| --- | --- | --- | --- | --- | --- |
| ACC-028 / REQ-028 | Owned initialization boundary, bootstrap callback, real API reads | Fresh-initialization seed assertions | Validated bootstrap observation tied to runtime identity and initialization boundary | API callback observes an already-mutated database; throws that no reset/bootstrap capability is supplied. A later query cannot establish the original fresh baseline. | ACCEPTANCE_BINDING at consumer; missing producer/dependency authority; shared lifecycle/API; capability declaration and timing/data availability |
| ACC-030 / REQ-030 | Owned reset/restart controls, customer bootstrap script, source document reader | Repeatable bootstrap, restart persistence, reset documentation assertions | Completed lifecycle receipts plus document bytes/hash, with explicit dependency on the operation | API callback can modify a course and query it but cannot discover host lifecycle/document capabilities uniformly; explicitly blocks repeated fresh deployment and README evidence. | ACCEPTANCE_BINDING; shared lifecycle/API/document; capability declaration |
| ACC-031 / REQ-031 | Read-only host source reader against current customer snapshot | Setup/credentials/start/stop documentation assertion | Bounded customer-local document bytes with authoritative path and SHA-256 | Callback looks for served README/host document-read interface; neither is exposed. No frozen requirement requires a new README HTTP endpoint. | ACCEPTANCE_BINDING; shared source evidence; capability declaration, not missing business API |
| ACC-032 / REQ-032 | Real Playwright viewport/navigation/capture; existing objective visual evaluator | Responsive geometry and Chinese UI behavior assertions | Served-page measurements/screenshots at a declared viewport after navigation | Frozen API callback lacks viewport control/evaluator evidence; desktop inspection is not mobile proof. Semantic fallback routed all requirements to API; no dedicated Stage 4/5 receipt is available. | ACCEPTANCE_BINDING with upstream routing limitation; browser/shared; capability declaration and producer availability |
| ACC-033 / REQ-033 | Existing asset manifest/hash/source/served-asset verifiers | Asset provenance/localization/fallback assertions | Validated local asset receipt tied to current workspace and runtime; NOT_PRESENT remains NOT_PRESENT | Served icon text and app.js alone cannot prove provenance/hash or absence of prohibited imagery. Callback explicitly requires host source/asset evidence. | ACCEPTANCE_BINDING; shared source/browser; capability declaration and data authority |

## Common Missing Mechanism

No uniform frozen declaration connects a consumer's evidence need to a host-owned producer, its identity, ready/dependency state, and validated provenance. Each callback therefore improvises discovery or throws its own unsupported-capability message. The existing persistent artifact registry is not the right place for individual runtime observations.

Design boundary: one small runtime evidence resolver, frozen technical producer declarations, host-owned observations, declared alternatives, and primary/cascade failure IDs. Producer acquisition remains in existing HTTP, lifecycle, source, browser, and asset boundaries. No business rule interpreter, inferred endpoint, label alias, domain-specific table, or semantic-fallback modification.

A validated evidence handle proves an observation occurred, not that business acceptance passed. Missing initialization, absent assets, or absent Stage 5 execution cannot be manufactured into PASS. Existing frozen business assertions and native Stage 3/4/5 validation remain authoritative.
