# P5 Validation Result

Status: **REPAIR_REQUIRED**
Validator Version: `1.5`
Project: `/Users/liuchenghan/Desktop/canonical-workflow-benchmarks/corporate-training-certification-cold-start-v2/customer`

## Summary

| Metric | Value |
| --- | ---: |
| checksRun | 12 |
| checksSkipped | 4 |
| findingCount | 1 |
| blockerCount | 0 |
| highCount | 1 |
| mediumCount | 0 |
| lowCount | 0 |
| infoCount | 0 |
| actionableFindingCount | 1 |
| upstreamEscalationCount | 1 |
| customerRepairFindingCount | 0 |
| environmentBlockerCount | 0 |

## Checks

| Check | Category | Status | Summary |
| --- | --- | --- | --- |
| `P5-ENVIRONMENT` | RUNTIME | PASS | Environment preflight complete |
| `P5-INPUTS` | RUNTIME | PASS | All required inputs are present |
| `P5-REQ-INVENTORY` | REQUIREMENT_TRACEABILITY | PASS | Legacy atom inventory skipped because Semantic Blueprint is authoritative |
| `P5-BLUEPRINT-CONTRACT` | REQUIREMENT_TRACEABILITY | FAIL | Semantic Blueprint capability and role-fidelity contract checked |
| `P5-MODULES` | MODULE_COMPLETENESS | PASS | Module completeness checked |
| `P5-ROLES` | ROLE_IDENTITY | PASS | Role identity checked |
| `P5-IDENTITY` | CUSTOMER_IDENTITY | PASS | Customer identity checked |
| `P5-ROUTES` | ROUTE_WIRING | PASS | Route wiring checked |
| `P5-RUNTIME-HEALTH` | RUNTIME | SKIPPED_NOT_APPLICABLE | Skipped by --skip-runtime-probes |
| `P5-AUTH` | AUTHORIZATION | SKIPPED_NOT_APPLICABLE | Skipped by --skip-runtime-probes |
| `P5-AUTHZ` | AUTHORIZATION | SKIPPED_NOT_APPLICABLE | Skipped by --skip-runtime-probes |
| `P5-LOCALIZATION` | LOCALIZATION | PASS | Localization scan complete |
| `P5-MEDIA` | MEDIA_WIRING | PASS | Media wiring checked |
| `P5-ANALYTICS` | ANALYTICS | PASS | Analytics checked |
| `P5-BUILDS` | BUILD | PASS | Build commands skipped by read-only default; enable with --run-builds |
| `P5-DELIVERY` | DELIVERY | SKIPPED_NOT_APPLICABLE | Delivery sanitizer skipped: manifest is P8/delivery-phase owned |

## Findings

| ID | Severity | Category | Title | Repair Scope |
| --- | --- | --- | --- | --- |
| `P5-BLUEPRINT-CONTRACT-DD73DCCA` | HIGH | ROLE_IDENTITY | Materialized role navigation is collapsed | P4_FRAMEWORK |

### P5-BLUEPRINT-CONTRACT-DD73DCCA - Materialized role navigation is collapsed

P5 checks whether distinct roles all land on the same route when Blueprint-mode role separation exists.

