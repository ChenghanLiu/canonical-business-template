# WORKFLOW_SPEC

Workflows must define state, side effects, invalid actions, and invariants.

## Workflow: `<WorkflowName>`

| Field | Value |
| --- | --- |
| Requirement IDs |  |
| Initiator |  |
| Participating Roles |  |
| Related Entities |  |
| Source Status |  |
| Evidence |  |

### Preconditions

| ID | Condition | Status |
| --- | --- | --- |
| PRE-001 |  |  |

### Steps

| Step | Actor | Action | System Validation | Resulting State | Side Effects | Status |
| --- | --- | --- | --- | --- | --- | --- |
| 1 |  |  |  |  |  |  |

### State Transitions

| From State | Action | Actor | To State | Allowed? | Guard Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | yes |  |  |

### Action-State Contracts

For every important transition, define a contract that traces to UI, API, validation, side effects, and cross-role visibility.

| Actor | Source State | Action | Destination State | UI Control | API Endpoint / Operation | Validation | Side Effects | Downstream Visibility | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |  |  |

### Money Changes

| Event | Amount Rule | Ledger / Wallet Effect | Refund Rule | Status |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

### Inventory / Capacity Changes

| Event | Resource | Change | Constraint | Status |
| --- | --- | --- | --- | --- |
|  |  |  | inventory non-negative |  |

### Cancellation / Refund Rules

| Actor | Eligible States | Deadline | Refund Behavior | Invalid Cases | Status |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

### Concurrency Constraints

| Constraint | Enforcement Expectation | Status |
| --- | --- | --- |
| No double booking |  |  |
| Cannot oversell inventory/capacity |  |  |
| No double refund |  |  |

### Invalid Actions

| Actor | Attempted Action | Condition | Expected Result | Status |
| --- | --- | --- | --- | --- |
|  |  |  | rejected, no state change |  |

### Completion Conditions

| Condition | Final State | Status |
| --- | --- | --- |
|  |  |  |

### Cross-Role Effects

| Triggering Role | Action | Affected Role | Expected Visible Result | Acceptance Test ID | Status |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

## Feature Depth Checklist

Each major workflow must identify:

- Entry
- View
- Action
- Transition
- Outcome
- Cross-role effect

Do not mark workflow complete when only the entry/list/view exists.

## Global Workflow Invariants

| Invariant | Applies To | Requirement IDs | Status |
| --- | --- | --- | --- |
| No double booking |  |  |  |
| Inventory cannot become negative |  |  |  |
| Users can only cancel own eligible bookings |  |  |  |
