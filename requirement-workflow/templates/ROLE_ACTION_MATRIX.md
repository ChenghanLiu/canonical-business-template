# ROLE_ACTION_MATRIX

Purpose: convert role responsibilities into concrete view/action/state-transition contracts.

## Action Vocabulary

Extract explicit and implied verbs such as:

- create
- add
- edit
- delete
- approve
- reject
- complete
- cancel
- refund
- reply
- return
- confirm
- upload
- publish
- disable
- enable
- assign

## Role + Entity Action Matrix

| Role | Entity / Workflow | View | Create | Update | Delete | Cancel | Approve | Reject | Confirm | Complete | Refund | Upload | Publish | Enable / Disable | State Transitions | Special Actions | Data Scope | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[role]` | `[entity]` | OWN/ASSIGNED/ALL/PUBLIC_ONLY/NO |  |  |  |  |  |  |  |  |  |  |  |  | `[from -> action -> to]` |  |  |  |  |

## Role / Action / Entity Triples

Normalize every actionable requirement into traceable triples:

| Role | Action | Entity / Workflow | Source Evidence | Requirement ID | UI Surface | API / Operation | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| COACH | COMPLETE | COACH_BOOKING |  |  |  |  |  |
| CUSTOMER_SERVICE | CONFIRM_RETURN | RENTAL_ORDER |  |  |  |  |  |
| MEMBER | CREATE | COACH_BOOKING |  |  |  |  |  |

## No Read-Only Fake Workflow Rule

If a role is described as managing, processing, reviewing, completing, approving, returning, replying, or updating something, a read-only page is normally insufficient. Identify the mutation/action and implement it.

## Workflow Action Completeness Gate

Fail readiness if:

- required role can only view but cannot perform required actions
- workflow stops before a required terminal state
- backend state change has no usable UI action
- UI button exists but no state transition persists
- one role's action does not propagate to another role's view
- action permissions do not match this matrix

