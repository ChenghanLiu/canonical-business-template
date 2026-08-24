# ACCEPTANCE_TESTS

### AT-AUTH-001: Member Can Register And Log In

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-AUTH-001, REQ-AUTH-002 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given:

- a visitor has valid registration information

When:

- the visitor registers and logs in

Then:

- a member account is created
- the member can access account pages

### AT-BOOKING-001: Member Creates Booking When Stock Is Available

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-BOOKING-001, REQ-BOOKING-003 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given:

- equipment is active
- requested quantity is available

When:

- the member creates a booking

Then:

- the booking is created
- inventory availability remains non-negative

### AT-BOOKING-002: Double Booking Is Rejected

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-BOOKING-003, REQ-BOOKING-004 |
| Roles | MEMBER |
| Type | negative |
| Status | REQUIRED |

Given:

- active bookings already consume all available stock

When:

- another member attempts to book the same equipment for the same period

Then:

- the request is rejected
- no duplicate booking is created
- inventory remains non-negative

### AT-MEDIA-001: Uploaded Equipment Images Persist

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-MEDIA-001, REQ-NFR-002 |
| Roles | ADMIN |
| Type | positive |
| Status | REQUIRED |

Given:

- an admin uploads an equipment cover image

When:

- the Docker stack restarts

Then:

- the uploaded image metadata and file remain available
- the equipment page still resolves the image

## Traceability Summary

| Requirement ID | Covered By Acceptance Tests | Missing Coverage? |
| --- | --- | --- |
| REQ-AUTH-001 | AT-AUTH-001 | no |
| REQ-BOOKING-003 | AT-BOOKING-001, AT-BOOKING-002 | no |
| REQ-MEDIA-001 | AT-MEDIA-001 | no |
