# CUSTOMER_SPEC

## Requirement Status Legend

| Status | Meaning |
| --- | --- |
| `REQUIRED` | Direct customer fact. |
| `ASSUMED` | Explicit implementation assumption. |
| `ASSUMED_BY_POLICY` | Ambiguity resolved by Default Decision Policy. |
| `OPTIONAL` | Non-mandatory capability. |
| `UNRESOLVED` | Missing or ambiguous requirement. |
| `HUMAN_DECISION_REQUIRED` | Material decision required before implementation. |
| `CONFLICT` | Contradictory source statements. |
| `IMPLEMENTATION_DEVIATION_BY_POLICY` | Soft technical preference documented, Golden Master retained. |

## System Overview

| Field | Value | Status | Evidence / Source |
| --- | --- | --- | --- |
| System name |  |  |  |
| Category |  |  |  |
| Business purpose |  |  |  |
| Primary users |  |  |  |
| Deployment model | Docker local deployment |  |  |
| Explicit technical constraints |  |  |  |

## Execution Policy

| Policy | Value | Status | Notes |
| --- | --- | --- | --- |
| systemMode | DEMO_SHOWCASE | ASSUMED_BY_POLICY | Override only when explicitly requested. |
| paymentMode | DEMO_INTERNAL_WALLET | ASSUMED_BY_POLICY | No real payment provider unless required. |
| credentialMode | DISPLAY_ONLY_CREDENTIAL | ASSUMED_BY_POLICY | No scanner/check-in unless required. |
| storageMode | LOCAL_DOCKER_PERSISTENT_UPLOAD | ASSUMED_BY_POLICY | Use MediaAsset and uploads volume. |
| notificationMode | IN_APP_NOTIFICATION_OR_STATUS | ASSUMED_BY_POLICY | No external SMS/email by default. |
| authMode | GOLDEN_MASTER_AUTH | ASSUMED_BY_POLICY | Username/password, JWT, RBAC. |

## Terminology Dictionary

| Canonical Term | Aliases | Meaning | Status |
| --- | --- | --- | --- |
|  |  |  |  |

## Roles

| Role Code | Display Name | Purpose | Account Creation Model | Main Capabilities | Data Scope | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADMIN |  |  |  |  | ALL |  |  |

## Modules

| Module | Required / Optional / Disabled | Involved Roles | Major Actions | Dependencies | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

## Non-Functional Requirements

| Requirement ID | Area | Requirement | Target | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| REQ-NFR-001 | Deployment | Docker local deployment |  |  |  |
| REQ-NFR-002 | Performance |  |  |  |  |
| REQ-NFR-003 | Concurrency |  |  |  |  |
| REQ-NFR-004 | Browser / Platform |  |  |  |  |
| REQ-NFR-005 | Security |  |  |  |  |
| REQ-NFR-006 | Persistence |  |  |  |  |

## Assumptions

| ID | Assumption | Reason | Impact | Needs Approval |
| --- | --- | --- | --- | --- |
| ASM-001 |  |  |  | yes |

## Unresolved Items

| ID | Question | Affected Area | Blocking? | Notes |
| --- | --- | --- | --- | --- |
| UNR-001 |  |  |  |  |

## Human Decisions Required

| ID | Decision Needed | Why It Blocks | Options | Status |
| --- | --- | --- | --- | --- |
| HDR-001 |  |  |  | HUMAN_DECISION_REQUIRED |

## Conflicts

| ID | Statement A | Statement B | Affected Area | Resolution Status |
| --- | --- | --- | --- | --- |
| CON-001 |  |  |  | UNRESOLVED |
