# CN Equipment Rental V2 False-Pass Chain Diagnosis

## Required Exact Lines
Diagnostic Mode = READ_ONLY
Benchmark = cn-equipment-rental-generalization-v2
Framework Changes During Diagnosis = 0
Customer Functional Source Changes During Diagnosis = 0
Additional Benchmark Runs Executed = 0
P1 V1.1 Requirement Preservation = PARTIAL
P2 Requirement Preservation = FAIL
P3 Requirement Preservation = PARTIAL
Product Language First Implementation Divergence = P3
Maintenance First Implementation Divergence = P2
Role Accounts First Implementation Divergence = P3
Product Language First Validation Miss = P4
Maintenance First Validation Miss = P2
Role Accounts First Validation Miss = P3
Template Leakage = CUSTOMER_IS_MOSTLY_TEMPLATE
P4 Verifies Required Module Coverage = PARTIAL
P4 Verifies Required Product Language = PARTIAL
P4 Verifies Required Role Accounts = PARTIAL
P4 Contract Classification = PARTIAL_SEMANTIC_COVERAGE
Maintenance Failure Detected By P5 = NO
P5 Product-Language Coverage = P5_LANGUAGE_CHECK_EXISTS_AND_MISSED
P5 Status Integrity = TRUE_PASS_WITH_NARROW_CONTRACT
P6 Knows Required Product Language Is zh-CN = NO
P6 Required Context Collection Failure Can Be Ignored For PASS = YES
P6 Missing-Role Context Failures = 3
P6 Status Integrity = TRUE_PASS_WITH_NARROW_CONTRACT
P8 Classification = PARTIAL_OWNER
Primary Architectural Root Cause = MULTI_PHASE_VALIDATION_COVERAGE_GAP
Architectural Owner = MULTIPLE
Recommended Next Experiment = D
Confidence = HIGH

## Primary Finding
The earliest architectural pattern is not P8. P8 is the first hard failure, but the false-pass chain starts when role, module, maintenance, and language semantics are weakened before materialization and then validated only against the weakened artifacts.

## Requirement Trace Matrix
| Requirement | RAW | P1 | P2 | P3 | P4 Input | Generated Source | Runtime | P5 | P6 | P8 | First Implementation Divergence | First Validation Miss |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Product language zh-CN | PRESERVED | PRESERVED | NOT_CHECKED | WEAKENED | WEAKENED | WEAKENED | LOST | CHECKED_AND_FALSE_PASSED | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | P3 | P4 |
| 客户 role | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | WEAKENED | WEAKENED | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | CHECKED_AND_FAILED | P2 | P2 |
| 运营员工 role | PRESERVED | WEAKENED | LOST | LOST | LOST | LOST | LOST | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | CHECKED_AND_FAILED | P1 | P1 |
| 经理 role | PRESERVED | LOST | LOST | LOST | LOST | LOST | LOST | REQUIREMENT_ALREADY_LOST | NOT_CHECKED | CHECKED_AND_FAILED | P1 | P1 |
| 管理员 role | PRESERVED | WEAKENED | LOST | LOST | LOST | LOST | LOST | REQUIREMENT_ALREADY_LOST | CHECKED_AND_FALSE_PASSED | CHECKED_AND_FAILED | P1 | P1 |
| Equipment module | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Rental Application module | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Rental Order module | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Return Workflow | PRESERVED | PRESERVED | LOST | LOST | LOST | PARTIAL | PARTIAL | REQUIREMENT_ALREADY_LOST | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Maintenance | PRESERVED | WEAKENED | LOST | LOST | LOST | LOST | LOST | REQUIREMENT_ALREADY_LOST | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Customer module | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Dashboard | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | P3 | P4 |
| Notification/Announcement | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | CHECKED_AND_FALSE_PASSED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Role-Based Navigation | PRESERVED | WEAKENED | LOST | LOST | LOST | LOST | LOST | CHECKED_AND_FALSE_PASSED | CHECKED_AND_FALSE_PASSED | CHECKED_AND_FAILED | P1 | P1 |
| Search/filter UX | PRESERVED | PRESERVED | WEAKENED | WEAKENED | WEAKENED | PARTIAL | PARTIAL | NOT_CHECKED | NOT_CHECKED | NOT_CHECKED | P2 | P2 |
| Chinese demo data | PRESERVED | WEAKENED | WEAKENED | WEAKENED | WEAKENED | WEAKENED | WEAKENED | NOT_CHECKED | NOT_CHECKED | NOT_CHECKED | P1 | P1 |
| Demo/non-production payment | PRESERVED | PRESERVED | PRESERVED | PRESERVED | PRESERVED | PRESERVED | PRESERVED | CHECKED_AND_PASSED | NOT_CHECKED | NOT_CHECKED | NONE | NONE |

