# CANONICAL DELIVERY ARTIFACT POLICY V1 REPORT

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. Purpose: define and enforce a customer delivery boundary so generated systems can be packaged without shipping internal workflow, validation, mapping, or repair artifacts.
3. Artifact classification vocabulary: `INTERNAL_BUILD_ARTIFACT`, `INTERNAL_VALIDATION_ARTIFACT`, `INTERNAL_FRAMEWORK_ARTIFACT`, `RUNTIME_REQUIRED`, `DELIVERY_DOCUMENTATION`, `DELIVERY_SOURCE`, and `DELIVERY_OPTIONAL`.
4. Delivery modes: `DEMO_SHOWCASE`, `CUSTOMER_SOURCE`, and `PUBLIC_REPOSITORY`.
5. Delivery manifest path: `delivery-manifest.yaml` is the terminal per-project manifest artifact.
6. Delivery manifest schema: `requirement-workflow/schemas/delivery-manifest.schema.yaml`.
7. Build spec integration: `requirement-workflow/schemas/customer-build-spec.schema.yaml` now requires `delivery.manifest` and `delivery.mode`.
8. P4 responsibility: P4 now classifies generated artifacts and emits `delivery-manifest.yaml`.
9. P5/P6 responsibility: P5 validates the delivery manifest and runtime dependency exclusions; P6 verifies runtime-required files remain present for executable delivery.
10. P8 responsibility: P8 owns sanitized customer delivery staging, leak checks, runtime verification, and `delivery-report.yaml`.
11. Source vs delivery model: source generation may keep internal artifacts; customer delivery is a filtered staging output and never the raw source tree.
12. Internal artifact policy: internal build, validation, framework, mapping, browser QA, report, and workflow artifacts are excluded from customer deliveries by default.
13. Runtime-required policy: runtime dependencies must remain included; excluding a required runtime file is a blocking failure.
14. Demo media policy: demo media may ship only when it is runtime-required or explicitly classified for delivery; generated demo media/provenance must be reviewed by mode.
15. Provenance/license policy: customer-visible deliverables must preserve provenance and license review evidence where media or third-party materials are included.
16. Customer documentation policy: README, deployment notes, env examples, and customer-facing docs may ship when classified as delivery documentation and free of internal terminology.
17. Excluded Canonical workflow artifacts: `requirement-workflow/*`, `CANONICAL_*`, mapping files, validation reports, regression reports, upstream reports, and browser QA artifacts are excluded unless explicitly and safely reclassified.
18. Golden Master leak handling: Golden Master terminology is treated as internal terminology and blocks delivery when found in included customer-visible text.
19. Customer identity leak handling: sanitizer policy separates customer-visible docs from internal provenance so source/customer identity notes do not leak by default.
20. Secret/local-file checks: `.env`, `.env.local`, `.DS_Store`, local IDE folders, generated build folders, upload folders, and local database folders are blocked or excluded; `.env.example` is allowed.
21. Sanitizer tool path: `requirement-workflow/tools/prepare_customer_delivery.py`.
22. Staging strategy: the sanitizer copies allowed files into a separate output directory and writes a delivery report there.
23. Dry-run behavior: `--dry-run` validates and reports without creating a customer delivery copy.
24. Source mutation behavior: sanitizer runs do not mutate the source project.
25. Runtime dependency validation: manifest runtime dependency exclusions and included-file references to excluded runtime paths produce `DELIVERY_RUNTIME_DEPENDENCY_MISSING`.
26. Delivery readiness gate: workflow gate `CUSTOMER_DELIVERY_READY` was added for final sanitized handoff.
27. Repair routing: delivery failures route to P8, with manifest/runtime dependency issues also routed to P4 where classification originates.
28. Valid fixture result: valid delivery fixture passed sanitizer dry-run with `included=8 excluded=4 findings=0`.
29. Internal artifact leak fixture result: leak fixture failed with `DELIVERY_INTERNAL_ARTIFACT_LEAK` and `DELIVERY_CANONICAL_TERMINOLOGY_LEAK`.
30. `.env` fixture result: env fixture failed with `DELIVERY_SECRET_FILE_PRESENT` for `.env`; `.env.example` remained deliverable.
31. Runtime dependency fixture result: runtime-missing fixture failed with two `DELIVERY_RUNTIME_DEPENDENCY_MISSING` findings.
32. Dry-run test result: dry-run validation passed and created no delivery copy.
33. Source unchanged result: regression tests verify sanitizer staging leaves source files unchanged.
34. Delivery staging result: valid staging contained `.env.example`, `DEPLOYMENT.md`, `README.md`, `backend/app.txt`, `config/app.yaml`, `delivery-report.json`, `demo-assets/product.txt`, `docker-compose.yml`, and `frontend/app.txt`.
35. Unit test count/result: `python3 -m unittest requirement-workflow/tests/test_prepare_customer_delivery.py requirement-workflow/tests/test_validate_workflow_artifacts.py requirement-workflow/compiler/tests/test_requirement_compiler.py` ran 45 tests, all passing.
36. Compiler test result: compiler tests were included in the 45-test Python suite and passed.
37. Workflow validator result: valid delivery manifest passed; invalid manifest failed with controlled `INVALID_DELIVERY_MANIFEST` findings.
38. Backend tests/count: root has no `pom.xml`, so Maven was run in `backend`; `mvn test` passed with 26 tests.
39. Backend package: `mvn package` in `backend` passed and produced `backend/target/canonical-business-template-0.1.0.jar`.
40. Frontend build: `npm run build` in `frontend` passed.
41. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` in `frontend` passed.
42. Localization scan: `python3 requirement-workflow/tools/localization_scan.py . --output reports/localization-scan.md` passed with 0 findings.
43. Demo media scan: `python3 requirement-workflow/tools/demo_media_scan.py --root .` passed with 5 accepted assets, 0 hotlinked runtime asset paths, and 0 generated/synthetic demo images.
44. Conversion validator: `python3 requirement-workflow/tools/validate_conversion.py --project . --output-dir reports/conversion-validator-v1 --strict` completed with `MANUAL_REVIEW_REQUIRED` due existing customer-copy, seed, route/nav, feature/media, and visual QA warnings; no new delivery-policy blocker was reported.
45. Exact files changed: `CANONICAL_DELIVERY_ARTIFACT_POLICY_V1_REPORT.md`; `backend/src/test/java/com/example/ops/model/TemplateIntegrationTest.java`; `reports/conversion-validator-v1/conversion-validation.json`; `reports/conversion-validator-v1/conversion-validation.md`; `reports/localization-scan.md`; `requirement-workflow/DELIVERY_ARTIFACT_POLICY.md`; `requirement-workflow/README.md`; `requirement-workflow/fixtures/delivery/*`; `requirement-workflow/fixtures/valid-ski-v1/customer-build-spec.yaml`; `requirement-workflow/schemas/customer-build-spec.schema.yaml`; `requirement-workflow/schemas/delivery-manifest.schema.yaml`; `requirement-workflow/schemas/validation-result.schema.yaml`; `requirement-workflow/tests/test_prepare_customer_delivery.py`; `requirement-workflow/tools/README.md`; `requirement-workflow/tools/prepare_customer_delivery.py`; `requirement-workflow/tools/validate_workflow_artifacts.py`; `requirement-workflow/workflow/canonical-conversion-v1.yaml`; phase READMEs under `requirement-workflow/phases/04-conversion`, `05-static-validation`, `06-runtime-validation`, and `08-human-acceptance`.
46. Customer projects modified: NO.
47. Golden Master modified: NO.
48. P2 Mapper implemented: NO.
49. Product Planner implemented: NO.
50. Orchestrator implemented: NO.
51. Remaining limitations: conversion validator still requires manual review for pre-existing template warnings; the sanitizer enforces policy against manifest declarations and path/content scans but does not prove legal license sufficiency without human provenance review.
52. Future generated customer systems can now be safely packaged without shipping Canonical internal rule documents when they supply a valid delivery manifest and pass the sanitizer gate.
53. Recommended next step: wire generated customer projects to emit `delivery-manifest.yaml` automatically during P4 and make P8 run the sanitizer as a required release command.
