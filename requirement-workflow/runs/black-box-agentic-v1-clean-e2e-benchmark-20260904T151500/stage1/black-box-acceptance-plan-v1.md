# Black-Box Acceptance Plan

Status: `NEEDS_REQUIREMENT_CLARIFICATION`

## Coverage Summary

- `sourceRequirementCount`: 21
- `requiredSourceRequirementCount`: 21
- `acceptanceObligationCount`: 20
- `negativeObligationCount`: 5
- `backendApiEvidenceCount`: 20
- `browserEvidenceCount`: 12
- `persistenceEvidenceCount`: 16
- `authorizationEvidenceCount`: 11
- `visualEvidenceCount`: 4
- `unaccountedRequiredRequirementCount`: 1
- `ambiguityCount`: 1

## Requirement Coverage

### REQ-001

The application must provide a validated demo for a custom print shop to manage customer print orders from draft submission through proof approval, production, and completion.

- `ACC-001`: The application must provide a validated demo for a custom print shop to manage customer p...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API

### REQ-002

Customer can register, login, and view only the customer's own print orders.

- `ACC-002`: Customer can register, login, and view only the customer's own print orders.
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, AUTHORIZATION

### REQ-003

Designer can login, view submitted print orders, and upload a proof image or proof document for an assigned order.

- `ACC-003`: Designer can login, view submitted print orders, and upload a proof image or proof documen...
  Expected: The user-facing experience presents the required UI behavior with acceptable visual quality.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION, VISUAL

### REQ-004

Production Manager can login, view all orders, and move approved orders through production to completion.

- `ACC-004`: Production Manager can login, view all orders, and move approved orders through production...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-005

Unauthorized Customer cannot view or approve another customer's print order.

- `ACC-005`: Unauthorized Customer cannot view or approve another customer's print order.
  Expected: The prohibited or invalid business action is rejected and affected business state remains valid.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION, NEGATIVE_BEHAVIOR

### REQ-006

Customer can create a draft print order with title, product type, quantity, due date, artwork notes, and contact details.

- `ACC-006`: Customer can create a draft print order with title, product type, quantity, due date, artw...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-007

Customer can submit a draft order and the persisted order status must become SUBMITTED.

- `ACC-007`: Customer can submit a draft order and the persisted order status must become SUBMITTED.
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-008

Designer can assign the submitted order to the designer and publish a proof, changing the persisted status to PROOF_READY.

- `ACC-008`: Designer can assign the submitted order to the designer and publish a proof, changing the ...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-009

Customer can approve the proof for the customer's own order, changing the persisted status to APPROVED.

- `ACC-009`: Customer can approve the proof for the customer's own order, changing the persisted status...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-010

Customer can reject the proof with required feedback, changing the persisted status to CHANGES_REQUESTED so the designer can publish a revised proof.

- `ACC-010`: Customer can reject the proof with required feedback, changing the persisted status to CHA...
  Expected: The prohibited or invalid business action is rejected and affected business state remains valid.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION, VISUAL, NEGATIVE_BEHAVIOR

### REQ-011

Production Manager can start production only for an APPROVED order, changing the persisted status to IN_PRODUCTION.

- `ACC-011`: Production Manager can start production only for an APPROVED order, changing the persisted...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-012

Production Manager can complete an IN_PRODUCTION order, changing the persisted status to COMPLETED.

- `ACC-012`: Production Manager can complete an IN_PRODUCTION order, changing the persisted status to C...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, AUTHORIZATION

### REQ-013

The system must reject invalid workflow transitions and preserve the prior persisted status.

- `ACC-013`: The system must reject invalid workflow transitions and preserve the prior persisted statu...
  Expected: The prohibited or invalid business action is rejected and affected business state remains valid.
  Evidence: BACKEND_API, PERSISTENCE, NEGATIVE_BEHAVIOR

### REQ-014

The application must persist users, print orders, proof metadata, proof decisions, status history, and timestamps in a relational database across service restarts.

- `ACC-014`: The application must persist users, print orders, proof metadata, proof decisions, status ...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, PERSISTENCE

### REQ-015

The backend must expose authenticated APIs needed by the frontend for login, order creation, order listing, order detail, proof publication, proof approval or rejection, and production status transitions.

- `ACC-015`: The backend must expose authenticated APIs needed by the frontend for login, order creatio...
  Expected: The prohibited or invalid business action is rejected and affected business state remains valid.
  Evidence: BACKEND_API, BROWSER, PERSISTENCE, NEGATIVE_BEHAVIOR

### REQ-016

The frontend must provide role-appropriate navigation, searchable order lists, order detail with visible status history, order creation, proof review, and production queue interactions.

- No acceptance obligation mapped.

### REQ-017

The frontend must show clear validation and authorization errors without silently changing order state.

- `ACC-016`: The frontend must show clear validation and authorization errors without silently changing...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, PERSISTENCE

### REQ-018

The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overflow and with primary workflow actions visible and usable.

- `ACC-017`: The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overfl...
  Expected: The user-facing experience presents the required UI behavior with acceptable visual quality.
  Evidence: BACKEND_API, VISUAL

### REQ-019

The visual design should suit a modern print-production workspace, distinguish workflow statuses clearly, and avoid a generic one-page CRUD layout.

- `ACC-018`: The visual design should suit a modern print-production workspace, distinguish workflow st...
  Expected: The user-facing experience presents the required UI behavior with acceptable visual quality.
  Evidence: BACKEND_API, PERSISTENCE, VISUAL

### REQ-020

The delivered demo must include documented synthetic accounts for Customer, Designer, and Production Manager and must not contain real credentials.

- `ACC-019`: The delivered demo must include documented synthetic accounts for Customer, Designer, and ...
  Expected: The prohibited or invalid business action is rejected and affected business state remains valid.
  Evidence: BACKEND_API, NEGATIVE_BEHAVIOR

### REQ-021

The full-stack demo must run with Docker Compose, initialize its own database state, expose reachable backend and frontend services, and include concise startup and shutdown instructions.

- `ACC-020`: The full-stack demo must run with Docker Compose, initialize its own database state, expos...
  Expected: The requested business action succeeds and the observable business state matches the requirement.
  Evidence: BACKEND_API, PERSISTENCE