## Module Materialization Matrix
| Module | Planned | Backend Generated | Frontend Generated | Route Generated | Navigation Generated | Runtime Reachable | Failure Class | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Equipment | CATALOG direct reuse plus generic extension | ManagedResource plus CatalogItem/CustomerRequirementsCatalogItemDetail | ResourcesView/ResourceDetailView/AdminTableView resources | /resources, /resources/:id, /admin/resources | 商品/Catalog surfaces for ROLE | yes, but generic | GENERIC_PLACEHOLDER | equipment number, brand, model, location, maintenance dates, CN statuses not first-class |
| Rental Application | mapped to CATALOG/ORDER; RESERVATION not applicable | Booking and Rental canonical endpoints | generic date forms on ResourceDetailView | no dedicated application route | none dedicated | partially through /api/rentals | GENERIC_PLACEHOLDER | application number/customer/project/site/status/review flow |
| Rental Order | ORDER generic | CustomerOrder and Rental | AccountCenter/AdminTable orders, resource order/rental forms | /account, /admin/orders | 订单/My Orders/Order Management | partial | GENERIC_PLACEHOLDER | approved app forms order, due date/actual return/deposit display/state semantics |
| Return Workflow | not concretely planned | Rental status transition only | no customer return request UI; admin has status action helper but no table route for rentals | none dedicated | none | backend only/partial | FRONTEND_ONLY_MISSING | customer return application and operator confirmation/status effects |
| Maintenance | TASK NOT_APPLICABLE; no maintenance concept | generic Task module code remains from template but module disabled/not generated as maintenance | generic TaskWorkspace/Admin tasks but TASK not applicable; no 维修保养 page | /tasks and /admin/tasks route exists but module guard disables task when configured | none for maintenance | no normal maintenance module | NOT_PLANNED | entire maintenance entity, records, status, responsible, equipment state coupling |
| Customer | IDENTITY generic | User/Role only | AccountCenter/Admin users | /account, /admin/users | 用户中心/Identity Surface only | partial | GENERIC_PLACEHOLDER | customer business profile, current/historical rentals, overdue summaries for ops |
| Dashboard | DASHBOARD generic | Dashboard runtimes generic | DashboardView generic charts | /admin | ROLE /admin | yes | GENERIC_PLACEHOLDER | equipment utilization/overdue/pending application/maintenance metrics |
| Notification/Announcement | CONTENT/NOTIFICATION_IN_APP generic | Announcement/InAppNotification | Home announcements, notifications views, admin content | /notifications,/admin/content | 通知/公告 | partial | GENERIC_PLACEHOLDER | domain-specific notification lifecycle examples not enforced |
| Role-Based Navigation | one ROLE | one role ROLE, one role1 account | generatedRolePolicy one account/landing | /admin only for ROLE | generic canonical navigation | role1 /admin only | GENERIC_PLACEHOLDER | 客户/运营员工/经理/管理员 separation and accounts |

## Role / Account Trace
| Role | Raw | P1 | P2 | P3 | P4/Auth Seed | Runtime/P6/P8 | First Divergence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 客户 | PRESERVED | PRESERVED as CUSTOMER | COLLAPSED to ROLE | ROLE only | role1/user123 | runtime=role1 can land /admin; no customer account; p6=not captured as 客户, only ROLE; p8=no owner1/customer smoke works | P2 |
| 运营员工 | PRESERVED | WEAKENED as OPERATOR/运营 | COLLAPSED to ROLE | ROLE only | none | runtime=none; p6=not captured; p8=no equivalent | P1 |
| 经理 | PRESERVED | LOST | LOST | LOST | none | runtime=none; p6=not captured; p8=none | P1 |
| 管理员 | PRESERVED | WEAKENED, only 2 capabilities | COLLAPSED to ROLE | ROLE only | none for ADMIN | runtime=ADMIN collector missing account; p6=MISSING_ROLE_ACCOUNT for ADMIN /admin; p8=admin1 smoke false | P1 |

## Global Failure Chain
1. Raw CN equipment rental requirements include four roles, maintenance, role navigation, Chinese UI, demo data, and domain workflows.
2. P1 preserved zh-CN but weakened roles and fragmented workflows; manager disappeared and maintenance lost 保养/entity detail.
3. P2 made the largest semantic drop: collapsed roles to one ROLE, mapped equipment/application/return/maintenance capabilities to generic CATALOG/ORDER, marked TASK/RESERVATION not applicable, and emitted no escapes.
4. P3 inherited the narrowed mapping, planned one role/account, left zh-CN mostly as metadata, and carried English generic terminology/demo entities.
5. P4 faithfully materialized the narrowed plan: generic canonical resources/orders/rentals/dashboard plus one thin CatalogItem extension and one role1 account.
6. P4 passed because its contract checked generated plan execution/runtime/build/planned-role evidence, not raw requirement coverage.
7. P5 passed because it validated the already-narrowed P1/P2/P3/P4 artifacts and source patterns, not raw semantic completeness.
8. P6 passed because only two collected pages entered the denominator; missing-role collector failures and broad English/generic UI did not become findings.
9. P8 failed because delivery smoke could not authenticate expected accounts; it also exposed stale pet-clinic smoke assumptions.

