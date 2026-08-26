# Canonical Conversion Workflow V1 Standardization Report

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. Purpose of Workflow Standardization V1: convert the prompt-driven conversion process into a formal, machine-readable, phase-based workflow contract.
3. Top-level workflow manifest path: `requirement-workflow/workflow/canonical-conversion-v1.yaml`.
4. Exact 8 phases: P1 Requirement Compilation, P2 Canonical Mapping, P3 Product Planning, P4 Conversion Implementation, P5 Static Validation, P6 Runtime Validation, P7 Auto-Fix / Repair Loop, P8 Human Acceptance.
5. Phase state model: `NOT_STARTED`, `READY`, `IN_PROGRESS`, `PASS`, `FAIL`, `MANUAL_REVIEW_REQUIRED`, `BLOCKED`.
6. Failure severity model: `INFO`, `WARNING`, `BLOCKING`, `HUMAN_REQUIRED`.
7. P1 purpose: normalize what the customer requires without Canonical implementation decisions.
8. P1 inputs/outputs: raw requirements plus optional clarifications/constraints; outputs `customer-requirements.yaml`, assumptions, conflicts, and unresolved notes.
9. P1 schema path: `requirement-workflow/schemas/customer-requirements.schema.yaml`.
10. P2 purpose: map normalized requirements to Canonical modules, capabilities, roles, surfaces, data scope, extensions, and escapes.
11. P2 inputs/outputs: input `customer-requirements.yaml`; outputs `canonical-mapping.yaml`, `role-capability-matrix.yaml`, module selection, domain extension plan, and escape plan.
12. P2 schema path: `requirement-workflow/schemas/canonical-mapping.schema.yaml`.
13. Role-capability schema path: `requirement-workflow/schemas/role-capability-matrix.schema.yaml`.
14. P3 purpose: define product presentation, locale, terminology, UI DNA, navigation, media, demo data, analytics, and role landings.
15. P3 inputs/outputs: inputs P1/P2 artifacts; output `product-plan.yaml`.
16. P3 schema path: `requirement-workflow/schemas/product-plan.schema.yaml`.
17. P4 contract: implement from validated P1-P3 artifacts and Canonical source, producing customer source, implementation report, and `customer-build-spec.yaml`.
18. P5 contract: static validation of schemas, localization, demo media, architecture, role surfaces, conversion evidence, and chart/media requirements.
19. P6 contract: runtime validation of tests, package/build, Docker, health, API smoke, role login matrix, browser surfaces, media render/replacement, persistence, auth/session semantics, mobile QA, and charts.
20. P7 repair model: route failures to the owning phase with `SAFE_AUTO_FIX`, `CONDITIONAL_AUTO_FIX`, or `HUMAN_REQUIRED`.
21. P8 human acceptance model: records `APPROVED`, `APPROVED_WITH_NOTES`, or `REJECTED` with findings, severity, owner phase, and upstream-candidate flag.
22. Customer-build-spec schema: `requirement-workflow/schemas/customer-build-spec.schema.yaml`.
23. Validation-result schema: `requirement-workflow/schemas/validation-result.schema.yaml`.
24. Human-acceptance schema: `requirement-workflow/schemas/human-acceptance.schema.yaml`.
25. Workflow validation tool path: `requirement-workflow/tools/validate_workflow_artifacts.py`.
26. Cross-artifact checks: role references, unmapped requirements, disabled module surfaces, disabled module charts, high-media opportunities, generated image count, and build-spec source references.
27. Phase transition checks: validator rejects invalid transitions such as `P1 -> P3` and reads allowed transitions from the workflow manifest.
28. Repair routing implementation: validator returns owner phases from `repairRouting`, e.g. `DEAD_SURFACE -> [P2, P4]`.
29. Retry policy: maximum automatic repair iterations is 3, then `MANUAL_REVIEW_REQUIRED`.
30. Policy index path: `requirement-workflow/policy-index.yaml`.
31. Phase README paths: `requirement-workflow/phases/01-requirements/README.md` through `requirement-workflow/phases/08-human-acceptance/README.md`.
32. Fixture structure: valid fixture set at `requirement-workflow/fixtures/valid-ski-v1/`; invalid fixture set at `requirement-workflow/fixtures/invalid/`.
33. Ski Resort legacy fixture classification: documented at `requirement-workflow/validation/ski-resort-operations/LEGACY_FIXTURE_CLASSIFICATION.md`.
34. Normalized fixtures created: split Ski V1 `customer-requirements.yaml`, `canonical-mapping.yaml`, `role-capability-matrix.yaml`, `product-plan.yaml`, `customer-build-spec.yaml`, static/runtime validation results, and human acceptance artifact.
35. Valid fixture test result: `python3 requirement-workflow/tools/validate_workflow_artifacts.py --fixture requirement-workflow/fixtures/valid-ski-v1` returned PASS.
36. Invalid fixture test result: `python3 requirement-workflow/tools/validate_workflow_artifacts.py --fixture requirement-workflow/fixtures/invalid` returned controlled FAIL findings.
37. Workflow validator test count/result: 10 Python unit tests passed.
38. Backend tests/count: `mvn test` passed with 26 tests.
39. Backend package: `mvn package` passed.
40. Frontend build: `npm run build` passed.
41. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` passed.
42. Localization scan: PASS with 0 findings; report at `reports/localization-scan.md`.
43. Demo media scan: PASS, accepted asset count 5, hotlinked runtime asset paths 0, generated/synthetic demo images 0.
44. Conversion validator: completed with overall `MANUAL_REVIEW_REQUIRED`; Dead Surface Policy PASS and Executive Charts PASS.
45. Files changed: V1 workflow manifest, seven schemas, policy index, eight phase READMEs, validator tool, tests, valid/invalid fixtures, Ski legacy classification, workflow README/tool README updates, localization scan report, conversion validator report refresh, and this report.
46. Customer projects modified: NO.
47. Golden Master modified: NO.
48. LLM API added: NO.
49. Orchestrator added: NO, except lightweight artifact validation CLI.
50. Remaining workflow limitations: schemas are intentionally lightweight shape contracts; no production orchestrator, model routing, browser agent, or automated media-recognition gate exists yet.
51. Exact recommended next implementation step: build Requirement Compiler V1 to produce `customer-requirements.yaml` from raw customer input and validate it before P2 mapping.
52. Requirement Compiler V1 stability: YES, it can now be built on stable V1 contracts for P1 artifacts, phase transitions, policy indexing, and validation.