- Expected: Role landings/navigation preserve meaningful separation.
- Actual: {'ROLE_001_9834F8': '/admin', 'ROLE_003_4D2720': '/admin', 'ROLE_004_F1BFD6': '/admin', 'ROLE_006_4C7226': '/admin'}
- Suggested repair class: `FRAMEWORK_HARDENING_REQUIRED`
- Evidence:
  - `{'type': 'ARTIFACT', 'source': 'role-materialization-evidence', 'location': '/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/third-domain-corporate-training-certification-cold-start-v2/p4/role-materialization-evidence.yaml', 'actual': {'schemaVersion': 1, 'executorVersion': '1.9', 'authEntryPolicy': 'PUBLIC_HOME', 'authEntryMaterialized': True, 'roleSeedMigrationVersion': 167, 'roleSeedMigrationPath': 'backend/src/main/resources/db/migration/V167__customer_role_identity.sql', 'frontendPolicyPath': 'frontend/src/config/generatedRolePolicy.ts', 'roles': [{'plannedRoleId': 'ROLE_001_9834F8', 'p1RoleId': 'ROLE-001-9834F8', 'p2RoleId': 'ROLE_001_9834F8', 'displayName': '员工', 'technicalRoleId': 'ROLE_001_9834F8', 'runtimeRoleId': 'ROLE_001_9834F8', 'personaType': None, 'dataScope': 'ALL', 'dataScopes': [], 'capabilities': ['CAP-001-5711C4', 'CAP-002-C977FA', 'CAP-003-68628F', 'CAP-004-053E43', 'CAP-007-7557E6', 'CAP-008-67E974', 'CAP-009-4A73D1', 'CAP-010-04BA57', 'CAP-011-0C78AF', 'CAP-012-64A527', 'CAP-013-20966A', 'CAP-014-0172FB', 'CAP-015-2CD4EF', 'CAP-016-F3A707', 'CAP-017-09F08B', 'CAP-018-FFE152', 'CAP-019-09F08B', 'CAP-020-E48103', 'CAP-021-E15A1A', 'CAP-022-DEA993', 'CAP-024-F87317', 'CAP-025-54EE2A', 'CAP-026-763C5A', 'CAP-027-72EB42', 'CAP-028-57030F', 'CAP-029-E07493', 'CAP-030-79F658', 'CAP-031-BDA8B4', 'CAP-033-D2975B', 'CAP-034-B91EBB', 'CAP-035-5114A5', 'CAP-037-73CDFD', 'CAP-038-72FEA5', 'CAP-039-46930B', 'CAP-040-CA82FD', 'CAP-041-A229BC', 'CAP-042-BBD547', 'CAP-043-0B2C44', 'CAP-044-0B2C44', 'CAP-045-D7B469', 'CAP-046-B8BF4B', 'CAP-047-48B3A3', 'CAP-048-27849E', 'CAP-049-0172FB', 'CAP-050-4E8D34', 'CAP-051-D4A835', 'CAP-052-07C706', 'CAP-054-C95AE6', 'CAP-055-3988A9', 'CAP-056-F9A079', 'CAP-058-84A62F', 'CAP-059-62E951', 'CAP-060-229EC1', 'CAP-061-071E81', 'CAP-062-A53810', 'CAP-064-92B7AE', 'CAP-065-1842B1', 'CAP-066-061E0F', 'CAP-067-6836F0', 'CAP-068-4CB58D', 'CAP-069-199D45', 'CAP-070-C61413', 'CAP-071-CA9290', 'CAP-072-25E9E2', 'CAP-073-00B753', 'CAP-074-0F6D16', 'CAP-075-704CFB', 'CAP-076-A0C3AD', 'CAP-077-804867', 'CAP-078-69C67C', 'CAP-079-D6E5DE'], 'negativeCapabilities': [], 'runtimePermissions': ['ANNOUNCEMENT_MANAGE', 'BANNER_MANAGE', 'BOOKING_APPROVE', 'BOOKING_READ_ALL', 'CATEGORY_READ', 'DASHBOARD_READ', 'FEEDBACK_MANAGE', 'MEDIA_MANAGE', 'ORDER_MANAGE', 'RENTAL_MANAGE', 'RESOURCE_READ', 'REVIEW_MODERATE', 'TASK_MANAGE', 'TASK_READ_ALL', 'USER_READ'], 'landingArchetype': 'OPERATIONAL', 'landing': 'OPERATIONAL', 'landingRoute': '/admin', 'landingRouteExists': True, 'workspace': 'operations', 'surfaceGroups': ['一、产品定位', '产品主要语言为', '员工可以', '部门主管可以', '课程至少包含', '课程类别示例', '培训形式', '课程状态', '四、培训场次', '场次至少包含', '场次状态', '系统应能够展示', '五、培训报名', '报名至少包含', '如果课程', '则报名可以直接进入', '如果课程', '则报名进入', '报名状态至少包含', '对于需要审批的培训', '批准后', '拒绝后', '主管应能够填写', '系统应记录', '如果该员工已经存在另一个', '本演示系统允许', '系统应展示', '场次应显示', '签到状态', '签到记录至少包含', '培训结束后可以查看', '考核结果', '一个培训报名可以在满足业务条件后进入', '例如', '如果课程不要求考核', '如果课程要求考核', '对于', '且', '且', '证书至少包含', '证书状态', '证书应根据', '计算', '系统应能够展示', '可以显示', '员工可以对', '续期申请至少包含', '批准后可以通过演示逻辑', '员工可以收到演示通知，例如', '通知至少包含', '公告至少包含', '状态', '员工个人中心至少展示', '部门主管可以查看本部门', '并能够查看', '可视化内容至少包括部分', '课程', '场次', '报名', '证书', '续期', '不同角色登录后', '二十二、演示账号', '至少覆盖', '二十三、演示数据', '至少应能观察到类似', '二十四、UI / UX', '要求', '二十五、演示系统边界', '不要求', '需要'], 'authorizationBindings': [{'authority': 'ROLE_ROLE_001_9834F8'}], 'demoAccountRequired': False, 'demoAccount': {'username': 'role_001_9834f8', 'password': 'user123', 'enabled': True, 'displayName': '员工', 'role': 'ROLE_001_9834F8'}, 'loginVerified': 'PROJECTED_STATIC', 'collapseStatus': 'PRESERVED', 'materializationStatus': 'COMPLETE_EVIDENCE'}, {'plannedRoleId': 'ROLE_003_4D2720', 'p1RoleId': 'ROLE-003-4D2720', 'p2RoleId': 'ROLE_003_4D2720', 'displayName': '部门主管', 'technicalRoleId': 'ROLE_003_4D2720', 'runtimeRoleId': 'ROLE_003_4D2720', 'personaType': None, 'dataScope': 'ALL', 'dataScopes': [], 'capabilities': ['CAP-004-053E43', 'CAP-023-053E43', 'CAP-061-071E81', 'CAP-072-25E9E2'], 'negativeCapabilities': [], 'runtimePermissions': ['ANNOUNCEMENT_MANAGE', 'BANNER_MANAGE', 'BOOKING_APPROVE', 'BOOKING_READ_ALL', 'CATEGORY_READ', 'DASHBOARD_READ', 'FEEDBACK_MANAGE', 'MEDIA_MANAGE', 'ORDER_MANAGE', 'RENTAL_MANAGE', 'RESOURCE_READ', 'REVIEW_MODERATE', 'TASK_MANAGE', 'TASK_READ_ALL', 'USER_READ'], 'landingArchetype': 'OPERATIONAL', 'landing': 'OPERATIONAL', 'landingRoute': '/admin', 'landingRouteExists': True, 'workspace': 'operations', 'surfaceGroups': ['部门主管可以'], 'authorizationBindings': [{'authority': 'ROLE_ROLE_003_4D2720'}], 'demoAccountRequired': False, 'demoAccount': {'username': 'role_003_4d2720', 'password': 'user123', 'enabled': True, 'displayName': '部门主管', 'role': 'ROLE_003_4D2720'}, 'loginVerified': 'PROJECTED_STATIC', 'collapseStatus': 'PRESERVED', 'materializationStatus': 'COMPLETE_EVIDENCE'}, {'plannedRoleId': 'ROLE_004_F1BFD6', 'p1RoleId': 'ROLE-004-F1BFD6', 'p2RoleId': 'ROLE_004_F1BFD6', 'displayName': '培训管理员', 'technicalRoleId': 'ROLE_004_F1BFD6', 'runtimeRoleId': 'ROLE_004_F1BFD6', 'personaType': None, 'dataScope': 'ALL', 'dataScopes': [], 'capabilities': ['CAP-005-215479', 'CAP-032-05996E', 'CAP-036-F68A07', 'CAP-053-62E951', 'CAP-057-96884D', 'CAP-063-617814', 'CAP-070-C61413', 'CAP-072-25E9E2'], 'negativeCapabilities': [], 'runtimePermissions': ['ANNOUNCEMENT_MANAGE', 'BANNER_MANAGE', 'BOOKING_APPROVE', 'BOOKING_READ_ALL', 'CATEGORY_READ', 'DASHBOARD_READ', 'FEEDBACK_MANAGE', 'MEDIA_MANAGE', 'ORDER_MANAGE', 'RENTAL_MANAGE', 'RESOURCE_READ', 'REVIEW_MODERATE', 'TASK_MANAGE', 'TASK_READ_ALL', 'USER_READ'], 'landingArchetype': 'OPERATIONAL', 'landing': 'OPERATIONAL', 'landingRoute': '/admin', 'landingRouteExists': True, 'workspace': 'operations', 'surfaceGroups': ['培训管理员可以', '九、签到', '培训管理员可以录入', '状态', '十六、培训公告', '培训管理员仪表盘至少展示'], 'authorizationBindings': [{'authority': 'ROLE_ROLE_004_F1BFD6'}], 'demoAccountRequired': False, 'demoAccount': {'username': 'role_004_f1bfd6', 'password': 'user123', 'enabled': True, 'displayName': '培训管理员', 'role': 'ROLE_004_F1BFD6'}, 'loginVerified': 'PROJECTED_STATIC', 'collapseStatus': 'PRESERVED', 'materializationStatus': 'COMPLETE_EVIDENCE'}, {'plannedRoleId': 'ROLE_006_4C7226', 'p1RoleId': 'ROLE-006-4C7226', 'p2RoleId': 'ROLE_006_4C7226', 'displayName': '系统管理员', 'technicalRoleId': 'ROLE_006_4C7226', 'runtimeRoleId': 'ROLE_006_4C7226', 'personaType': None, 'dataScope': 'ALL', 'dataScopes': [], 'capabilities': ['CAP-006-C3FB75', 'CAP-070-C61413', 'CAP-072-25E9E2'], 'negativeCapabilities': [], 'runtimePermissions': ['ANNOUNCEMENT_MANAGE', 'BANNER_MANAGE', 'BOOKING_APPROVE', 'BOOKING_READ_ALL', 'CATEGORY_READ', 'DASHBOARD_READ', 'FEEDBACK_MANAGE', 'MEDIA_MANAGE', 'ORDER_MANAGE', 'RENTAL_MANAGE', 'RESOURCE_READ', 'REVIEW_MODERATE', 'TASK_MANAGE', 'TASK_READ_ALL', 'USER_READ'], 'landingArchetype': 'OPERATIONAL', 'landing': 'OPERATIONAL', 'landingRoute': '/admin', 'landingRouteExists': True, 'workspace': 'operations', 'surfaceGroups': ['系统管理员可以'], 'authorizationBindings': [{'authority': 'ROLE_ROLE_006_4C7226'}], 'demoAccountRequired': False, 'demoAccount': {'username': 'role_006_4c7226', 'password': 'user123', 'enabled': True, 'displayName': '系统管理员', 'role': 'ROLE_006_4C7226'}, 'loginVerified': 'PROJECTED_STATIC', 'collapseStatus': 'PRESERVED', 'materializationStatus': 'COMPLETE_EVIDENCE'}], 'metrics': {'explicitRolesPlanned': 4, 'explicitRolesMaterialized': 4, 'explicitRuntimeRoleCoverage': 1.0, 'runtimeRoleCollapses': 0, 'unapprovedRuntimeRoleCollapseCount': 0, 'demoRolesRequired': 0, 'demoRolesWithWorkingAccounts': 0, 'demoRoleAccountCoverage': 1.0, 'rolesWithPlannedLanding': 4, 'rolesWithMaterializedLanding': 4, 'roleLandingMaterializationCoverage': 1.0, 'roleSurfacesPlanned': 79, 'roleSurfacesMaterialized': 79, 'roleSurfaceCoverage': 1.0, 'deadSurfacePlanCount': 0}}}`


## Repair Routing

Repair handoff YAML: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/p5-role-fidelity-contract-robustness-hardening/p5-v2-rerun/repair-handoff.yaml`
Repair handoff JSON: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/p5-role-fidelity-contract-robustness-hardening/p5-v2-rerun/repair-handoff.json`

## Environment

- workspaceFreeBytes: `1746739200`
- workspaceFreePercent: `0.7126`
- dockerAvailable: `False`
- backendHealthPrefightStatus: `200`
- customerFunctionalChangesByP5: `0`

Next Recommended Phase: `P7`
