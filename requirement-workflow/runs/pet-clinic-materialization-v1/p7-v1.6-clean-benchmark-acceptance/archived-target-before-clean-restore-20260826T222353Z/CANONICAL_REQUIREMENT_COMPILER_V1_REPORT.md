# Canonical Requirement Compiler V1 Report

1. Project path: `/Users/liuchenghan/Desktop/canonical-business-template`.
2. Requirement Compiler purpose: automate P1 Requirement Compilation from raw customer text into normalized customer intent only.
3. Compiler path: `requirement-workflow/compiler/requirement_compiler.py`.
4. Version: Requirement Compiler `1`, aligned with Canonical Conversion Workflow `1`.
5. Supported input formats: `.md` and `.txt`.
6. Output directory model: `requirement-workflow/runs/<run-id>/input/` and `requirement-workflow/runs/<run-id>/p1/`.
7. Primary P1 output: `customer-requirements.yaml`.
8. Assumptions output: `requirement-assumptions.md` when assumptions exist.
9. Conflicts output: `requirement-conflicts.md` when conflicts exist.
10. Unresolved output: `requirement-unresolved.md` when unresolved items exist.
11. Clarification output: `clarification-questions.md` for `MANUAL_REVIEW_REQUIRED`.
12. Compilation-result output: `compilation-result.yaml`.
13. Model client abstraction: `RequirementModelClient` in `requirement-workflow/compiler/models.py`.
14. Live provider/config mechanism: `OpenAICompatibleModelClient` reads `OPENAI_API_KEY`, optional `OPENAI_BASE_URL`, and `REQUIREMENT_COMPILER_MODEL`; no credentials are committed.
15. Fixture/offline provider: `FakeModelClient` plus deterministic `HeuristicModelClient`.
16. System/compiler prompt path: `requirement-workflow/compiler/prompts/requirement-compiler-system.md`.
17. P1 policy loading: `policy_loader.py` reads `requirement-workflow/policy-index.yaml` and loads only P1 policies.
18. Schema integration: compiler validates generated `customer-requirements.yaml` through `validate_workflow_artifacts.py`.
19. Schema repair loop: invalid schema output is passed back to the model client through `repair`.
20. Max repair attempts: 2.
21. Semantic gates: schema result plus conflicts, unresolved critical items, and implementation/product-planning leakage.
22. Role extraction result: roles are extracted in heuristic mode and fixture mode; tests cover CUSTOMER, DELIVERY, ADMIN, OPERATOR, TECHNICIAN.
23. Capability extraction result: structured actor/action/object/scope capabilities are generated and tested.
24. Negative requirement handling: `negativeCapabilities` preserves prohibitions such as admin not acting as customer.
25. Workflow extraction: explicit ordered workflows are preserved without forcing Canonical lifecycle semantics.
26. Invariant extraction: stock, ownership, assigned-only, double-booking, and immutable-completed-item rules are first-class P1 artifacts.
27. NFR extraction: response time, concurrency/deployment/persistence/security-like requirements are preserved as stated.
28. Technical constraint handling: explicit requests such as MyBatis-Plus, Docker, and MySQL are preserved as constraints without deciding Canonical feasibility.
29. Explicit UI requirement handling: customer UI requests are preserved as `presentationRequirements`, not UI DNA choices.
30. Explicit media requirement handling: cover/gallery/avatar/attachment requirements are preserved as customer media needs, not MediaAsset implementation decisions.
31. Analytics requirement handling: admin trend/statistics/reporting requirements are preserved without chart implementation decisions.
32. Assumption handling: assumptions are explicit, counted, and written to the assumptions artifact when present.
33. Conflict handling: conflicts produce schema-valid P1 output but `MANUAL_REVIEW_REQUIRED`.
34. Unresolved handling: critical unresolved items produce clarification questions and block P2.
35. Confidence model: supported values are `HIGH`, `MEDIUM`, `LOW`; assumptions may record confidence.
36. Clarification workflow: `clarifications.yaml` can resolve unresolved IDs and add clarified actors; rerun can reach PASS.
37. Stable requirement ID strategy: deterministic prefixes such as `REQ-FUNC-001`, `REQ-WF-001`, `REQ-INV-001`, `REQ-NFR-001`.
38. Traceability model: source excerpts and source IDs are preserved without copying large raw text blocks.
39. Implementation-leak detection: flags `DIRECT_REUSE`, `CONFIGURATION_RELABEL`, `DOMAIN_EXTENSION`, `CANONICAL_ESCAPE_REQUIRED`, `WARM_MARKETPLACE`, `VISUAL_GRID`, `SPLIT_MEDIA`, `Canonical ORDER`, `Canonical TASK`, and `Chart.js`.
40. Prompt-injection boundary: prompt tells the model to treat raw requirements as data; fixture includes an instruction-injection/leak case that fails.
41. Valid fixture result: `requirement-workflow/runs/p1-valid/p1/compilation-result.yaml` is `PASS`, schema `PASS`, `nextPhaseAllowed: P2`.
42. Conflicting fixture result: `requirement-workflow/runs/p1-conflict/p1/compilation-result.yaml` is `MANUAL_REVIEW_REQUIRED`.
43. Ambiguous fixture result: `requirement-workflow/runs/p1-ambiguous/p1/compilation-result.yaml` is `MANUAL_REVIEW_REQUIRED`.
44. Clarification rerun result: `requirement-workflow/runs/p1-ambiguous-resolved/p1/compilation-result.yaml` is `PASS`, schema `PASS`, `nextPhaseAllowed: P2`.
45. Implementation-leak fixture result: `requirement-workflow/runs/p1-leak/p1/compilation-result.yaml` is `FAIL`.
46. Ski Resort fixture compatibility result: raw Ski Resort input compiled to schema-valid P1 output at `requirement-workflow/runs/p1-ski-raw/p1/customer-requirements.yaml`.
47. Compiler unit tests/count: 20 compiler tests passed; combined workflow/compiler Python tests passed with 30 tests.
48. Live LLM smoke result: `NOT_RUN` because `OPENAI_API_KEY` was not set.
49. Workflow validator result: compiler-generated valid, clarified, and Ski P1 artifacts all passed workflow artifact validation.
50. Backend tests/count: `mvn test` passed with 26 tests.
51. Backend package: `mvn package` passed.
52. Frontend build: `npm run build` passed.
53. zh-CN build: `VITE_APP_LOCALE=zh-CN npm run build` passed.
54. Localization scan: PASS with 0 findings.
55. Demo media scan: PASS with 5 accepted assets, 0 hotlinked runtime paths, and 0 generated/synthetic demo images.
56. Exact files changed: compiler package, compiler prompt, compiler README, compiler fixtures/tests/runs, P1 schema extension, workflow README/tool README updates, localization/conversion reports, and this report.
57. Customer projects modified: NO.
58. Golden Master modified: NO.
59. P2 Mapper implemented: NO.
60. Product Planner implemented: NO.
61. Orchestrator implemented: NO.
62. Remaining Requirement Compiler limitations: heuristic extraction is intentionally conservative; production-quality extraction should use the model boundary, and no PDF/OCR/document ingestion is implemented.
63. Recommended next step: implement P2 Canonical Mapper V1 consuming only P1 `PASS` artifacts.
64. P2 Canonical Mapper V1 readiness: YES, it can now consume compiler output reliably when `compilation-result.yaml` is `PASS`.
