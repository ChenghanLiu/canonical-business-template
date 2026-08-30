# P5 Validation Result

Status: **PASS**
Validator Version: `1.5`
Project: `/Users/liuchenghan/Desktop/canonical-workflow-benchmarks/corporate-training-certification-cold-start-v2/customer-role-nav-rematerialized`

## Summary

| Metric | Value |
| --- | ---: |
| checksRun | 12 |
| checksSkipped | 4 |
| findingCount | 0 |
| blockerCount | 0 |
| highCount | 0 |
| mediumCount | 0 |
| lowCount | 0 |
| infoCount | 0 |
| actionableFindingCount | 0 |
| upstreamEscalationCount | 0 |
| customerRepairFindingCount | 0 |
| environmentBlockerCount | 0 |

## Checks

| Check | Category | Status | Summary |
| --- | --- | --- | --- |
| `P5-ENVIRONMENT` | RUNTIME | PASS | Environment preflight complete |
| `P5-INPUTS` | RUNTIME | PASS | All required inputs are present |
| `P5-REQ-INVENTORY` | REQUIREMENT_TRACEABILITY | PASS | Legacy atom inventory skipped because Semantic Blueprint is authoritative |
| `P5-BLUEPRINT-CONTRACT` | REQUIREMENT_TRACEABILITY | PASS | Semantic Blueprint capability and role-fidelity contract checked |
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

No findings.

## Repair Routing

Repair handoff YAML: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/third-domain-corporate-training-certification-v2-role-nav-continuation/p5/repair-handoff.yaml`
Repair handoff JSON: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/third-domain-corporate-training-certification-v2-role-nav-continuation/p5/repair-handoff.json`

## Environment

- workspaceFreeBytes: `4269203456`
- workspaceFreePercent: `1.7418`
- dockerAvailable: `False`
- backendHealthPrefightStatus: `0`
- customerFunctionalChangesByP5: `0`

Next Recommended Phase: `P6`
