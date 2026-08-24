# Canonical Mapping Template

Use this artifact when converting customer requirements into the canonical superset.

| Customer Concept | Canonical Module | Customer Label | Status Labels | Actions | Roles | Permissions | Domain Extensions | Media Slots | UI Surfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Boarding Reservation | RESERVATION | Bookings | `PENDING` -> Pending Review; `APPROVED` -> Confirmed; `ACTIVE` -> Checked In; `COMPLETED` -> Checked Out | CREATE, APPROVE, REJECT, ACTIVATE, COMPLETE, CANCEL | MEMBER, CARE_STAFF, ADMIN | RESERVATION_CREATE, RESERVATION_READ_OWN, RESERVATION_READ_ALL, RESERVATION_APPROVE, RESERVATION_ACTIVATE, RESERVATION_COMPLETE, RESERVATION_CANCEL_OWN, RESERVATION_CANCEL_ALL | Pet, BoardingRoom, BoardingStayDetail | optional attachment | customer create/my bookings; admin queue/detail/actions |
| Room | CATALOG | Rooms | `ACTIVE` -> Available; `INACTIVE` -> Hidden | CREATE, VIEW, UPDATE, DELETE | ADMIN | CATALOG_READ, CATALOG_MANAGE | BoardingRoomDetail | COVER, GALLERY | public listing/detail; admin manager/editor |

Internal names remain stable. Customer-facing labels, route copy, status text, and page titles come from mapping/configuration.

