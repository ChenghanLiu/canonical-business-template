# Canonical Conversion Executor V1.2 Materialization Integrity Report

## Root Cause

1. The 12 pet-clinic supporting entities collapsed to `Pet` because V1.1 used the display label `宠物` as the main technical-name key and did not include stable concept identity in the runtime namespace.
2. Path overwrites were not detected because V1.1 planned targets independently and had no target path ownership registry.
3. Flyway versions duplicated because schema and seed operations used fixed `V900` and `V901` filenames.
4. Generated Vue failed because the generic component template emitted fixed literal mode comparisons such as `'detail' === 'form'`.
5. Fake tests counted because V1.1 generated `*Test.java` files without requiring JUnit `@Test` discovery or assertions.
6. Real execution selected/reached fixture media behavior because the media provider contract did not distinguish REAL from FIXTURE execution modes.
7. `materializationLevel` incorrectly remained `TRUE_MATERIALIZER` because V1.1 derived it from planned/successful operations rather than artifact evidence and execution completion.

## Implementation

8. Added explicit concept identity fields: `conceptId`, `sourceRequirementId`, `sourceMappingId`, `conceptKind`, `displayName`, `technicalName`, and `runtimeNamespace`.
9. Added deterministic unique technical naming. Duplicate display labels are disambiguated with stable concept-id suffixes before operation expansion.
10. Added collision registries for technical names and target paths.
11. Added target path registry entries with `operationId`, `conceptId`, `artifactKind`, `writeMode`, and expected producer.
12. Added centralized migration allocator that inspects existing migrations and assigns unique versions.
13. Added frontend static validation that rejects impossible generated Vue branches.
14. Added backend Java static validation for generated classes/interfaces.
15. Added generated-test contract requiring JUnit `@Test` and meaningful assertions.
16. Added materialization evidence model and evidence-aware metrics.
17. Added REAL/FIXTURE media provider contract and actual media-file validation.
18. Hardened `materializationLevel`: failed real execution cannot report `TRUE_MATERIALIZER`; dry-run uses `projectedMaterializationLevel`.

## Metrics

19. `uniqueRuntimeConceptCount`: 13 in pet-clinic V1.2 dry-run.
20. `technicalNameCollisionCount`: 0.
21. `writeCollisionCount`: 0.
22. `migrationVersionCollisionCount`: 0.
23. `runtimeFilesPlanned`: 166.
24. `runtimeFilesWritten`: 0 in dry-run.
25. `uniqueRuntimeFilesWritten`: 0 in dry-run.
26. `runtimeFilesValidated`: 0 in dry-run.
27. `testFilesCreated`: 13 planned.
28. `generatedTestCasesDiscovered`: 0 in dry-run.
29. `generatedTestCasesExecuted`: 0 in dry-run.
30. `generatedTestCasesPassed`: 0 in dry-run.

## Pet Clinic Dry-Run

31. P1 reused: YES.
32. P2 V1.1 reused: YES.
33. P3 V1.1 reused: YES.
34. P4 version: 1.2.
35. Planned operations: 194.
36. Supporting concepts: 12.
37. Unique supporting technical names: 12.
38. Supporting technical-name collisions: 0.
39. Planned runtime paths: 154 supporting/domain backend+frontend paths; 166 total runtime/config paths.
40. Runtime path collisions: 0.
41. Planned migrations: 26.
42. Unique migration versions: 26.
43. Duplicate migration versions: 0.
44. Media provider mode: REAL.
45. Validation gates planned: `STATIC_ARTIFACT_VALIDATION`, `GENERATED_TEST_DISCOVERY`, `BACKEND_COMPILE`, `FRONTEND_BUILD`, `MEDIA_VALIDATION`.
46. Descriptor-only runtime concept count: 0.
47. Projected materialization level: `TRUE_MATERIALIZER`.

Supporting entity names:

| conceptId | displayName | technicalName |
| --- | --- | --- |
| SUP-REQ-FUNC-001 | 宠物 | Pet |
| SUP-REQ-FUNC-002 | 宠物 | PetSupReqFunc002 |
| SUP-REQ-FUNC-003 | 宠物 | PetSupReqFunc003 |
| SUP-REQ-FUNC-004 | 宠物 | PetSupReqFunc004 |
| SUP-REQ-FUNC-005 | 宠物 | PetSupReqFunc005 |
| SUP-REQ-FUNC-006 | 宠物 | PetSupReqFunc006 |
| SUP-REQ-FUNC-007 | 宠物 | PetSupReqFunc007 |
| SUP-REQ-FUNC-008 | 宠物 | PetSupReqFunc008 |
| SUP-REQ-FUNC-009 | 宠物 | PetSupReqFunc009 |
| SUP-REQ-FUNC-010 | 宠物 | PetSupReqFunc010 |
| SUP-REQ-FUNC-012 | 宠物 | PetSupReqFunc012 |
| SUP-REQ-FUNC-014 | 宠物 | PetSupReqFunc014 |

## Validation

48. Python tests: 226 passed.
49. V1.2-specific tests: 13 new tests passed.
50. Canonical backend tests: `mvn test` PASS, 26 tests.
51. Canonical backend package: `mvn package` PASS.
52. Canonical frontend build: `npm run build` PASS.
53. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` PASS.
54. Localization scan: PASS, 0 findings.
55. Demo media scan: PASS, 5 assets, 0 hotlinks, generated/synthetic count 0.
56. Conversion validator: `MANUAL_REVIEW_REQUIRED`; existing warning profile remains.
57. Workflow validator: PASS for `p4-v1.2-dry-run`.

## Required Lines

P4 Version = 1.2

Pet Clinic Real Execution Performed = NO

Technical Name Collision Count = 0

Write Collision Count = 0

Migration Version Collision Count = 0

Generated/Synthetic Demo Images: 0

Giant bespoke implementation prompt fallback count = 0

MANUAL_BYPASS = 0

## Attempt 5 Readiness

V1.2 is ready for a separate Attempt 5 real materialization acceptance. This report does not claim real pet-clinic materialization success; it only proves the V1.2 framework dry-run and regression hardening gates.
