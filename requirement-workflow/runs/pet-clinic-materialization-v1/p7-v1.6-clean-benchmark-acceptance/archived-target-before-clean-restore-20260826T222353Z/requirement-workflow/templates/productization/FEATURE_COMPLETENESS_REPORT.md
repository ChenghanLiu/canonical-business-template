# Feature Completeness Report

Purpose: prevent false PASS results based only on route/page/API existence.

## Feature Completeness Model

A feature is complete only when the relevant layers exist:

1. Domain/data
2. API
3. Permission
4. Page/surface
5. Action
6. State transition
7. Cross-role visibility if applicable
8. Error/empty/loading behavior
9. Product presentation
10. Acceptance test

Read-only content modules may not require all ten layers. Use requirement evidence and feature type to decide.

## Feature Matrix

| Feature | Requirement IDs | Actor Roles | Surfaces | Actions | APIs | States / Transitions | Media | Cross-Role Visibility | Acceptance Coverage | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[feature]` |  |  |  |  |  |  |  |  |  | COMPLETE / PARTIAL / MISSING / NOT_APPLICABLE |

## No False Pass Rule

A module must not be marked PASS merely because:

- route exists
- component renders
- API returns 200
- mock/seed data appears
- list loads

PASS requires the required business outcome.

## Role Journey Completeness

Each role must have a journey that reaches the required outcome.

Example:

```text
COACH login
-> Coach Workspace
-> Upcoming bookings
-> Booking detail
-> View member
-> Complete lesson
-> Workload/history
```

If the journey stops at "view bookings" while requirements imply completion, fail.