## Hard Diagnostic Gate Answers
- Did P1 preserve zh-CN? YES. P1 locale.primary=zh-CN and customerVisibleLanguages=[zh-CN].
- Did P2 preserve zh-CN? NO/NOT_CHECKED. P2 mapping artifact has no locale contract; it neither preserves nor enforces zh-CN.
- Did P3 turn zh-CN into executable work? PARTIAL. P3 writes DEC-LOCALE and locale metadata, but sourceRequirementIds is empty and terminology still keeps Equipment/Product/Order in English.
- Did P4 generate Chinese UI? PARTIAL/NO. appMeta is Chinese placeholder, but runtime P6 shows 64 unique English UI strings and generic Dashboard/Catalog/Orders text.
- Where did generic/English UI first survive? P3, in terminology/demoData and generic navigation intents; P4 then materialized it.
- Did P1 preserve Maintenance? PARTIAL. It captured 7 维修 capabilities but lost 保养 and concrete maintenance entity fields/statuses/responsible semantics.
- Did P2 preserve Maintenance? NO. P2 mapping has zero 维修/保养 hits and TASK is NOT_APPLICABLE.
- Did P3 plan Maintenance concretely? NO. customer-build-spec keeps TASK NOT_APPLICABLE and no maintenance domain/entity/route/account plan.
- What exactly did P4 generate for Maintenance? No maintenance module. Generic Task code exists from template, but no 维修保养 entity/route/nav/demo data; TASK is configured NOT_APPLICABLE.
- Why is Maintenance FAIL? The maintenance requirement has no concrete P2/P3 plan and no P4 generated maintenance entity, UI, route, demo data, or equipment-state coupling.
- Why did P4 still PASS? P4 verifies execution of its generated plan, runtime/build/policy evidence, and role evidence for planned roles. The plan no longer required Maintenance or four roles.
- Why did P5 not detect Maintenance? P5 validates P1 capability count and P2-enabled module expectations. Since TASK/Maintenance was already marked NOT_APPLICABLE and no maintenance expectation existed, it had no failing check.
- Did P5 have enough requirement evidence to detect it? PARTIAL. P5 loaded P1 capabilities with 维修 text, but its checks did not compare those capabilities against raw/P2/P4 semantic materialization.
- Were all four roles preserved? NO. Raw four roles became three P1 actors and then one P2/P3/P4 ROLE.
- Were all four role accounts planned? NO. P3 planned one ROLE demo account.
- Were all four accounts generated? NO. generatedRolePolicy and V13 seed only role1/user123.
- Why did P6 fail to collect 3 role contexts? The collector tried OWNER /resources, VET /tasks, and ADMIN /admin, but no enabled demo accounts existed for those roles.
- Were those contexts required? INCONCLUSIVE by artifact semantics; they were collector targets, but P6 aggregation only required at least one page and did not treat collectorFailures as findings.
- Did those failures affect P6 PASS? NO. P6 PASS aggregation used only collected pages and had zero findings.
- Can failed required contexts disappear from P6 denominator? YES in the observed implementation; collectorFailures are outside pages(ctx) and not converted to findings unless all pages are absent.
- Does P6 know UI must be Chinese? PARTIAL/NO. It has a generic customer-copy English word heuristic, but no requirement-aware zh-CN product-language denominator.
- Why did P6 accept English/generic UI? The English heuristic only checks a small word set and did not include many visible runtime words; generic/template copy was not forbidden for this CN domain.
- Did P8 discover a new problem or expose existing ones? PARTIAL_OWNER. It exposed role/account defects, but also used stale pet-clinic hardcoded smoke accounts.
- What is the earliest implementation divergence? P1 for role model/manager and demo-data preservation; P2 for module semantics including Maintenance; P3 for language executable plan.
- What is the earliest validation contract gap? P1/P2 pass contracts did not reject role/module semantic loss; for the next hardening experiment, target bounded multi-phase requirement coverage.
- Which single hardening should happen FIRST? D. BOUNDED_MULTI_PHASE_REQUIREMENT_COVERAGE_HARDENING.

## Status Integrity
- P4: TRUE_PASS_WITH_NARROW_CONTRACT - gaps: raw module coverage, raw role coverage, runtime product language, maintenance workflow/entity, role-specific navigation/accounts
- P5: TRUE_PASS_WITH_NARROW_CONTRACT - gaps: semantic comparison of P1 capability text to materialized modules, raw requirements not in denominator, runtime visible language coverage, not-applicable module challenge for maintenance/return
- P6: TRUE_PASS_WITH_NARROW_CONTRACT - gaps: collectorFailures not counted as findings, required-context denominator absent, product-language denominator absent, domain/template leakage vocabulary incomplete

## Verdict
Primary Architectural Root Cause = MULTI_PHASE_VALIDATION_COVERAGE_GAP
Architectural Owner = MULTIPLE
Recommended Next Experiment = D
Confidence = HIGH
