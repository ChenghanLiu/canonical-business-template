# Canonical Product Planner V1.1 Hardening Report

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. Real failed acceptance path: `requirement-workflow/runs/pet-clinic-materialization-v1/`.
3. Original P3 failure summary: P3 returned PASS while losing P2 supporting entities/extensions, mislanding worker/operator roles, leaking `User`/`商品`, planning generic media, and using unrelated catalog analytics.
4. V1.1 purpose: preserve approved P1/P2 semantics while adding P3 presentation decisions.
5. Planner version: `1.1`.
6. Supporting entity loss root cause: product plan/build spec were generated independently from presentation fields and did not carry P2 `supportingEntities`.
7. Supporting entity preservation architecture: freeze P2 semantic inventory, reconcile model output, and write `supportingEntities` to product plan and build spec.
8. `supportingEntityPreservationCoverage`: metric added.
9. Domain extension loss root cause: build spec treated P2 domain extensions as optional upstream detail.
10. Domain extension preservation architecture: P2 `extensions` are preserved in both artifacts.
11. `domainExtensionPreservationCoverage`: metric added.
12. Role landing root cause: previous planner over-trusted generic persona/authenticated-user defaults.
13. Role semantic categorization: derives `CUSTOMER_SELF_SERVICE`, `WORKER_ASSIGNED_EXECUTION`, `OPERATIONS_STAFF`, and `MANAGEMENT`.
14. Account Center rule: only self-service customer/owner roles use `ACCOUNT_CENTER`.
15. Worker landing behavior: assigned/professional execution roles use `PERSONAL_WORKSPACE`.
16. Operator landing behavior: queue/coordination/front-desk roles use `OPERATIONAL`.
17. Management landing behavior: admin/all-scope management roles use `EXECUTIVE`.
18. `roleLandingSemanticConsistency`: implemented via `roleLandingSemanticConflictCount`.
19. Explicit role preservation: build spec roles retain id, `p1RoleId`, display name, data scope, landing, capability ids, and negative capability ids.
20. Terminology root cause: module defaults were emitted even when unrelated to the customer domain.
21. Terminology source precedence: P1 explicit terms, P1 entities/workflows, P2 concepts, then neutral maintained fallback.
22. Fixture contamination handling: unrelated domain nouns such as `商品` are rejected unless traceable.
23. `terminologyDomainConsistency`: implemented via `terminologyDomainConflictCount`.
24. Media planning root cause: generic entities such as `User` were accepted as media subjects.
25. Media semantic specificity: required opportunities must have non-generic semantic subjects.
26. Media opportunity traceability: derived from P1/P2 entities, supporting entities, extensions, UI/auth needs.
27. Auth media planning: split-media auth is tied to customer-domain context.
28. Entity media planning: domain/supporting entities drive cover/profile opportunities.
29. Analytics grounding: charts are produced from mapped P1/P2 business sources.
30. `analyticsDomainConsistency`: implemented via `analyticsDomainConflictCount`.
31. Build-spec architecture before: presentation-focused handoff with limited P2 semantic context.
32. Build-spec architecture after: consolidated P1/P2/P3 executable summary.
33. Supporting entities in build spec: added.
34. Extensions in build spec: added.
35. Role runtime intent in build spec: added.
36. Source artifact references: include P1, mapping, role matrix, module selection, extension plan, escape plan, and product plan.
37. Build-spec lossiness check: deterministic P2-to-P3 comparison added.
38. `buildSpecLossCount`: metric added.
39. P3 PASS gate changes: PASS requires preservation coverage 1.0 and conflict/loss counts 0.
40. Safe auto-repair changes: model/fixture output is reconciled deterministically before validation.
41. Human review boundary: reserved for genuine ambiguity, not obvious semantic preservation bugs.
42. Planning-result schema changes: V1.1 metrics are required top-level fields.
43. P4 compatibility changes: no P4 executor redesign; one executor test isolation fix prevents cached fixture mutation.
44. New test count: 30 new Product Planner V1.1 tests, planner suite now 50 tests.
45. Total Python tests: 173 passed.
46. Supporting entity fixture result: PASS.
47. Extension fixture result: PASS.
48. Worker landing fixture result: PASS.
49. Operator landing fixture result: PASS.
50. Admin landing fixture result: PASS.
51. Terminology fixture result: PASS.
52. Media fixture result: PASS.
53. Analytics fixture result: PASS.
54. Lossiness fixture result: PASS.
55. Pet-clinic P1 reused unchanged: YES, `p1/customer-requirements.yaml`.
56. Pet-clinic P2 V1.1 reused unchanged: YES, `p2-v1.1/*`.
57. Pet-clinic P3 V1.1 rerun status: PASS.
58. Pet-clinic nextPhaseAllowed: P4.
59. Pet-clinic role count: 4.
60. Pet-clinic `explicitRolePreservationCoverage`: 1.0.
61. Pet-clinic `supportingEntityPreservationCoverage`: 1.0.
62. Pet-clinic `domainExtensionPreservationCoverage`: 1.0.
63. Pet-clinic `roleLandingSemanticConflictCount`: 0.
64. Pet-clinic `terminologyDomainConflictCount`: 0.
65. Pet-clinic `mediaSemanticSpecificityIssueCount`: 0.
66. Pet-clinic `analyticsDomainConflictCount`: 0.
67. Pet-clinic `buildSpecLossCount`: 0.
68. Pet-clinic owner landing: `ACCOUNT_CENTER` / `CUSTOMER_SELF_SERVICE`.
69. Pet-clinic veterinarian landing: `PERSONAL_WORKSPACE` / `WORKER_ASSIGNED_EXECUTION`.
70. Pet-clinic reception landing: `OPERATIONAL` / `OPERATIONS_STAFF`.
71. Pet-clinic admin landing: `EXECUTIVE` / `MANAGEMENT`.
72. Pet-clinic terminology summary: includes `宠物`, `兽医`, `预约`, `就诊记录`, `前台`, `管理员`, `反馈`, `公告`, `通知`; no `商品` or `User` leak.
73. Pet-clinic media plan summary: auth/veterinary clinic context plus pet/veterinarian/appointment/clinical-record subjects.
74. Pet-clinic analytics plan summary: reservation appointment trend and status distribution.
75. Pet-clinic supporting entities in build spec: 12.
76. Pet-clinic domain extensions in build spec: 1.
77. Whether P3 now genuinely preserves P2 semantics: YES.
78. Whether same P4 acceptance can resume: YES, from `p3-v1.1`.
79. P1 regression: 20 compiler tests passed.
80. P2 V1.1 regression: 56 mapper tests passed.
81. P4 executor regression: 19 executor tests passed.
82. Delivery policy regression: included in 28 workflow/delivery tests passed.
83. Workflow validator result: P3 V1.1 artifact validation PASS, next allowable phase P4.
84. Backend tests/count: `mvn test` in `backend/` passed, 26 tests.
85. Backend package: `mvn package` in `backend/` passed.
86. Frontend build: `npm run build` in `frontend/` passed.
87. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` in `frontend/` passed.
88. Localization scan: PASS, 0 findings.
89. Demo media scan: PASS, generated/synthetic images 0.
90. Conversion validator: ran; overall `MANUAL_REVIEW_REQUIRED` with existing warning categories.
91. Live LLM smoke: NOT_RUN, `OPENAI_API_KEY` not set.
92. Exact files changed: planner models/CLI/validator/tests/README/prompt; P3 schemas; workflow validator; valid ski build-spec fixture; executor test isolation; pet-clinic `p3-v1.1` artifacts; scan reports.
93. Customer projects modified: NO.
94. Golden Master modified: NO.
95. P4 customer materialization performed: NO.
96. P5/P6/P7 implemented: NO.
97. Orchestrator implemented: NO.
98. Remaining Product Planner limitations: semantic role and terminology inference remains deterministic heuristic logic, not full NLP.
99. Exact remaining pet-clinic blocker if any: none for P3 V1.1; P4 has not been rerun in this pass by scope.
100. Recommended next step: resume P4 real materialization acceptance using `requirement-workflow/runs/pet-clinic-materialization-v1/p3-v1.1/`.
