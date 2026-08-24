# SPEC_VALIDATION_CHECKLIST

## Required Documents

| Document | Present? | Pass? | Notes |
| --- | --- | --- | --- |
| CUSTOMER_SPEC.md | yes | yes | Customer facts, assumptions, unresolved items, and conflict captured |
| DOMAIN_SPEC.md | yes | yes | Complete entity model with media slots and constraints |
| ROLE_PERMISSION_MATRIX.md | yes | yes | Four roles preserved: MEMBER, CUSTOMER_SERVICE, COACH, ADMIN |
| WORKFLOW_SPEC.md | yes | yes | Main workflows defined; demo-safe ambiguity resolved by policy |
| UI_PROFILE.md | yes | yes | Uses existing Golden UI variants |
| PAGE_MAP.md | yes | yes | Covers member, customer service, coach, admin |
| ACCEPTANCE_TESTS.md | yes | yes | Includes negative cases and policy-derived demo behavior |
| TEMPLATE_FIT_REPORT.md | yes | yes | Fit/risk classification included |
| MODULE_SELECTION.md | yes | yes | Golden Master modules classified |
| customer-spec.yaml | yes | yes | Lightweight companion summary |

## Validation Gate

| Check | Pass? | Blocking? | Notes |
| --- | --- | --- | --- |
| Every role is defined | yes | yes | MEMBER, CUSTOMER_SERVICE, COACH, ADMIN |
| Every page has role access | yes | yes | Role-specific groups included |
| Every domain entity is defined | yes | yes | Includes infrastructure, reusable modules, customer domain |
| Every relationship is defined or explicitly unresolved | yes | yes | Key relationships and media owner slots defined |
| Important workflows have state transitions | yes | yes | Rental, coach booking, ticketing, wallet, forum, feedback, analytics |
| Permissions match role responsibilities | yes | yes | CUSTOMER_SERVICE and COACH not flattened |
| Unresolved items are explicitly marked | yes | yes | Remaining items are non-blocking future/product detail questions |
| Conflicts are explicitly marked | yes | yes | MyBatis-Plus vs Golden Master JPA handled as policy deviation |
| Terminology aliases are normalized | yes | yes | Chinese/user/customer aliases mapped |
| UI profile uses existing variants or marks `NEW_VARIANT_REQUIRED` | yes | yes | `outdoor`, `mega_overlay`, `hero_marketplace`, etc. |
| Module selection exists | yes | yes | Uses requested statuses |
| Critical customer requirements have acceptance scenarios | yes | yes | Policy-dependent cases marked unresolved |
| Assumptions are not represented as customer facts | yes | yes | Wallet/demo payment, Docker, scan behavior separated |
| Policy-resolved assumptions are marked `ASSUMED_BY_POLICY` | yes | yes | Demo wallet, display-only QR, local Docker/uploads, full demo refund |
| Human decisions are limited to material blockers | yes | yes | Human decision count is 0 |
| Media needs are mapped to entities and pages | yes | no | All image needs use MediaAsset slots |
| Docker persistence expectations are stated | yes | yes | Assumed via Golden Master MediaAsset/uploads volume |
| Technical requirements are normalized | yes | yes | MyBatis-Plus treated as soft technical preference/deviation by policy |

## Final Decision

| Decision | Value |
| --- | --- |
| Implementation readiness | `READY FOR IMPLEMENTATION` |
| Blocking unresolved items | none |
| Blocking conflicts | none |
| Human decision count | 0 |
| Reviewer | Requirement Compiler v1 validation run |
| Date | 2026-08-21 |

## Readiness Notes

The package is specification-complete and ready for a separate Conversion Agent to design/implement against the normalized package plus Golden Master documentation. Demo-safe ambiguities are resolved by Default Decision Policy and recorded in `DECISION_LOG.md`.
