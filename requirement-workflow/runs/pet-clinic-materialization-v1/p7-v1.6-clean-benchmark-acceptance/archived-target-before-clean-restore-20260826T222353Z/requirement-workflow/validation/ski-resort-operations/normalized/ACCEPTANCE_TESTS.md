# ACCEPTANCE_TESTS

## Scenarios

### AT-AUTH-001: Member Registration Requires Personal Information

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-AUTH-002 |
| Roles | MEMBER |
| Type | positive/negative |
| Status | REQUIRED |

Given a visitor opens registration, when they submit username, password, name, and phone, then a MEMBER account and MemberProfile are created. When name or phone is missing, then registration is rejected.

### AT-RBAC-001: Four Roles See Only Their Navigation

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-AUTH-001 |
| Roles | ADMIN, CUSTOMER_SERVICE, COACH, MEMBER |
| Type | negative |
| Status | REQUIRED |

Given users for all four roles, when each logs in, then the application displays only pages allowed in `PAGE_MAP.md`. A MEMBER must not access customer-service rental processing, a COACH must not manage equipment, and CUSTOMER_SERVICE must not access admin people CRUD unless also granted ADMIN.

### AT-EQUIPMENT-001: Customer Service Publishes Equipment With Media

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-EQUIPMENT-001, REQ-MEDIA-001 |
| Roles | CUSTOMER_SERVICE |
| Type | positive |
| Status | REQUIRED |

Given customer service has equipment management permission, when they create equipment with type, brand, specification, hourly price, stock, total quantity, deposit, status, and cover image, then the equipment is saved and visible to members when on shelf.

### AT-RENTAL-001: Member Rents Equipment Inside Venue Hours

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-001, REQ-RENTAL-002 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given equipment is on shelf and available and venue hours include the requested time, when the member submits an hourly rental order and pays rental amount plus deposit, then an electronic receipt is generated and the order becomes paid.

### AT-RENTAL-002: Rental Outside Venue Hours Is Rejected

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-001 |
| Roles | MEMBER |
| Type | negative |
| Status | REQUIRED |

Given venue opening hours are configured, when a member requests a rental period outside those hours, then the order is rejected and no wallet debit or inventory change occurs.

### AT-RENTAL-003: Pickup Starts Actual Rental Duration

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-004 |
| Roles | CUSTOMER_SERVICE |
| Type | positive |
| Status | REQUIRED |

Given a rental order is paid and the member presents the electronic receipt, when customer service marks the order as picked up, then `pickupAt` is recorded and actual rental duration starts at that time.

### AT-RENTAL-004: Return And Deposit Refund Are Recorded

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-004, REQ-WALLET-002 |
| Roles | CUSTOMER_SERVICE |
| Type | positive |
| Status | REQUIRED |

Given a rental order is picked up, when customer service records return and enters deposit refund amount and remark, then return time, equipment info, refund ledger, and remark are persisted.

### AT-RENTAL-005: Oversold Equipment Is Prevented

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-004 |
| Roles | MEMBER |
| Type | negative |
| Status | REQUIRED |

Given active paid/picked-up rental orders consume all available equipment stock for a period, when another member attempts to rent the same equipment for that period, then the request is rejected and stock remains non-negative.

### AT-COACH-001: Member Filters Coaches By Level

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-COACH-002 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given active coaches exist with beginner, intermediate, and advanced levels, when the member filters by one level, then only matching coaches are shown.

### AT-COACH-002: Coach Slot Cannot Be Double Booked

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-COACH-003 |
| Roles | MEMBER |
| Type | negative |
| Status | REQUIRED |

Given a coach schedule slot already has an active paid booking, when another member attempts to book the same slot, then the request is rejected and no second active booking is created.

### AT-COACH-003: Cancelled Coach Booking Releases Slot And Refunds Appointment Deposit

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-COACH-004, REQ-WALLET-002 |
| Roles | MEMBER |
| Type | positive policy-derived |
| Status | ASSUMED_BY_POLICY |

Given a member has a paid coach booking, when they cancel it before course completion, then the slot returns to available and the appointment deposit is fully refunded to the demo wallet with a refund ledger entry.

### AT-COACH-004: Coach Marks Course Complete

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-COACH-007 |
| Roles | COACH |
| Type | positive |
| Status | REQUIRED |

Given a coach has an assigned paid booking, when the course is completed and the coach marks it complete, then the booking completion status is visible in the member order detail and coach workload history.

### AT-TICKET-001: Ticket Capacity Prevents Overselling

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-TICKET-001, REQ-TICKET-002 |
| Roles | MEMBER |
| Type | negative |
| Status | REQUIRED |

Given a ticket product has reached its ticket count limit, when a member attempts to buy another ticket, then purchase is rejected and no wallet debit occurs.

