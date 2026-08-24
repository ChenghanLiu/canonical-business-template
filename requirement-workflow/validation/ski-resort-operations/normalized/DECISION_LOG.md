# DECISION_LOG

## DEC-001: System Mode

| Field | Value |
| --- | --- |
| Source ambiguity | Requirement is academic/demo-like and does not explicitly request production delivery. |
| Policy rule | Default system mode is `DEMO_SHOWCASE`. |
| Chosen behavior | Build a complete local demo/showcase system with persistent data and realistic workflows. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No cloud, Kubernetes, production identity, or enterprise infrastructure required. |

## DEC-002: Payment And Recharge

| Field | Value |
| --- | --- |
| Source ambiguity | Source requires online payment, recharge, refunds, deposits, and account balance but names no provider. |
| Policy rule | Unspecified payment provider -> `DEMO_INTERNAL_WALLET`. |
| Chosen behavior | Use persistent wallet balance, simulated recharge, debit, refund, deposit charge/refund, transaction ledger, timestamps, and business references. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No Stripe, PayPal, Alipay, WeChat Pay, banking API, or real card processing. |

## DEC-003: Coach Booking Refund

| Field | Value |
| --- | --- |
| Source ambiguity | Source says appointment deposit is refunded on cancellation but gives no partial-refund or deadline rule. |
| Policy rule | Cancel -> refund without partial rules -> `FULL_DEMO_REFUND`. |
| Chosen behavior | Eligible member cancellation releases the coach slot and fully refunds the appointment deposit to demo wallet. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No production cancellation-fee engine required. |

## DEC-004: QR / Barcode Credential

| Field | Value |
| --- | --- |
| Source ambiguity | Source requires QR/barcode voucher and entry by code, but no scanner, check-in role, gate integration, or validation terminal. |
| Policy rule | Unspecified QR validation -> `DISPLAY_ONLY_CREDENTIAL`. |
| Chosen behavior | Generate and display QR/barcode with safe internal order/ticket payload. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No scanner/check-in/access-control module required. |

## DEC-005: Media Storage

| Field | Value |
| --- | --- |
| Source ambiguity | Source requires multiple uploads/images but no cloud storage. |
| Policy rule | Default media -> `LOCAL_DOCKER_PERSISTENT_UPLOAD` using `MediaAsset`. |
| Chosen behavior | Use MediaAsset slots, local uploads volume, preview, replace/remove, and placeholder-first UI. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No S3/CDN/external DAM required. |

## DEC-006: Notifications

| Field | Value |
| --- | --- |
| Source ambiguity | Source expects users to receive replies/statuses but does not request SMS/email/push. |
| Policy rule | Vague notification/status -> `IN_APP_NOTIFICATION_OR_STATUS`. |
| Chosen behavior | Show feedback replies, order statuses, forum replies, and results in relevant pages/account center. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No SMS/email/push provider integration. |

## DEC-007: Authentication

| Field | Value |
| --- | --- |
| Source ambiguity | Source requires account/password login but no external identity provider. |
| Policy rule | Default auth -> `GOLDEN_MASTER_AUTH`. |
| Chosen behavior | Reuse username/password, BCrypt, JWT, database roles/permissions. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No OAuth, SSO, MFA, or social login. |

## DEC-008: Role Modeling

| Field | Value |
| --- | --- |
| Source ambiguity | CUSTOMER_SERVICE and COACH are both employee-like, but workflows differ. |
| Policy rule | Distinct customer business roles remain distinct when workflows differ. |
| Chosen behavior | Keep MEMBER, CUSTOMER_SERVICE, COACH, and ADMIN as separate roles using Golden Master RBAC. |
| Status | REQUIRED |
| Implementation impact | Role seeds and permission mappings must preserve all four business roles. |

## DEC-009: Deployment

| Field | Value |
| --- | --- |
| Source ambiguity | Source specifies frontend/backend separation and MySQL but no deployment packaging. |
| Policy rule | Default deployment -> `LOCAL_DOCKER_COMPOSE`. |
| Chosen behavior | Source code, Docker Compose, MySQL, backend container, frontend/Nginx container, DB volume, uploads volume. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No cloud/Kubernetes/load balancer requirement. |

## DEC-010: Performance

| Field | Value |
| --- | --- |
| Source ambiguity | Source says response <= 2s and 100+ online users but no production scaling technology. |
| Policy rule | Demo performance -> indexes, pagination, bounded queries, avoid obvious N+1 issues. |
| Chosen behavior | Implement proportionate local performance optimization and test coverage. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No Redis/Kafka/microservices/distributed cache by default. |

## DEC-011: Rental Overtime

| Field | Value |
| --- | --- |
| Source ambiguity | Source says overdue should deduct corresponding amount from deposit, but also says customer service manually fills returned deposit amount and remark. |
| Policy rule | Explicit staff manual refund behavior overrides invented formula. |
| Chosen behavior | System calculates/displays actual duration and overdue state where possible; CUSTOMER_SERVICE enters refundable deposit amount and remark; demo wallet refund ledger is recorded. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No automatic overtime fee formula is required for readiness. |

## DEC-012: Return Responsibility

| Field | Value |
| --- | --- |
| Source ambiguity | Source says member returns equipment and customer service manages return status. |
| Policy rule | Conservative return responsibility for ski requirement. |
| Chosen behavior | MEMBER may initiate/indicate return in UI; CUSTOMER_SERVICE is authoritative for final confirmation, duration, overdue handling, and deposit refund. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | Conversion Agent can implement return-pending plus service-confirmed final state. |

## DEC-013: MyBatis-Plus vs JPA/Flyway

| Field | Value |
| --- | --- |
| Source ambiguity | Source names MyBatis-Plus in academic architecture text, but does not say it is mandatory or inspected. |
| Policy rule | Soft technical preference -> prefer Golden Master and document `IMPLEMENTATION_DEVIATION_BY_POLICY`. |
| Chosen behavior | Keep Golden Master JPA/Flyway architecture. |
| Status | IMPLEMENTATION_DEVIATION_BY_POLICY |
| Implementation impact | No template rewrite; document deviation in fit report and specs. |

## DEC-014: Ticket Check-In

| Field | Value |
| --- | --- |
| Source ambiguity | "凭码入场" can imply entry by credential, but no check-in operator/system is specified. |
| Policy rule | Display-only credential unless scanning/check-in explicitly required. |
| Chosen behavior | Ticket page displays QR/barcode voucher; physical entry can be demonstrated visually. |
| Status | ASSUMED_BY_POLICY |
| Implementation impact | No TicketCheckIn entity/module required. |
