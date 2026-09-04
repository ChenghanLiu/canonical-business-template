# Black-Box Agentic V1 Acceptance Model

## Model

```text
requirements
  -> atomic obligations
  -> frozen acceptance plan
  -> backend evidence
  -> browser evidence
  -> visual evidence
  -> final acceptance
```

The Acceptance Plan is the principal truth. It translates raw customer requirements into executable obligations. Each required obligation must end as PASS, FAIL, or BLOCKED.

Final acceptance requires:

`Unaccounted Required Obligations = 0`

## Obligation Shape

Each obligation should be business-oriented:

- requirementId
- description
- actor
- preconditions
- action
- expectedResult
- validationStrength
- backendApiRequired
- browserRequired
- visualRequired
- negativeCase
- persistenceRequired
- authorizationExpectation
- sideEffects
- sourceRefs

The obligation must not name generated source files, DTOs, controller methods, JSON wrapper paths, or frontend component names.

## Evidence Types

Backend/API evidence:

- real HTTP request and response
- authenticated actor identity
- status code
- response facts
- read-back query
- persisted state
- workflow transition
- negative rejection
- authorization denial
- side effect

Browser evidence:

- real frontend URL
- authenticated user flow
- clicked controls and submitted forms
- screenshots
- DOM state
- observed network requests
- console errors
- final UI state
- optional API/database read-back

Visual evidence:

- layout integrity
- responsive screenshots
- typography and hierarchy
- navigation quality
- interaction completeness
- localization
- domain appropriateness
- template-clone similarity

Delivery evidence:

- accepted source hash
- sanitized staging copy
- excluded internal artifacts/secrets
- archive hash
- portable startup files present

## Adapter And Oracle Separation

Generated customer-specific adapters may perform actions and collect facts. They may not determine the expected result.

Example:

```text
Adapter:
  POST /generated/request-path
  extract id from data.id or content.id
  GET /generated/request-path/{id}

Oracle:
  state must equal SUBMITTED
  requesterId must match actor
  unauthorized actor must receive rejection
```

If an adapter cannot produce required evidence, the obligation is FAIL or BLOCKED depending on root cause. It is not silently skipped.

## Generated Adapter Cheating Controls

The runner must prove real execution occurred:

- adapter processes run outside the repair agent's pass/fail authority
- all HTTP traffic is captured
- response bodies and status codes are stored
- browser network events are stored
- read-back checks are required for stateful behavior
- database/runtime logs may be captured when useful
- screenshots are captured for browser obligations
- adapter output without matching network/runtime evidence is invalid

## API Contract Strategy

Preferred order:

1. Use generated OpenAPI/Swagger/runtime metadata when available.
2. Let Codex generate customer-specific executable adapters from the frozen Acceptance Plan.
3. Use simple black-box discovery only as helper evidence.

Do not grow a generic response-wrapper DSL.

## Negative Testing

Negative requirements must receive executable evidence:

- insufficient inventory/resource
- unauthorized actor
- invalid status transition
- duplicate operation
- missing required input
- unavailable time slot
- invalid cancellation

Happy-path CRUD alone is not acceptance.

## Persistence

Stateful behavior requires persisted read-back after action. UI-only success banners are not enough.

For browser tests, read-back can be through the UI, API, database query, or a combination. The evidence must prove the final state survived beyond local component state.

## State Isolation

Run layers against isolated mutable state:

- API acceptance starts from clean seed A.
- Browser acceptance starts from clean seed B.
- Repair revalidation uses clean seed C or a controlled reset.
- Final full revalidation starts from a clean state.

Build artifacts can be reused when source hash is unchanged.

## Requirement Traceability

Final evidence should answer:

```text
Requirement R-001
  -> backend evidence
  -> browser evidence
  -> visual evidence if required
  -> final PASS/FAIL/BLOCKED
```

## Final Result Contract

Top-level status:

- Requirements Coverage
- Backend Black-Box
- Browser Black-Box
- Visual QA
- Delivery Verification

Only all PASS yields ACCEPTED.

