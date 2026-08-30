# P5 Validation Result

Status: **BLOCKED**
Validator Version: `1.4`
Project: `/Users/liuchenghan/Desktop/canonical-workflow-benchmarks/corporate-training-certification-cold-start-v2/customer`

## Summary

| Metric | Value |
| --- | ---: |
| checksRun | 15 |
| checksSkipped | 1 |
| findingCount | 1 |
| blockerCount | 1 |
| highCount | 0 |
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
| `P5-BLUEPRINT-CONTRACT` | REQUIREMENT_TRACEABILITY | BLOCKED_ENVIRONMENT | Check crashed |
| `P5-MODULES` | MODULE_COMPLETENESS | PASS | Module completeness checked |
| `P5-ROLES` | ROLE_IDENTITY | PASS | Role identity checked |
| `P5-IDENTITY` | CUSTOMER_IDENTITY | PASS | Customer identity checked |
| `P5-ROUTES` | ROUTE_WIRING | PASS | Route wiring checked |
| `P5-RUNTIME-HEALTH` | RUNTIME | PASS | Runtime health endpoints reachable |
| `P5-AUTH` | AUTHORIZATION | PASS | Authentication probes complete |
| `P5-AUTHZ` | AUTHORIZATION | PASS | Representative authorization probes complete |
| `P5-LOCALIZATION` | LOCALIZATION | PASS | Localization scan complete |
| `P5-MEDIA` | MEDIA_WIRING | PASS | Media wiring checked |
| `P5-ANALYTICS` | ANALYTICS | PASS | Analytics checked |
| `P5-BUILDS` | BUILD | PASS | Build commands skipped by read-only default; enable with --run-builds |
| `P5-DELIVERY` | DELIVERY | SKIPPED_NOT_APPLICABLE | Delivery sanitizer skipped: manifest is P8/delivery-phase owned |

## Findings

| ID | Severity | Category | Title | Repair Scope |
| --- | --- | --- | --- | --- |
| `P5-BLUEPRINT-CONTRACT-D97D1966` | BLOCKER | REQUIREMENT_TRACEABILITY | P5 check crashed | P4_FRAMEWORK |

### P5-BLUEPRINT-CONTRACT-D97D1966 - P5 check crashed

Check P5-BLUEPRINT-CONTRACT raised an unexpected exception.

- Expected: -
- Actual: -
- Suggested repair class: `FRAMEWORK_HARDENING_REQUIRED`
- Evidence:
  - `{'type': 'VALIDATOR', 'source': 'P5-BLUEPRINT-CONTRACT', 'actual': 'AttributeError("\'str\' object has no attribute \'get\'",)'}`


## Repair Routing

Repair handoff YAML: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/third-domain-corporate-training-certification-cold-start-v2/p5-round-0/repair-handoff.yaml`
Repair handoff JSON: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/third-domain-corporate-training-certification-cold-start-v2/p5-round-0/repair-handoff.json`

## Environment

- workspaceFreeBytes: `331878400`
- workspaceFreePercent: `0.1354`
- dockerAvailable: `True`
- backendHealthPrefightStatus: `200`
- customerFunctionalChangesByP5: `0`

Next Recommended Phase: `P4/P5_ENVIRONMENT_RETRY`
