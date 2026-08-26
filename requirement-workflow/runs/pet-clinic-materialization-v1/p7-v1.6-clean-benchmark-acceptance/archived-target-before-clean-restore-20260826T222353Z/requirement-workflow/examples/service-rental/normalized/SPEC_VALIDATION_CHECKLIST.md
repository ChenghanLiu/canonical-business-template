# SPEC_VALIDATION_CHECKLIST

## Required Documents

| Document | Present? | Pass? | Notes |
| --- | --- | --- | --- |
| CUSTOMER_SPEC.md | yes | yes |  |
| DOMAIN_SPEC.md | yes | partial | Booking refund rules unresolved |
| ROLE_PERMISSION_MATRIX.md | yes | partial | Staff scope unresolved |
| WORKFLOW_SPEC.md | yes | partial | Refund rule unresolved |
| UI_PROFILE.md | yes | yes | Uses existing variants |
| PAGE_MAP.md | yes | yes |  |
| ACCEPTANCE_TESTS.md | yes | partial | Add refund tests after resolution |
| TEMPLATE_FIT_REPORT.md | yes | yes |  |
| MODULE_SELECTION.md | yes | yes |  |
| customer-spec.yaml | yes | yes | Companion summary present |

## Validation Gate

| Check | Pass? | Blocking? | Notes |
| --- | --- | --- | --- |
| Every role is defined | yes | yes |  |
| Every page has role access | yes | yes |  |
| Every domain entity is defined | partial | yes | Category fields need expansion |
| Every relationship is defined or explicitly unresolved | yes | yes |  |
| Important workflows have state transitions | yes | yes |  |
| Permissions match role responsibilities | partial | yes | Staff scope unresolved |
| Unresolved items are explicitly marked | yes | yes |  |
| Conflicts are explicitly marked | yes | yes | None found |
| UI profile exists | yes | yes | Existing variants only |
| Module selection exists | yes | yes |  |
| Critical requirements have acceptance scenarios | partial | yes | Refund missing |
| No silent contradictions | yes | yes |  |

## Final Decision

| Decision | Value |
| --- | --- |
| Implementation readiness | `NOT READY FOR IMPLEMENTATION` |
| Blocking unresolved items | UNR-001 refund rules; UNR-PERM-001 staff scope |
| Blocking conflicts | none |