### AT-TICKET-002: Paid Ticket Displays QR Or Barcode Voucher

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-TICKET-003 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given a member successfully pays for a ticket order, when they open ticket order details, then a unique QR code or barcode voucher is displayed using a safe demo payload. No scanner/check-in workflow is required unless explicitly added later.

### AT-WALLET-001: Wallet Ledger Captures Recharge, Payment, And Refunds

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-WALLET-001, REQ-WALLET-002 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given a member uses the demo internal wallet to recharge, pay for a ticket, pay a coach booking, pay a rental/deposit, receive a coach cancellation refund, and receive a rental deposit refund, when they view wallet history, then amount flow, payment records, recharge records, refund records, deposit refund records, timestamps, business references, and refund remarks are visible.

### AT-WALLET-002: Recharge Simulation Increases Demo Wallet Balance

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-WALLET-001 |
| Roles | MEMBER |
| Type | positive policy-derived |
| Status | ASSUMED_BY_POLICY |

Given a member has a wallet balance, when they perform a demo recharge, then the wallet balance increases and a recharge transaction is recorded without external payment provider integration.

### AT-RENTAL-006: Member Return Initiation Requires Service Confirmation

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-004 |
| Roles | MEMBER, CUSTOMER_SERVICE |
| Type | positive policy-derived |
| Status | ASSUMED_BY_POLICY |

Given a rental order is picked up, when the member indicates the equipment is being returned, then the order may show a return-pending state. When customer service confirms the return, then final return time, duration, overdue state, refundable deposit amount, refund remark, and wallet ledger are recorded.

### AT-FORUM-001: Member Creates Forum Post With Image And Interaction

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-FORUM-001, REQ-FORUM-002 |
| Roles | MEMBER |
| Type | positive |
| Status | REQUIRED |

Given a member is logged in, when they create a text post with images and other members comment, reply, and like, then the post, images, comments, replies, received replies, and likes are visible according to ownership.

### AT-FEEDBACK-001: Customer Service Replies To Feedback With Image

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-FEEDBACK-001, REQ-FEEDBACK-003 |
| Roles | MEMBER, CUSTOMER_SERVICE |
| Type | positive |
| Status | REQUIRED |

Given a member submits a feedback issue with optional image, when customer service replies with text and image, then the member can view processing result/reply.

### AT-MEDIA-001: Uploaded Business Media Persists After Restart

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-MEDIA-001, REQ-NFR-005 |
| Roles | CUSTOMER_SERVICE, ADMIN |
| Type | positive |
| Status | REQUIRED |

Given customer service uploads venue, equipment, coach, forum, or feedback media, when the Docker stack restarts, then the MediaAsset metadata and uploaded file URLs still resolve.

### AT-DASHBOARD-001: Admin Dashboard Shows Required Ski Metrics

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-ADMIN-004 |
| Roles | ADMIN |
| Type | positive |
| Status | REQUIRED |

Given rental, ticket, equipment, and wallet data exist, when admin opens dashboard, then it shows equipment rental quantity, ticket purchase quantity, total equipment, rented equipment, remaining equipment, ticket sales amount trend, and rental amount bar chart.

### AT-NFR-001: Performance Target

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-NFR-001, REQ-NFR-002 |
| Roles | all |
| Type | non-functional |
| Status | REQUIRED |

Given representative data and 100+ concurrent online users, when common list/detail/order operations are exercised, then target response time remains <= 2 seconds or bottlenecks are documented for optimization.

## Traceability Summary

| Requirement ID | Covered By Acceptance Tests | Missing Coverage? |
| --- | --- | --- |
| REQ-AUTH-001 | AT-RBAC-001 | no |
| REQ-AUTH-002 | AT-AUTH-001 | no |
| REQ-EQUIPMENT-001 | AT-EQUIPMENT-001 | no |
| REQ-RENTAL-001 | AT-RENTAL-001, AT-RENTAL-002 | no |
| REQ-RENTAL-004 | AT-RENTAL-003, AT-RENTAL-004, AT-RENTAL-005 | no |
| REQ-COACH-003 | AT-COACH-002 | no |
| REQ-COACH-004 | AT-COACH-003 | no |
| REQ-TICKET-002 | AT-TICKET-001 | no |
| REQ-TICKET-003 | AT-TICKET-002 | no; display-only credential by policy |
| REQ-WALLET-001 | AT-WALLET-001, AT-WALLET-002 | no |
| REQ-FORUM-001 | AT-FORUM-001 | no |
| REQ-FEEDBACK-001 | AT-FEEDBACK-001 | no |
| REQ-MEDIA-001 | AT-MEDIA-001 | no |
| REQ-ADMIN-004 | AT-DASHBOARD-001 | no |
| REQ-NFR-001 | AT-NFR-001 | no |
