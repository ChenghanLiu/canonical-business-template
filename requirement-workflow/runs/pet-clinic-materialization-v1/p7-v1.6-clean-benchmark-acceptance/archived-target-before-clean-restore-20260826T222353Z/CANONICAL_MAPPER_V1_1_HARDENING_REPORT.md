# Canonical Mapper V1.1 Hardening Report

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`
2. Original failed acceptance path: `requirement-workflow/runs/pet-clinic-materialization-v1/`
3. Original P2 failure summary: P2 failed with `MODULE_MAPPING_CONFLICT`; `MEDIA` was disabled while media requirements and capabilities referenced `MEDIA`, roles collapsed to generic personas, and 3 blocking escapes were emitted.
4. V1.1 purpose: regression-driven P2 consistency hardening before P3/P4 resumes.
5. Mapper version: `1.1`
6. Module conflict root cause: module selection was generated independently from active mappings and noisy explicit exclusions.
7. Module selection architecture before: mapping artifacts and module-selection could contradict each other.
8. Module selection architecture after: mappings + allowed role capabilities + dependency closure + explicit exclusions are reconciled before validation.
9. Mapping IR changes: normalized split-artifact reconciliation now acts as the P2 IR boundary.
10. Module reconciliation pass: implemented in `reconcile_artifacts`.
11. Required-module closure: enabled mapped modules plus dependencies.
12. Explicit exclusion handling: source-policy exclusions such as no AI-generated images no longer disable `MEDIA`; true conflicts produce human review.
13. Safe auto-repair rules: accidental mapped-but-disabled modules are enabled when no true exclusion exists.
14. Human-required module conflicts: true explicit exclusion plus required mapping returns `EXPLICIT_EXCLUSION_CONFLICT`.
15. Role preservation root cause: P1 could retain explicit role declarations in text while normalized actors were generic.
16. Role traceability changes: P2 roles now include `p1RoleId`, `displayName`, and traceability.
17. Explicit role coverage: `explicitRoleCoverage` metric added.
18. Role merge policy: missing explicit roles fail coverage unless there is an explicit decision path.
19. Role split policy: no automatic split without traceability.
20. Negative capability preservation: deny capabilities remain first-class role-capability rows.
21. Admin persona hardening: tests assert ADMIN does not inherit self-service business execution.
22. Self-service vs assisted-operation distinction: capability/action logic now preserves role intent and scopes more explicitly.
23. Data scope hardening: `OWN`, `ASSIGNED`, `ALL`, `PUBLIC`, `SCOPED` remain validated.
24. Escape overuse root cause: shallow module-name matching treated customer domain records/entities as unsupported lifecycles.
25. Extension-before-escape rule: typed result/detail records map to `DOMAIN_EXTENSION` before escape.
26. Supporting-entity concept: `CUSTOMER_SUPPORTING_ENTITY` added.
27. Supporting-entity schema: `domain-extension-plan.yaml` now supports `supportingEntities`.
28. Supporting entity vs domain extension: independent referenced entities are supporting entities; typed fields on Canonical lifecycle are extensions.
29. Escape quality gate: escapes must include extension/supporting-entity insufficiency rationale.
30. Escape recheck pass: metrics track rechecked and downgraded escapes.
31. Module semantic matching: prompt and heuristic emphasize lifecycle semantics over noun equality.
32. Module capability index path: `requirement-workflow/knowledge/canonical-module-capabilities.yaml`
33. P2 internal execution order: model/heuristic output -> normalized/reconciled artifacts -> validation -> result.
34. Cross-artifact validator changes: disabled mapped modules, role coverage, supporting entity parents, and escape rationale hardened.
35. Mapping-result changes: V1.1 metrics added.
36. explicitRoleCoverage metric: present.
37. moduleMappingConflictCount metric: present.
38. supportingEntityCount metric: present.
39. Escape recheck metrics: present.
40. PASS gate changes: PASS requires schema valid, full coverage, explicitRoleCoverage `1.0`, moduleMappingConflictCount `0`, no blocking escape, no disabled active mapping.
41. Safe semantic repair limit: bounded by existing mapper repair loop; deterministic reconciliation happens once per model output.
42. Human review boundary: true exclusion conflicts and genuine escapes remain non-PASS.
43. New unit test count: 26 added, mapper suite now 56 tests.
44. Total Python test count: 143 passed.
45. Mapped-module-disabled test: passed.
46. Role-preservation test: passed.
47. Supporting-entity test: passed.
48. Genuine-escape test: passed.
49. Pet-clinic fixture test: passed using existing P1 artifact.
50. Original pet-clinic P1 reused unchanged?: yes.
51. Pet-clinic rerun P2 status: `PASS`
52. Pet-clinic explicit roles count: `4`
53. Pet-clinic explicitRoleCoverage: `1.0`
54. Pet-clinic enabled modules: `CATALOG`, `CATEGORY`, `DASHBOARD`, `IDENTITY`, `MEDIA`, `NOTIFICATION_IN_APP`, `RESERVATION`
55. Pet-clinic MEDIA status: `ENABLED`
56. Pet-clinic moduleMappingConflictCount: `0`
57. Pet-clinic DIRECT_REUSE count: `18`
58. Pet-clinic CONFIGURATION_RELABEL count: `0`
59. Pet-clinic DOMAIN_EXTENSION count: `1`
60. Pet-clinic supporting entity count: `12`
61. Pet-clinic escape count: `0`
62. Pet-clinic blocking escape count: `0`
63. Pet-clinic Admin persona result: preserved as separate `ADMIN`, with 9 deny capabilities preserved overall.
64. Pet-clinic negative capability result: preserved.
65. Pet-clinic data-scope result: scopes validate.
66. Whether P2 now allows P3: yes, `nextPhaseAllowed: P3`
67. If not, exact remaining blocker: none.
68. P1 compiler regression: passed, 20 tests.
69. P3 planner regression: passed, 20 tests.
70. P4 executor regression: passed as part of 47 workflow/delivery/executor tests.
71. Delivery policy regression: passed as part of 47 workflow/delivery/executor tests.
72. Workflow validator result: PASS, including pet-clinic P2 V1.1 directory.
73. Backend tests/count: `mvn test` passed, 26 backend tests.
74. Backend package: `mvn package` passed.
75. Frontend build: `npm run build` passed.
76. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` passed.
77. Localization scan: PASS, 0 findings.
78. Demo media scan: PASS, 5 assets, 0 hotlinks, 0 generated/synthetic images.
79. Conversion validator: command passed; overall remains `MANUAL_REVIEW_REQUIRED` with existing warnings.
80. Live LLM smoke: `NOT_RUN`, `OPENAI_API_KEY` not set.
81. Exact files changed: mapper code/tests/docs/prompt, P2 schemas, workflow validator, workflow manifest, module capability index, compact fixture role traceability, pet-clinic P2 V1.1 run artifacts, validation reports.
82. Customer projects modified: NO.
83. Golden Master modified: NO.
84. P3 product behavior changed beyond compatibility: NO.
85. P4 implementation changed: NO.
86. Pet-clinic customer project generated: NO.
87. Remaining Mapper limitations: heuristic role/action extraction is improved but still coarse for deeply nested natural-language role permissions; live model outputs still require post-validation repair rather than trust.
88. Whether same P4 Real Materialization Acceptance should now resume at P3: yes, resume from the existing P1 and new P2 V1.1 PASS artifacts.
89. Recommended next step: rerun P3 then P4 dry-run/real execution for the pet-clinic acceptance without manual implementation fallback.
