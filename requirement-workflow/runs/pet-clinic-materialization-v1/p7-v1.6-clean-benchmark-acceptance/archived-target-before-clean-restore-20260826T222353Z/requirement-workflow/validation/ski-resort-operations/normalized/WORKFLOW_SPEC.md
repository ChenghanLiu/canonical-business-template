# WORKFLOW_SPEC

## Workflow: Member Equipment Rental

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-RENTAL-001, REQ-RENTAL-002, REQ-RENTAL-004 |
| Initiator | MEMBER |
| Participating Roles | MEMBER, CUSTOMER_SERVICE |
| Related Entities | SkiEquipment, RentalOrder, Wallet, WalletTransaction, VenueInfo |
| Source Status | REQUIRED |
| Evidence | Equipment rental and customer service rental order management |

### Preconditions

| ID | Condition | Status |
| --- | --- | --- |
| PRE-RENTAL-001 | Member is authenticated | REQUIRED |
| PRE-RENTAL-002 | Equipment is on shelf and has available inventory | REQUIRED |
| PRE-RENTAL-003 | Requested rental time is hourly and inside venue opening hours | REQUIRED |
| PRE-RENTAL-004 | Member has sufficient demo wallet balance for rental amount plus deposit | ASSUMED_BY_POLICY |

### State Transitions

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| none | submit rental order | MEMBER | created | yes | inventory available, within opening hours | REQUIRED |
| created | pay rental + deposit | MEMBER | paid | yes | payment succeeds | REQUIRED |
| paid | mark picked up | CUSTOMER_SERVICE | picked_up | yes | electronic receipt presented | REQUIRED |
| picked_up | process extension | CUSTOMER_SERVICE | picked_up | yes | new planned end valid | REQUIRED |
| picked_up | record return | CUSTOMER_SERVICE | returned | yes | equipment returned | REQUIRED |
| returned | refund deposit/close | CUSTOMER_SERVICE | closed | yes | refund amount and remark recorded | REQUIRED |
| paid | cancel before pickup | MEMBER or CUSTOMER_SERVICE | canceled/refunded | yes | full demo refund unless later overridden | ASSUMED_BY_POLICY |

### Side Effects And Invariants

| Event | Side Effect | Invariant | Status |
| --- | --- | --- | --- |
| pay rental + deposit | demo wallet debit and payment ledger | no negative wallet unless allowed | ASSUMED_BY_POLICY |
| mark picked up | actual rental duration starts at pickupAt | pickupAt immutable after set unless admin correction | REQUIRED |
| return | returnedAt recorded with equipment info | return time after pickup | REQUIRED |
| close | staff-entered deposit refund amount, remark, and demo wallet ledger | no double refund | REQUIRED |
| create/pay | reserve or reduce inventory | inventory non-negative | REQUIRED |

### Unresolved Rental Rules

| ID | Issue | Status |
| --- | --- | --- |
| DEC-RENTAL-001 | No automatic overtime fee formula; system displays duration/overdue state and CUSTOMER_SERVICE enters refundable deposit amount/remark | ASSUMED_BY_POLICY |
| DEC-RENTAL-002 | MEMBER may indicate return in UI if useful; CUSTOMER_SERVICE final confirmation is authoritative | ASSUMED_BY_POLICY |

## Workflow: Coach Booking

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-COACH-003, REQ-COACH-004, REQ-COACH-007 |
| Initiator | MEMBER |
| Participating Roles | MEMBER, CUSTOMER_SERVICE, COACH |
| Related Entities | CoachProfile, CoachScheduleSlot, CoachBooking, Wallet |
| Source Status | REQUIRED |
| Evidence | Coach appointment and coach schedule requirements |

