# ROLE_PERMISSION_MATRIX

| Capability | Description | ADMIN | STAFF | MEMBER | VISITOR | Data Scope | Workflow Action? | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUTH_LOGIN | Sign in | yes | yes | yes | no | OWN | no | REQ-AUTH-001 | REQUIRED |
| AUTH_REGISTER | Self-register as member | no | no | yes | yes | OWN | no | REQ-AUTH-002 | REQUIRED |
| EQUIPMENT_READ | Browse equipment | yes | yes | yes | yes | ALL/public | no | REQ-EQUIPMENT-001 | REQUIRED |
| EQUIPMENT_MANAGE | Create/edit/delete equipment | yes | no | no | no | ALL | yes | REQ-EQUIPMENT-002 | REQUIRED |
| MEDIA_MANAGE | Upload/delete/select media | yes | no | no | no | ALL | yes | REQ-MEDIA-001 | REQUIRED |
| BOOKING_CREATE | Create booking | no | no | yes | no | OWN | yes | REQ-BOOKING-001 | REQUIRED |
| BOOKING_CANCEL_OWN | Cancel eligible own booking | no | no | yes | no | OWN | yes | REQ-BOOKING-002 | REQUIRED |
| BOOKING_PICKUP_CONFIRM | Confirm pickup | yes | yes | no | no | ALL | yes | REQ-BOOKING-005 | REQUIRED |
| BOOKING_RETURN_CONFIRM | Confirm return | yes | yes | no | no | ALL | yes | REQ-BOOKING-006 | REQUIRED |
| FEEDBACK_CREATE | Submit feedback | no | no | yes | no | OWN | no | REQ-FEEDBACK-001 | REQUIRED |

## Permission Open Questions

| ID | Capability | Issue | Affected Roles | Status |
| --- | --- | --- | --- | --- |
| UNR-PERM-001 | BOOKING_VIEW_ALL | Whether Staff scope should be ALL or ASSIGNED is not specified | STAFF | UNRESOLVED |
