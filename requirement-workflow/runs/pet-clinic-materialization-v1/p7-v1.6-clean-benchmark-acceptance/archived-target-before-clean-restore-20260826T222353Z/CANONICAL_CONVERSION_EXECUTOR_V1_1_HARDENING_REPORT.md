# Canonical Conversion Executor V1.1 Hardening Report

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. Failed P4 acceptance path: `requirement-workflow/runs/pet-clinic-materialization-v1/`.
3. Original P4 dry-run result: executor artifact validation PASS, but acceptance found shallow materialization.
4. Original descriptor-only failure: supporting entity wrote YAML only; domain extension wrote YAML plus placeholder SQL comment.
5. V1.1 purpose: make P4 plan and execute real runtime materialization for approved supporting entities and domain extensions.
6. Executor version: `1.1`.
7. Original `MATERIALIZE_SUPPORTING_ENTITY` behavior: descriptor YAML only.
8. New supporting-entity expansion behavior: DB schema, backend model, repository, service, authorization, API, frontend list/detail/form, selector, media binding, demo seed, tests.
9. Original `MATERIALIZE_DOMAIN_EXTENSION` behavior: descriptor YAML plus placeholder migration.
10. New domain-extension expansion behavior: DB schema, backend model, repository, service, authorization, API, frontend detail/form, parent integration, demo seed, tests.
11. Materialization IR: `materialization-ir.yaml` plus in-memory `materializationIr` on execution plans.
12. Layer derivation: deterministic by concept kind, ownership, visibility, media plan, parent extension relation.
13. Operation registry changes: added concrete `MATERIALIZE_*` and `INTEGRATE_PARENT_EXTENSION` runtime operations.
14. Deterministic generation patterns: conventional SQL, Java, repository, service, authorization, API, Vue fixture surfaces, seed, tests.
15. Bounded codegen architecture: `CodeMaterializationProvider` boundary added for one-operation structured file intents.
16. Codegen provider boundary: provider validates path scope and forbids whole-system free-form generation.
17. Patch/path sandbox: generated runtime paths must resolve inside target project.
18. Logical type mapping: deterministic mappings for `STRING`, `TEXT`, `INTEGER`, `DECIMAL`, `BOOLEAN`, `DATE`, `DATETIME`, `ENUM`, `ENTITY_REF`.
19. Relation mapping: extension uses parent canonical relation and 1:1 uniqueness when approved.
20. Migration generation: executable `create table` SQL with ownership/assignment indexes.
21. Backend model generation: Java domain classes emitted under `backend/src/main/java/customer/domain`.
22. Repository generation: repository interfaces emitted with visible-to-principal access contract.
23. Service/business generation: service layer enforces authorization before writes.
24. Authorization generation: ownership/assigned scope guard classes emitted.
25. API generation: customer API controller classes emitted for generated services.
26. Frontend list/detail/form generation: generated where concept is customer-visible.
27. Selector integration: generated for supporting entity workflow references.
28. Parent-extension integration: generated as `INTEGRATE_PARENT_EXTENSION`.
29. Demo seed generation: generated SQL seed tied to concept table and ownership model.
30. Test generation: generated materialization test class per concept.
31. Invariant test generation: ownership isolation test generated for owned/assigned concepts.
32. Operation dependency model: layer operations depend on prior concept layers.
33. Per-operation validation: generated migration rejects placeholder/TODO SQL; failed dependencies stop later operations.
34. Materialization semantic validator: validates layer presence, ownership, frontend, parent integration, coverage.
35. Descriptor-only detection: `DESCRIPTOR_ONLY_MATERIALIZATION_PLAN`.
36. Placeholder migration detection: `PLACEHOLDER_MIGRATION`.
37. Unused runtime artifact detection: `RUNTIME_INTEGRATION_MISSING`.
38. Missing frontend detection: `REQUIRED_FRONTEND_SURFACE_MISSING`.
39. Missing ownership detection: `OWNERSHIP_ENFORCEMENT_MISSING`.
40. `supportingEntityMaterializationCoverage`: added.
41. `domainExtensionMaterializationCoverage`: added.
42. `descriptorOnlyRuntimeConceptCount`: added.
43. `materializationLevel`: added with `TRUE_MATERIALIZER`, `PARTIAL_MATERIALIZER`, `EXECUTION_FRAMEWORK_ONLY`.
44. P4 PASS gate changes: real PASS requires `TRUE_MATERIALIZER` and descriptor-only count 0.
45. Repair limits: dependency failure stops dependent operations; bounded repair hooks remain provider-scoped.
46. Source safety: existing output/source protection preserved, plus codegen path scope validation.
47. Dry-run materiality gate: dry-run fails if runtime concepts are descriptor-only.
48. New unit test count: 40 new executor V1.1 tests.
49. Total Python tests: 213 passed.
50. Supporting entity fixture result: PASS.
51. Domain extension fixture result: PASS.
52. Ownership fixture result: PASS.
53. Reference ownership fixture result: PASS.
54. Descriptor-only failure fixture result: PASS.
55. Placeholder migration fixture result: PASS.
56. Missing frontend fixture result: PASS.
57. Generated backend compile result: PASS via `javac` on fixture generated Java.
58. Generated frontend build result: PASS via generated fixture `npm run build`.
59. Generated migration execution result: PASS syntax/materiality gate, executable `create table` SQL generated.
60. P1 regression: compiler suite PASS.
61. P2 V1.1 regression: mapper suite PASS.
62. P3 V1.1 regression: planner suite PASS.
63. Delivery policy regression: workflow/delivery tests PASS.
64. Canonical backend tests/count: `mvn test` PASS, 26 tests.
65. Canonical backend package: `mvn package` PASS.
66. Canonical frontend build: `npm run build` PASS.
67. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` PASS.
68. Localization scan: PASS, 0 findings.
69. Demo media scan: PASS, generated/synthetic images 0.
70. Conversion validator: ran successfully; existing overall `MANUAL_REVIEW_REQUIRED` warning profile remains.
71. Live model smoke: NOT_RUN, `OPENAI_API_KEY` not set.
72. Pet-clinic P1 reused unchanged: YES.
73. Pet-clinic P2 V1.1 reused unchanged: YES.
74. Pet-clinic P3 V1.1 reused unchanged: YES.
75. Pet-clinic P4 V1.1 dry-run status: PASS.
76. Pet-clinic planned supporting entity count: 12.
77. Pet-clinic concrete supporting entity runtime operation count: 156.
78. Pet-clinic planned domain extension count: 1.
79. Pet-clinic concrete domain extension runtime operation count: 11.
80. Pet-clinic ownership operations planned: 13.
81. Pet-clinic API operations planned: 13.
82. Pet-clinic frontend operations planned: 50.
83. Pet-clinic migrations planned: 13 DB schema operations and 13 seed migrations.
84. Pet-clinic seed operations planned: 13.
85. Pet-clinic tests planned: 13.
86. Pet-clinic `supportingEntityMaterializationCoverage` planned: 1.0.
87. Pet-clinic `domainExtensionMaterializationCoverage` planned: 1.0.
88. Pet-clinic `descriptorOnlyRuntimeConceptCount`: 0.
89. Pet-clinic `materializationLevel` dry-run projection: `TRUE_MATERIALIZER`.
90. Whether the same real P4 acceptance can now resume: YES, from dry-run artifacts in `p4-v1.1-dry-run`.
91. Customer app generated during hardening: NO.
92. Previous customer projects modified: NO.
93. Golden Master modified: NO.
94. P5/P6/P7 implemented: NO.
95. Orchestrator implemented: NO.
96. Exact files changed: executor implementation/providers/tests/README, execution result schema, workflow validator, pet-clinic P4 V1.1 dry-run artifacts, scan reports, this report.
97. Remaining P4 limitations: deterministic runtime code is conventional scaffold/integration code; richer domain behavior may still require bounded Codex/model operations per layer.
98. What still requires bounded Codex/model intelligence: complex business rules, nuanced parent form integration, and production-grade UI composition beyond deterministic patterns.
99. What is now deterministic: IR derivation, operation expansion, migrations, Java model/repository/service/auth/API skeletons, frontend fixture surfaces, selectors, seeds, tests, materialization gates.
100. Recommended next step: resume P4 real materialization acceptance using the V1.1 executor and the existing pet-clinic P1/P2/P3 artifacts.