### State Transitions

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| available slot | select slot and submit appointment | MEMBER | created booking / slot held | yes | slot available, coach active | REQUIRED |
| created | pay appointment amount | MEMBER | paid / slot booked | yes | wallet/demo payment succeeds | REQUIRED |
| paid | cancel booking | MEMBER | canceled/refunded / slot available | yes | full demo refund of appointment deposit unless later overridden | ASSUMED_BY_POLICY |
| paid | cancel/refund booking | CUSTOMER_SERVICE | canceled/refunded / slot available | yes | service action | REQUIRED |
| paid | mark course complete | COACH | completed | yes | coach owns assigned slot | REQUIRED |

### Concurrency Constraints

| Constraint | Enforcement Expectation | Status |
| --- | --- | --- |
| Same coach slot cannot be booked by multiple members | unique active booking for slot and transaction/locking | REQUIRED |
| Canceled slot becomes available | atomic cancellation updates booking, slot, refund ledger | REQUIRED |
| No double refund | wallet transaction idempotency/status guard | REQUIRED |

### Unresolved Coach Rules

| ID | Issue | Status |
| --- | --- | --- |
| DEC-COACH-001 | Appointment payment is treated as appointment deposit in demo wallet | ASSUMED_BY_POLICY |
| DEC-COACH-002 | Eligible member cancellation gives full demo refund and releases slot | ASSUMED_BY_POLICY |
| UNR-010 | Whether customer service can modify coach schedule after bookings exist is a future policy detail; implementation can restrict edits on booked slots | ASSUMED_BY_POLICY |

## Workflow: Ticket Purchase

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-TICKET-001, REQ-TICKET-002, REQ-TICKET-003 |
| Initiator | MEMBER |
| Participating Roles | MEMBER, CUSTOMER_SERVICE |
| Related Entities | TicketProduct, TicketOrder, Wallet |
| Source Status | REQUIRED |
| Evidence | Venue ticket purchase and service ticket management |

### State Transitions

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| on_sale ticket | submit ticket order | MEMBER | created | yes | requested quantity <= remaining capacity | REQUIRED |
| created | pay amount | MEMBER | paid | yes | payment succeeds and capacity remains | REQUIRED |
| paid | generate/display QR/barcode | system | paid | yes | voucherCode generated | REQUIRED |
| paid | display QR/barcode | system | paid | yes | display-only credential | ASSUMED_BY_POLICY |
| paid | mark used/check in | none | n/a | no | no scanning/check-in workflow required by policy | ASSUMED_BY_POLICY |
| paid | cancel/refund | CUSTOMER_SERVICE | refunded/canceled | yes | full demo refund unless later explicit rule overrides | ASSUMED_BY_POLICY |

### Invariants

| Invariant | Applies To | Requirement IDs | Status |
| --- | --- | --- | --- |
| Ticket sales cannot exceed capacity | Ticket purchase | REQ-TICKET-002 | REQUIRED |
| Voucher code is unique | Ticket order | REQ-TICKET-003 | REQUIRED |
| QR/barcode payload must not expose sensitive data | Voucher display | REQ-TICKET-003 | ASSUMED_BY_POLICY |

## Workflow: Wallet Recharge, Payment, And Refund Ledger

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-WALLET-001, REQ-WALLET-002 |
| Initiator | MEMBER or CUSTOMER_SERVICE |
| Participating Roles | MEMBER, CUSTOMER_SERVICE |
| Related Entities | Wallet, WalletTransaction, RentalOrder, CoachBooking, TicketOrder |
| Source Status | REQUIRED |
| Evidence | Account amount recharge and refund records |

### Events

