# P4 V1.5 Attempt 8 Real Execution Acceptance Report

## Verdict

Attempt 8 proves frozen P4 V1.5 can independently execute a real materialization and produce a P4 `TRUE_MATERIALIZER` result with `nextPhaseAllowed: P5`.

Attempt 8 does not fully pass the broader pet-clinic browser/business acceptance because the generated runtime does not materialize the required four pet-clinic role accounts/surfaces. The frozen framework was not modified.

## Entry Gate

1. P1 Requirement Compiler: PASS.
2. P2 Canonical Mapper V1.1: PASS.
3. P3 Product Planner V1.1: PASS.
4. P3 nextPhaseAllowed: P4.
5. supportingEntityPreservationCoverage: 1.0.
6. domainExtensionPreservationCoverage: 1.0.
7. explicitRolePreservationCoverage: 1.0.
8. buildSpecLossCount: 0.
9. P4 V1.5 dry-run: PASS.
10. Runtime Database Dialect: MYSQL.
11. Dry-run required runtime closure: backend, database, frontend.
12. Dry-run startup order: database, backend, frontend.
13. Dry-run requiredSeedRelations: 6.
14. Dry-run semanticallyResolvedSeedRelations: 6.
15. Dry-run unresolvedParentRuntimeRelations: 0.
16. Dry-run unresolvedParentSeedRelations: 0.
17. Dry-run magicLiteralRelationCount: 0.
18. Docker preflight: available.
19. REAL media provider preflight: available.
20. REAL media preflight generatedSynthetic: false.

## Target Cleanup

21. Previous target existed at `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`.
22. Previous target looked like prior generated acceptance output.
23. Previous target archived to `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-archive-before-attempt8-20260825223918`.
24. Clean target confirmation before execution: target path absent and ready for executor creation.

## Framework Freeze

25. Functional framework pre-hashes captured in `attempt8-framework-pre.sha256`.
26. Functional framework post-hashes captured in `attempt8-framework-post.sha256`.
27. Hash diff: no differences.
28. Framework Changes During Attempt 8 = 0.
29. Manual framework hardening during Attempt 8: NO.
30. P1/P2/P3 regeneration during Attempt 8: NO.
31. Manual customer target repair during Attempt 8: NO.
32. Giant bespoke implementation prompt fallback count = 0.
33. MANUAL_BYPASS = 0.

## Real P4 Execution

34. Command: `python3 requirement-workflow/executor/conversion_executor.py ... --media-provider-mode REAL --run-dir requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.5-attempt8-real-execution`.
35. Attempt 8 run directory: `p4-v1.5-attempt8-real-execution`.
36. P4 status: PASS.
37. dryRun: false.
38. sourceUnchanged: true.
39. operationCount: 210.
40. nextPhaseAllowed: P5.
41. materializationLevel: TRUE_MATERIALIZER.
42. materializationEvidenceComplete: true.
43. semanticMaterializationVerified: true.
44. runtimeVerified: true.
45. backendBuildVerified: true.
46. frontendBuildVerified: true.
47. runtimeDatabaseMigrationVerified: true.
48. dockerBuildVerified: true.
49. databaseHealthy: true.
50. backendHealthy: true.
51. frontendReachable: true.
52. minimalRuntimeSmokeVerified: true.

## Runtime Service Graph

53. runtimeServicesPlanned: 3.
54. runtimeServicesRequired: 3.
55. runtimeServicesStarted: 3.
56. runtimeServicesVerified: 3.
57. runtimeServiceFailures: 0.
58. Services: database/mysql, backend/backend, frontend/frontend.
59. Required closure: backend, database, frontend.
60. Startup order: database, backend, frontend.
61. Frontend reachability check mapped to frontend service: YES.
62. Frontend service actually started: YES.
63. Frontend HTTP reachability after startup: HTTP 200.
64. Runtime operation journal statuses: BUILD_BACKEND, BUILD_FRONTEND, BUILD_DOCKER, RUNTIME_DB_MIGRATION_VERIFY, DATABASE_HEALTH_VERIFY, BACKEND_HEALTH_VERIFY, FRONTEND_REACHABILITY_VERIFY, MINIMAL_RUNTIME_SMOKE all PASS.
65. PASS runtime operations with unresolved nested runtime evidence: none observed.

## Semantic Seeds

66. requiredSeedRelations: 6.
67. syntacticallyPopulatedSeedRelations: 6.
68. semanticallyResolvedSeedRelations: 6.
69. unresolvedParentRuntimeRelations: 0.
70. unresolvedParentSeedRelations: 0.
71. magicLiteralRelationCount: 0.
72. Reservation parent runtime concept exists: `reservation`.
73. Parent persistence exists: `V33__reservation.sql` creates table `reservation`.
74. Parent seed exists before child: `V34__reservation_seed.sql`.
75. Child persistence exists: `V35__customer_requirements_reservation_detail.sql`.
76. Child seed exists after parent: `V36__customer_requirements_reservation_detail_seed.sql`.
77. Flyway versions 33, 34, 35, and 36 all succeeded.
78. MySQL parent row: `reservation.id=1001`, `demo_key=demo-demo_key`.
79. MySQL child row: `customer_requirements_reservation_detail.id=1001`, `reservation_id=1001`.
80. MySQL join proof: child row joins to reservation row with `demo_key=demo-demo_key`.
81. Naked magic `reservation_id=1`: not present.
82. Required generated demo rows referencing nonexistent parent data: none observed for generated semantic relations.

## Build And Test

