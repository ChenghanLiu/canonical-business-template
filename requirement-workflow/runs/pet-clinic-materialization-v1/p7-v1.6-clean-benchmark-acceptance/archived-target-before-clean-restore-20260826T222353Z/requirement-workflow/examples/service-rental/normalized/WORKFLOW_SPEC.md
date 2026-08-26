# WORKFLOW_SPEC

## Workflow: Equipment Booking

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-BOOKING-001, REQ-BOOKING-002, REQ-BOOKING-003 |
| Initiator | MEMBER |
| Participating Roles | MEMBER, STAFF, ADMIN |
| Related Entities | Equipment, Booking, WalletTransaction, MediaAsset |
| Source Status | REQUIRED |
| Evidence | Customer Fact |

### Preconditions

| ID | Condition | Status |
| --- | --- | --- |
| PRE-001 | Member is authenticated | REQUIRED |
| PRE-002 | Equipment is active | REQUIRED |
| PRE-003 | Requested quantity is available | REQUIRED |

### Steps

| Step | Actor | Action | System Validation | Resulting State | Side Effects | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | MEMBER | Create booking | validate stock and dates | pending_payment | reserve or calculate availability | REQUIRED |
| 2 | MEMBER | Pay with wallet | validate balance | paid | wallet debit | ASSUMED |
| 3 | STAFF | Confirm pickup | booking is paid | approved | mark item out | REQUIRED |
| 4 | STAFF | Confirm return | booking is approved | completed | release inventory | REQUIRED |

### State Transitions

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
| pending_payment | pay | MEMBER | paid | yes | wallet balance sufficient | ASSUMED |
| pending_payment | cancel | MEMBER | canceled | yes | own booking | REQUIRED |
| paid | cancel | MEMBER | canceled | yes | before pickup; refund rule unresolved | UNRESOLVED |
| paid | confirm pickup | STAFF | approved | yes | paid booking | REQUIRED |
| approved | confirm return | STAFF | completed | yes | item returned | REQUIRED |
| completed | cancel | MEMBER | completed | no | terminal state | REQUIRED |

### Money Changes

| Event | Amount Rule | Ledger / Wallet Effect | Refund Rule | Status |
| --- | --- | --- | --- | --- |
| wallet payment | dailyPrice * days * quantity + deposit | debit member wallet | n/a | ASSUMED |
| cancel after payment before pickup | unknown | likely refund | unresolved | UNRESOLVED |

### Inventory / Capacity Changes

| Event | Resource | Change | Constraint | Status |
| --- | --- | --- | --- | --- |
| booking create | equipment availability | reduce available quantity or reserve | inventory non-negative | REQUIRED |
| cancellation | equipment availability | release reserved quantity | no double release | REQUIRED |
| return completed | equipment availability | release checked-out quantity | no negative inventory | REQUIRED |

### Global Workflow Invariants

| Invariant | Applies To | Requirement IDs | Status |
| --- | --- | --- | --- |
| No double booking | Booking create | REQ-BOOKING-003 | REQUIRED |
| Inventory cannot become negative | Booking create/cancel/return | REQ-BOOKING-004 | REQUIRED |
| No double refund | Cancellation | REQ-WALLET-002 | ASSUMED |
| Members can only cancel own eligible bookings | Cancellation | REQ-BOOKING-002 | REQUIRED |