| Event | Actor | Money Change | Ledger Type | Status |
| --- | --- | --- | --- | --- |
| Recharge account amount | MEMBER | increase demo wallet balance | recharge | ASSUMED_BY_POLICY |
| Pay ticket | MEMBER | decrease demo wallet balance | payment | ASSUMED_BY_POLICY |
| Pay coach booking | MEMBER | decrease demo wallet balance | payment | ASSUMED_BY_POLICY |
| Pay rental + deposit | MEMBER | decrease demo wallet balance | payment/deposit_hold or payment | ASSUMED_BY_POLICY |
| Coach cancellation refund | CUSTOMER_SERVICE/system | increase demo wallet balance by appointment deposit | refund | ASSUMED_BY_POLICY |
| Rental deposit refund | CUSTOMER_SERVICE | increase demo wallet balance by manual refund amount | deposit_refund | REQUIRED |
| Overtime deduction | CUSTOMER_SERVICE | retain/deduct from deposit | overtime_deduction | REQUIRED |

### Unresolved Wallet Rules

| ID | Issue | Status |
| --- | --- | --- |
| DEC-WALLET-001 | No real payment provider; use DEMO_INTERNAL_WALLET | ASSUMED_BY_POLICY |
| DEC-WALLET-002 | Deposit may be represented as debit/hold plus explicit refund ledger according to simplest Golden Master implementation | ASSUMED_BY_POLICY |

## Workflow: Forum Interaction

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-FORUM-001, REQ-FORUM-002 |
| Initiator | MEMBER |
| Participating Roles | MEMBER |
| Related Entities | ForumPost, ForumComment, ForumLike, MediaAsset |
| Source Status | REQUIRED |
| Evidence | Forum section |

| Step | Actor | Action | Result | Status |
| --- | --- | --- | --- | --- |
| 1 | MEMBER | create text/image post | post published with optional attachments | REQUIRED |
| 2 | MEMBER | view own historical posts | own post list shown | REQUIRED |
| 3 | MEMBER | comment on others' posts | comment stored | REQUIRED |
| 4 | MEMBER | reply to comments | nested reply stored | REQUIRED |
| 5 | MEMBER | view comments/replies received | notification/list behavior needed | REQUIRED |
| 6 | MEMBER | like post/content | like recorded | REQUIRED |

## Workflow: Feedback Handling

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-FEEDBACK-001, REQ-FEEDBACK-003 |
| Initiator | MEMBER |
| Participating Roles | MEMBER, CUSTOMER_SERVICE, ADMIN |
| Related Entities | Feedback, FeedbackReply, MediaAsset |
| Source Status | REQUIRED |
| Evidence | Online message and service reply |

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| none | submit issue/suggestion | MEMBER | submitted | yes | authenticated member | REQUIRED |
| submitted | reply with text/image | CUSTOMER_SERVICE or ADMIN | replied | yes | reply content or image present | REQUIRED |
| replied | view result/reply | MEMBER | replied | yes | own feedback | REQUIRED |
| replied | close | CUSTOMER_SERVICE or ADMIN | closed | yes | handling complete | ASSUMED |

## Workflow: Admin Analytics

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-ADMIN-004 |
| Initiator | ADMIN |
| Participating Roles | ADMIN |
| Related Entities | SkiEquipment, RentalOrder, TicketOrder, WalletTransaction |
| Source Status | REQUIRED |
| Evidence | Data summary |

Required panels:

- equipment rental quantity statistics
- ticket purchase quantity statistics
- equipment total quantity
- equipment rented quantity
- equipment remaining quantity
- ticket sales amount trend chart
- equipment rental amount bar chart

## Global Workflow Invariants

| Invariant | Applies To | Requirement IDs | Status |
| --- | --- | --- | --- |
| No double booking of coach slot | Coach booking | REQ-COACH-003 | REQUIRED |
| Ticket capacity cannot be oversold | Ticket purchase | REQ-TICKET-002 | REQUIRED |
| Equipment inventory cannot become negative | Rental order | REQ-RENTAL-004 | REQUIRED |
| Rental actual duration starts when customer service marks picked up | Rental order | REQ-RENTAL-004 | REQUIRED |
| No double refund | Coach/rental/wallet | REQ-WALLET-002 | REQUIRED |
| Member can only view/cancel own eligible orders | Member orders | REQ-PROFILE-001 | REQUIRED |