83. Target backend `mvn test`: PASS.
84. Target backend test count: 40 run, 40 passed.
85. Canonical baseline tests executed: 26.
86. Canonical baseline tests passed: 26.
87. Customer generated test files: 14 generated materialization tests plus copied baseline test file; 16 files under `backend/src/test` by file count.
88. Customer generated test cases discovered by static `@Test` count: 14 generated materialization tests.
89. Customer generated test cases executed: 14.
90. Customer generated test cases passed: 14.
91. Customer generated test cases failed: 0.
92. Target backend `mvn package`: PASS.
93. Target frontend `npm run build`: PASS.
94. Target frontend `VITE_APP_LOCALE=zh-CN npm run build`: PASS.
95. Runtime migrations placeholder/TODO scan: PASS.
96. Generic Identity Syntax Occurrences = 0.
97. Technical Name Collision Count = 0.
98. Write Collision Count = 0.
99. Migration Version Collision Count = 0.

## Static Scans And Validators

100. Localization scan: PASS, 0 findings.
101. Demo media scan against `config/demo-media.yaml`: PASS.
102. Demo media scan accepted asset count: 5.
103. Demo media scan hotlinked runtime paths: 0.
104. Generated/Synthetic Demo Images: 0.
105. REAL media provenance item count: 10.
106. REAL media provider executed: YES.
107. REAL media files valid: YES, `file` reports JPEG image data, 1280x850.
108. REAL media semantic classifications: MATCH 0, ACCEPTABLE 10, MISMATCH 0.
109. Critical media MISMATCH count: 0.
110. Runtime hotlinks in REAL media provenance: 0.
111. Workflow/result validator: PASS, findings empty.
112. Conversion Validator v1 overall: MANUAL_REVIEW_REQUIRED.
113. Conversion Validator warnings: customerCopy, genericSeedLeakage, routeNavRole, actionTraceability, featureWiring, mediaWiring.
114. Conversion Validator manual review: visualQa.
115. Warning classification: NON_BLOCKING_EXISTING_WARNING for P4 materialization gate; BLOCKING_FOR_ATTEMPT_8 for broader role/browser acceptance where confirmed by browser/runtime evidence.
116. Delivery sanitizer dry-run: NOT_RUN_MANIFEST_MISSING; target has no root delivery manifest, only workflow fixture manifests.

## Persistence

117. Container restart persistence: PASS; Reservation parent-child join remained valid after `docker compose restart`.
118. Non-volume-destructive down/up persistence: PASS; join remained valid after `docker compose down` and `docker compose up -d`.
119. Backend health after down/up: HTTP 200, `{"status":"UP"}`.
120. Frontend after down/up: HTTP 200.

## Browser QA

121. Browser tool: Codex in-app browser.
122. Viewports checked: 1440x900, 1280x720, 390x844.
123. Root `/` anonymous behavior: did not redirect to login; homepage rendered with Login CTA.
124. Root entry acceptance: FAIL against requirement `/ -> login`.
125. Login page visible: YES.
126. Login page demo accounts shown: `admin/admin123`, `staff/staff123`, `user/user123`.
127. Wrong password message: `Your session has expired. Please sign in again.`
128. Wrong password UX acceptance: FAIL; expected natural Chinese bad-credential copy, not session-expired copy.
129. Admin login: PASS for `admin/admin123`.
130. Staff login: PASS for `staff/staff123`.
131. User login: PASS for `user/user123`.
132. `/api/auth/me` role proof: admin => ADMIN, staff => STAFF, user => USER.
133. Owner account required by acceptance: NOT_AVAILABLE.
134. Veterinarian account required by acceptance: NOT_AVAILABLE.
135. Reception account required by acceptance: NOT_AVAILABLE.
136. Administrator account required by acceptance: AVAILABLE as `admin`.
137. Four role account acceptance: FAIL.
138. Runtime roles in DB: ADMIN, STAFF, USER.
139. Expected pet-clinic roles in generated config: OWNER, VET, RECEPTION, ADMIN.
140. Role materialization mismatch: runtime DB roles do not match generated pet-clinic role plan.
141. Admin landing browser URL: `/admin`.
142. Admin landing: management dashboard shown, acceptable for executive/admin direction.
143. Staff landing browser URL: `/admin`.
144. Staff landing: generic Canonical Admin dashboard, not a distinct veterinarian or reception workspace.
145. User landing browser URL: `/account`.
146. User landing: generic account center, not confirmed as pet-owner workflow acceptance.
147. Veterinarian landing acceptance: FAIL; no VET account/runtime role.
148. Reception landing acceptance: FAIL; no RECEPTION account/runtime role.
149. Owner landing acceptance: FAIL; no OWNER account/runtime role.
150. DEAD_SURFACE_COUNT: not asserted as 0 by browser; conversion validator deadSurfacePolicy check PASS but route/role warnings remain.

## Final Classification

151. Frozen P4 V1.5 TRUE_MATERIALIZER proof: PASS.
152. P4 runtime gate before deep acceptance: PASS.
153. Browser/security/business acceptance: FAIL.
154. Primary reusable framework question: P4 V1.5 can act as a verified TRUE_MATERIALIZER for this run.
155. Acceptance product question: the materialized pet-clinic application is not fully accepted because generated runtime identity/role surfaces remain canonical generic ADMIN/STAFF/USER rather than OWNER/VET/RECEPTION/ADMIN.
156. Required next action: separate hardening, likely P4 V1.6 or upstream role-to-runtime identity materialization hardening. No fixes were applied during Attempt 8.

## Final Result

P4_V1_5_TRUE_MATERIALIZER = YES

ATTEMPT_8_FULL_ACCEPTANCE = FAIL
