# CANONICAL MAPPER V1 REPORT

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. P2 purpose: map P1 customer intent to Canonical module ownership, reuse strategy, roles, capabilities, data scope, workflow/status mapping, extension plans, and escape decisions.
3. Mapper path: `requirement-workflow/mapper/canonical_mapper.py`.
4. Version: Canonical Mapper V1, workflow version 1.
5. Input contract: P1 `customer-requirements.yaml`.
6. P1 status requirement: automatic P2 requires P1 `PASS`; non-PASS input is refused and writes review questions.
7. Output directory structure: caller-provided P2 directory, normally `requirement-workflow/runs/<run-id>/p2/`.
8. Canonical-mapping artifact: `canonical-mapping.yaml`.
9. Role-capability artifact: `role-capability-matrix.yaml`.
10. Module-selection artifact: `module-selection.yaml`.
11. Domain-extension artifact: `domain-extension-plan.yaml`.
12. Escape-plan artifact: `canonical-escape-plan.yaml`.
13. Mapping-result artifact: `mapping-result.yaml`.
14. Mapping-review artifact: optional `mapping-review-questions.md` for blocked/manual P2 decisions.
15. Model-client reuse: P2 mirrors the P1 model-client boundary pattern with fixture, deterministic offline, and OpenAI-compatible live clients.
16. Live provider/config: live mode uses `OPENAI_API_KEY`, optional `OPENAI_BASE_URL`, and `CANONICAL_MAPPER_MODEL`; no secrets are committed.
17. Fixture mode: `FakeMappingModelClient` consumes deterministic YAML/JSON responses.
18. Mapper prompt path: `requirement-workflow/mapper/prompts/canonical-mapper-system.md`.
19. P2 policy loading: loads Canonical business model, mapping policy, framework limits, role/feature policies, P2 schemas, and module manifests only.
20. `DIRECT_REUSE` behavior: used when Canonical runtime already owns the capability/lifecycle.
21. `CONFIGURATION_RELABEL` behavior: used when behavior fits and only customer terminology/configuration differs.
22. `DOMAIN_EXTENSION` behavior: used for typed customer data under Canonical lifecycle/authorization ownership.
23. `CANONICAL_ESCAPE_REQUIRED` behavior: used for requirements outside safe Canonical V1 capability, with explicit escape plan.
24. Mapping coverage: mapper computes required requirement coverage and fails on unmapped required IDs.
25. Fit classification: mapper emits `HIGH_FIT`, `MEDIUM_FIT`, or `LOW_FIT` from reuse distribution, extensions, escapes, and conflicts.
26. Module selection behavior: every real Canonical module is explicitly classified as `ENABLED`, `DISABLED`, or `NOT_APPLICABLE`.
27. Dependency validation: mapper enables dependency closure from real module manifests; validator checks module references.
28. Disabled module behavior: disabled module usage in mappings or role capabilities is a blocking conflict.
29. Role capability behavior: role rows include polarity, scope, owner module, operation intent, surface intent, route policy, actions, and traceability.
30. Negative capability behavior: P1 negative capabilities are emitted as explicit `DENY` rows with no surfaces.
31. Admin persona behavior: ADMIN is not automatically granted self-service or worker capabilities.
32. Data-scope behavior: common scopes normalize to `OWN`, `ASSIGNED`, `ALL`, `PUBLIC`, or `SCOPED`.
33. No Capability -> No Surface representation: denied capabilities have empty `surfaceIntent`, `visibleSurfaces`, routes, actions, and API operations.
34. Workflow mapping: workflows map to Canonical module/action intent without creating a workflow engine.
35. Status mapping: customer states are mapped to Canonical lifecycle names where safe, such as completed to `COMPLETED`.
36. Invariant ownership: P1 invariants are assigned Canonical module ownership for later implementation.
37. Domain extension discipline: extensions declare parent module/entity, relationship style, lifecycle owner, required concepts, and why relabel/config is insufficient.
38. Escape handling: blocking escapes produce `MANUAL_REVIEW_REQUIRED`, block P3, and write review questions.
39. Cross-artifact validation: mapper and workflow validator check coverage, module references, disabled modules, role grant/deny conflicts, extension parents, and escape references.
40. P3 leak detection: validator blocks P2 output containing terms such as `WARM_MARKETPLACE`, `VISUAL_GRID`, or `SPLIT_MEDIA`.
41. P4 leak detection: validator blocks implementation leakage such as Java filenames, Vue components, JPA queries, or SQL/Docker implementation details.
42. Schema repair: fixture client supports bounded schema repair; test fixture repaired after one attempt.
43. Semantic repair: one controlled repair attempt is allowed for structural omissions such as unmapped requirements or incomplete module selection.
44. Retry limits: schema repairs max 2; semantic repair max 1.
45. Human mapping-review flow: `mapping-decisions.yaml` is supported with `--decisions`; blocked runs emit `mapping-review-questions.md`.
46. Deterministic/stable mapping IDs: heuristic IDs derive from requirement IDs and are stable across runs.
47. Reuse metrics: `mapping-result.yaml` reports direct reuse, relabel, extension, escape, blocking escape, and conflict counts.
48. Ski Resort fixture result: mapper PASS with coverage 5/5, `MEDIUM_FIT`, and workflow validator PASS when supplied a PASS P1 result.
49. Grocery-style fixture result: mapper PASS with coverage 6/6, `HIGH_FIT`, and workflow validator PASS.
50. Escape fixture result: mapper `MANUAL_REVIEW_REQUIRED`, coverage 1/1, one blocking escape, P3 blocked.
51. Mapper test count/result: 30 mapper tests passed.
52. Live LLM smoke result: `NOT_RUN`; `OPENAI_API_KEY` was not set.
53. Workflow validator result: manifest validation PASS, P2 output validation PASS, and repair routes for P3/P4 leakage return P2.
54. P1 compiler regression: included in combined Python suite and passed.
55. Delivery policy regression: included in combined Python suite and passed; P2 run artifacts under `requirement-workflow/runs/.../p2` are excluded from customer delivery by default.
56. Backend tests/count: `mvn test` in `backend` passed with 26 tests.
57. Backend package: `mvn package` in `backend` passed.
58. Frontend build: `npm run build` in `frontend` passed.
59. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` in `frontend` passed.
60. Localization scan: `python3 requirement-workflow/tools/localization_scan.py . --output reports/localization-scan.md` passed with 0 findings.
61. Demo media scan: `python3 requirement-workflow/tools/demo_media_scan.py --root .` passed with 5 accepted assets and 0 hotlinked/generated runtime assets.
62. Exact files changed: mapper package under `requirement-workflow/mapper/`; P2 schemas under `requirement-workflow/schemas/`; `requirement-workflow/workflow/canonical-conversion-v1.yaml`; `requirement-workflow/tools/validate_workflow_artifacts.py`; `requirement-workflow/README.md`; `requirement-workflow/tools/README.md`; `requirement-workflow/phases/02-mapping/README.md`; `requirement-workflow/policy-index.yaml`; delivery fixture/test updates; P1 compiler test import isolation; refreshed localization and conversion-validator reports; this report.
63. Customer projects modified: NO.
64. Golden Master modified: NO.
65. Product Planner implemented: NO.
66. Customer code generated: NO.
67. Orchestrator implemented: NO.
68. Remaining Mapper limitations: deterministic heuristic mode is conservative; live quality depends on model output and review; generated P1 should prefer structured dict entries over legacy string shorthand.
69. P3 Product Planner V1 can now consume P2 output reliably when `mapping-result.yaml` is `PASS`.
70. Recommended next step: implement P3 Product Planner V1 against the P1/P2 artifact contract without changing mapper responsibilities.
