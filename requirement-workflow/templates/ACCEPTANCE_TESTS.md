# ACCEPTANCE_TESTS

Acceptance tests describe business behavior, not implementation code.

## Scenario Categories

Include relevant scenarios for:

- authentication
- authorization
- CRUD
- ownership
- workflow transitions
- invalid transitions
- money
- inventory/capacity
- media
- role navigation
- role surface isolation
- role-specific landing
- action completeness
- cross-role workflow propagation
- contextual presentation
- persistence
- Docker deployment
- visual/UX requirements

## Scenario Template

### AT-`<AREA>`-`<NNN>`: `<Scenario Name>`

| Field | Value |
| --- | --- |
| Requirement IDs |  |
| Roles |  |
| Related Entities |  |
| Type | positive / negative |
| Status |  |

Given:

- 

When:

- 

Then:

- 

## Traceability Summary

| Requirement ID | Covered By Acceptance Tests | Missing Coverage? |
| --- | --- | --- |
|  |  |  |

## Cross-Role Workflow Pattern

Use scenarios that prove action and propagation, not just GET/list behavior.

Example:

```text
MEMBER creates booking
-> PROVIDER/COACH sees assigned booking
-> PROVIDER/COACH completes it
-> MEMBER sees completed state
```

Example:

```text
MEMBER creates rental
-> SERVICE sees rental
-> SERVICE confirms pickup
-> MEMBER requests return
-> SERVICE closes return/refund
-> MEMBER sees final state and wallet/ledger result
```

## Role Isolation Pattern

For every role-specific transaction, include negative tests proving unrelated roles cannot see navigation, open the page, see CTAs, call APIs, or execute the business operation.
