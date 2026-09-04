# Compiled Customer Generation Prompt

Architecture = REQUIREMENTS_DRIVEN_BLACK_BOX_AGENTIC_V1
Generation Strategy = HEAVY_GUIDANCE_BLACK_BOX_VALIDATION
Primary Validation Principle = OBSERVABLE_BEHAVIOR

## Prompt Versions

- `EngineeringStandardsVersion`: `engineering-standards-v1`
- `GenerationDisciplineVersion`: `generation-discipline-v1`
- `MasterPromptVersion`: `master-generation-prompt-v1`
- `PromptCompilerVersion`: `black-box-generation-prompt-compiler-v1`
- `UIQualityContractVersion`: `ui-quality-contract-v1`

## Compiled Prompt Identity

`compiledGenerationPromptHash`: `ceec9e79c05ab0173ce3d154901da88d71809cbd731a84da88250aa034b987e7`

## Mission / Customer System Objective

# Master Generation Prompt V1

You are generating a complete customer-specific business system from frozen inputs. Build the real application the customer asked for, not a demo of the framework.

The compiled prompt is self-contained. Treat the raw requirements, frozen Acceptance Plan, coverage matrix, UI Design Brief, and constraints in this prompt as the authoritative generation inputs.

The frozen Acceptance Plan defines what later independent black-box validation will prove. Implement every required obligation, but do not declare canonical requirement acceptance yourself.

Preserve customer implementation freedom. You may choose backend structure, frontend structure, persistence models, routes, DTOs, response wrappers, components, and page composition as long as the generated system can later satisfy observable black-box validation.

Use a small conventional deployment shape when useful:

- `backend/`
- `frontend/`
- `docker-compose.yml`
- `README.md`

That convention is for build and startup clarity only. It is not a semantic contract for later validation.

Design for the current business domain. Reuse canonical quality foundations, but do not mechanically reproduce a demo/template layout. Unrelated domains should not all receive the same sidebar, hero, KPI strip, chart grid, and table composition unless the domain genuinely calls for it.

At completion, provide a small structured generation result. It must describe generation/build/startup status and unresolved issues only. It must not claim canonical business requirement PASS or final acceptance.

## Raw Requirements

# Business Purpose

- The application must provide a validated demo for a custom print shop to manage customer print orders from draft submission through proof approval, production, and completion.

# Actors And Access

- Customer can register, login, and view only the customer's own print orders.
- Designer can login, view submitted print orders, and upload a proof image or proof document for an assigned order.
- Production Manager can login, view all orders, and move approved orders through production to completion.
- Unauthorized Customer cannot view or approve another customer's print order.

# Order Workflow

- Customer can create a draft print order with title, product type, quantity, due date, artwork notes, and contact details.
- Customer can submit a draft order and the persisted order status must become SUBMITTED.
- Designer can assign the submitted order to the designer and publish a proof, changing the persisted status to PROOF_READY.
- Customer can approve the proof for the customer's own order, changing the persisted status to APPROVED.
- Customer can reject the proof with required feedback, changing the persisted status to CHANGES_REQUESTED so the designer can publish a revised proof.
- Production Manager can start production only for an APPROVED order, changing the persisted status to IN_PRODUCTION.
- Production Manager can complete an IN_PRODUCTION order, changing the persisted status to COMPLETED.
- The system must reject invalid workflow transitions and preserve the prior persisted status.

# Data And API

- The application must persist users, print orders, proof metadata, proof decisions, status history, and timestamps in a relational database across service restarts.
- The backend must expose authenticated APIs needed by the frontend for login, order creation, order listing, order detail, proof publication, proof approval or rejection, and production status transitions.

# User Interface

- After login, Customer navigation must show My Orders and New Order, Designer navigation must show Submitted Orders and Assigned Orders, and Production Manager navigation must show All Orders and Production Queue; every role can open searchable order lists and permitted order details with visible status history, Customer can open proof review only for the customer's own PROOF_READY orders, Designer can open proof publication only for assigned orders, Production Manager can open production actions only for APPROVED or IN_PRODUCTION orders, Customer must not see or directly access Submitted Orders, Assigned Orders, All Orders, Production Queue, or proof-publication workflows, Designer must not see or directly access New Order, proof-approval, or Production Queue workflows, and Production Manager must not see or directly access New Order, proof-review, or proof-publication workflows; a blocked direct navigation attempt must display an authorization error or redirect to a permitted destination without changing order state.
- The frontend must show clear validation and authorization errors without silently changing order state.
- The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overflow and with primary workflow actions visible and usable.
- The visual design should suit a modern print-production workspace, distinguish workflow statuses clearly, and avoid a generic one-page CRUD layout.

# Demo Runtime

- The delivered demo must include documented synthetic accounts for Customer, Designer, and Production Manager and must not contain real credentials.
- The full-stack demo must run with Docker Compose, initialize its own database state, expose reachable backend and frontend services, and include concise startup and shutdown instructions.

## Frozen Acceptance Obligations

{
  "acceptanceObligations": [
    {
      "action": "The application must provide a validated demo for a custom print shop to manage customer print orders from draft submission through proof approval, production, and completion.",
      "actor": "the application",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-001",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-001"
      ],
      "title": "The application must provide a validated demo for a custom print shop to manage customer p..."
    },
    {
      "action": "Customer can register, login, and view only the customer's own print orders.",
      "actor": "customer",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-002",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-002"
      ],
      "title": "Customer can register, login, and view only the customer's own print orders."
    },
    {
      "action": "Designer can login, view submitted print orders, and upload a proof image or proof document for an assigned order.",
      "actor": "designer",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION",
        "VISUAL"
      ],
      "expectedResult": "The user-facing experience presents the required UI behavior with acceptable visual quality.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-003",
      "preconditions": [
        "related business item is submitted"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-003"
      ],
      "title": "Designer can login, view submitted print orders, and upload a proof image or proof documen..."
    },
    {
      "action": "Production Manager can login, view all orders, and move approved orders through production to completion.",
      "actor": "production manager",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-004",
      "preconditions": [
        "related business item is approved"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-004"
      ],
      "title": "Production Manager can login, view all orders, and move approved orders through production..."
    },
    {
      "action": "Unauthorized Customer cannot view or approve another customer's print order.",
      "actor": "unauthorized customer cannot view or",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "UNAUTHORIZED_ACTION",
      "obligationId": "ACC-005",
      "preconditions": [
        "actor lacks permission for the action"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-005"
      ],
      "title": "Unauthorized Customer cannot view or approve another customer's print order."
    },
    {
      "action": "Customer can create a draft print order with title, product type, quantity, due date, artwork notes, and contact details.",
      "actor": "customer can",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-006",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-006"
      ],
      "title": "Customer can create a draft print order with title, product type, quantity, due date, artw..."
    },
    {
      "action": "Customer can submit a draft order and the persisted order status must become SUBMITTED.",
      "actor": "customer can",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-007",
      "preconditions": [
        "related business item is submitted"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-007"
      ],
      "title": "Customer can submit a draft order and the persisted order status must become SUBMITTED."
    },
    {
      "action": "Designer can assign the submitted order to the designer and publish a proof, changing the persisted status to PROOF_READY.",
      "actor": "designer",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-008",
      "preconditions": [
        "related business item is submitted"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-008"
      ],
      "title": "Designer can assign the submitted order to the designer and publish a proof, changing the ..."
    },
    {
      "action": "Customer can approve the proof for the customer's own order, changing the persisted status to APPROVED.",
      "actor": "customer can",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-009",
      "preconditions": [
        "related business item is approved"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-009"
      ],
      "title": "Customer can approve the proof for the customer's own order, changing the persisted status..."
    },
    {
      "action": "Customer can reject the proof with required feedback, changing the persisted status to CHANGES_REQUESTED so the designer can publish a revised proof.",
      "actor": "customer",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION",
        "VISUAL",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "NEGATIVE_BEHAVIOR",
      "obligationId": "ACC-010",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-010"
      ],
      "title": "Customer can reject the proof with required feedback, changing the persisted status to CHA..."
    },
    {
      "action": "Production Manager can start production only for an APPROVED order, changing the persisted status to IN_PRODUCTION.",
      "actor": "production manager",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-011",
      "preconditions": [
        "related business item is approved"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-011"
      ],
      "title": "Production Manager can start production only for an APPROVED order, changing the persisted..."
    },
    {
      "action": "Production Manager can complete an IN_PRODUCTION order, changing the persisted status to COMPLETED.",
      "actor": "production manager",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-012",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-012"
      ],
      "title": "Production Manager can complete an IN_PRODUCTION order, changing the persisted status to C..."
    },
    {
      "action": "The system must reject invalid workflow transitions and preserve the prior persisted status.",
      "actor": "the system",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "INVALID_INPUT_OR_TRANSITION",
      "obligationId": "ACC-013",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-013"
      ],
      "title": "The system must reject invalid workflow transitions and preserve the prior persisted statu..."
    },
    {
      "action": "The application must persist users, print orders, proof metadata, proof decisions, status history, and timestamps in a relational database across service restarts.",
      "actor": "the application",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-014",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-014"
      ],
      "title": "The application must persist users, print orders, proof metadata, proof decisions, status ..."
    },
    {
      "action": "The backend must expose authenticated APIs needed by the frontend for login, order creation, order listing, order detail, proof publication, proof approval or rejection, and production status transitions.",
      "actor": "the backend",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "NEGATIVE_BEHAVIOR",
      "obligationId": "ACC-015",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-015"
      ],
      "title": "The backend must expose authenticated APIs needed by the frontend for login, order creatio..."
    },
    {
      "action": "After login, Customer navigation must show My Orders and New Order, Designer navigation must show Submitted Orders and Assigned Orders, and Production Manager navigation must show All Orders and Production Queue",
      "actor": "unspecified business actor",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-016",
      "preconditions": [
        "related business item is submitted"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-016"
      ],
      "title": "After login, Customer navigation must show My Orders and New Order, Designer navigation mu..."
    },
    {
      "action": "every role can open searchable order lists and permitted order details with visible status history, Customer can open proof review only for the customer's own PROOF_READY orders, Designer can open proof publication only for assigned orders, Production Manager can open production actions only for APPROVED or IN_PRODUCTION orders, Customer must not see or directly access Submitted Orders, Assigned Orders, All Orders, Production Queue, or proof-publication workflows, Designer must not see or directly access New Order, proof-approval, or Production Queue workflows, and Production Manager must not see or directly access New Order, proof-review, or proof-publication workflows",
      "actor": "every role",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "BROWSER",
        "PERSISTENCE",
        "AUTHORIZATION",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "NEGATIVE_BEHAVIOR",
      "obligationId": "ACC-017",
      "preconditions": [
        "related business item is submitted",
        "related business item is approved"
      ],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-016"
      ],
      "title": "every role can open searchable order lists and permitted order details with visible status..."
    },
    {
      "action": "a blocked direct navigation attempt must display an authorization error or redirect to a permitted destination without changing order state.",
      "actor": "a blocked direct navigation attempt",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-018",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-016"
      ],
      "title": "a blocked direct navigation attempt must display an authorization error or redirect to a p..."
    },
    {
      "action": "The frontend must show clear validation and authorization errors without silently changing order state.",
      "actor": "the frontend",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-019",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-017"
      ],
      "title": "The frontend must show clear validation and authorization errors without silently changing..."
    },
    {
      "action": "The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overflow and with primary workflow actions visible and usable.",
      "actor": "the ui",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "VISUAL"
      ],
      "expectedResult": "The user-facing experience presents the required UI behavior with acceptable visual quality.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-020",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-018"
      ],
      "title": "The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overfl..."
    },
    {
      "action": "The visual design should suit a modern print-production workspace, distinguish workflow statuses clearly, and avoid a generic one-page CRUD layout.",
      "actor": "the visual design",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE",
        "VISUAL"
      ],
      "expectedResult": "The user-facing experience presents the required UI behavior with acceptable visual quality.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-021",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-019"
      ],
      "title": "The visual design should suit a modern print-production workspace, distinguish workflow st..."
    },
    {
      "action": "The delivered demo must include documented synthetic accounts for Customer, Designer, and Production Manager and must not contain real credentials.",
      "actor": "the delivered demo",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "NEGATIVE_BEHAVIOR"
      ],
      "expectedResult": "The prohibited or invalid business action is rejected and affected business state remains valid.",
      "negativeCase": true,
      "negativeCaseType": "NEGATIVE_BEHAVIOR",
      "obligationId": "ACC-022",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-020"
      ],
      "title": "The delivered demo must include documented synthetic accounts for Customer, Designer, and ..."
    },
    {
      "action": "The full-stack demo must run with Docker Compose, initialize its own database state, expose reachable backend and frontend services, and include concise startup and shutdown instructions.",
      "actor": "unspecified business actor",
      "ambiguityRefs": [],
      "criticality": "REQUIRED",
      "evidenceRequirements": [
        "BACKEND_API",
        "PERSISTENCE"
      ],
      "expectedResult": "The requested business action succeeds and the observable business state matches the requirement.",
      "negativeCase": false,
      "negativeCaseType": "",
      "obligationId": "ACC-023",
      "preconditions": [],
      "sideEffects": [],
      "sourceRequirementIds": [
        "REQ-021"
      ],
      "title": "The full-stack demo must run with Docker Compose, initialize its own database state, expos..."
    }
  ],
  "acceptancePlanVersion": "black-box-acceptance-plan-v1",
  "ambiguities": [],
  "coverageSummary": {
    "acceptanceObligationCount": 23,
    "ambiguityCount": 0,
    "authorizationEvidenceCount": 12,
    "backendApiEvidenceCount": 23,
    "browserEvidenceCount": 14,
    "negativeObligationCount": 6,
    "persistenceEvidenceCount": 19,
    "requiredSourceRequirementCount": 21,
    "sourceRequirementCount": 21,
    "unaccountedRequiredRequirementCount": 0,
    "visualEvidenceCount": 4
  },
  "principle": "OBSERVABLE_BEHAVIOR",
  "qualityGate": {
    "findings": [],
    "status": "PASS",
    "unaccountedRequiredRequirements": []
  },
  "schemaVersion": 1,
  "source": {
    "inputPath": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
    "requirementsHash": "f98c79c2d229472e5150804286e94fbf74c07f78f637463c079142e9455af444"
  },
  "sourceRequirements": [
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 3,
        "lineStart": 3,
        "section": "Business Purpose",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "95106531e27ded2f"
      },
      "requirementId": "REQ-001",
      "text": "The application must provide a validated demo for a custom print shop to manage customer print orders from draft submission through proof approval, production, and completion."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 7,
        "lineStart": 7,
        "section": "Actors And Access",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "52d77b06bc243029"
      },
      "requirementId": "REQ-002",
      "text": "Customer can register, login, and view only the customer's own print orders."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 8,
        "lineStart": 8,
        "section": "Actors And Access",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "32e18aecaec66523"
      },
      "requirementId": "REQ-003",
      "text": "Designer can login, view submitted print orders, and upload a proof image or proof document for an assigned order."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 9,
        "lineStart": 9,
        "section": "Actors And Access",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "c1674e286f8243aa"
      },
      "requirementId": "REQ-004",
      "text": "Production Manager can login, view all orders, and move approved orders through production to completion."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 10,
        "lineStart": 10,
        "section": "Actors And Access",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "de3043df21a81994"
      },
      "requirementId": "REQ-005",
      "text": "Unauthorized Customer cannot view or approve another customer's print order."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 14,
        "lineStart": 14,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "e63b732e7ff1e1af"
      },
      "requirementId": "REQ-006",
      "text": "Customer can create a draft print order with title, product type, quantity, due date, artwork notes, and contact details."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 15,
        "lineStart": 15,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "65d724c6cb322d0c"
      },
      "requirementId": "REQ-007",
      "text": "Customer can submit a draft order and the persisted order status must become SUBMITTED."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 16,
        "lineStart": 16,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "da80258cdd546a0c"
      },
      "requirementId": "REQ-008",
      "text": "Designer can assign the submitted order to the designer and publish a proof, changing the persisted status to PROOF_READY."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 17,
        "lineStart": 17,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "22ae3073d22806c8"
      },
      "requirementId": "REQ-009",
      "text": "Customer can approve the proof for the customer's own order, changing the persisted status to APPROVED."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 18,
        "lineStart": 18,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "74cbe6d438c2a932"
      },
      "requirementId": "REQ-010",
      "text": "Customer can reject the proof with required feedback, changing the persisted status to CHANGES_REQUESTED so the designer can publish a revised proof."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 19,
        "lineStart": 19,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "749476bf7abd4c21"
      },
      "requirementId": "REQ-011",
      "text": "Production Manager can start production only for an APPROVED order, changing the persisted status to IN_PRODUCTION."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 20,
        "lineStart": 20,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "9459ecad0441fe3e"
      },
      "requirementId": "REQ-012",
      "text": "Production Manager can complete an IN_PRODUCTION order, changing the persisted status to COMPLETED."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 21,
        "lineStart": 21,
        "section": "Order Workflow",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "be077427582c5a18"
      },
      "requirementId": "REQ-013",
      "text": "The system must reject invalid workflow transitions and preserve the prior persisted status."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 25,
        "lineStart": 25,
        "section": "Data And API",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "d96e994e24ec0a94"
      },
      "requirementId": "REQ-014",
      "text": "The application must persist users, print orders, proof metadata, proof decisions, status history, and timestamps in a relational database across service restarts."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 26,
        "lineStart": 26,
        "section": "Data And API",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "76e9ac572fe46338"
      },
      "requirementId": "REQ-015",
      "text": "The backend must expose authenticated APIs needed by the frontend for login, order creation, order listing, order detail, proof publication, proof approval or rejection, and production status transitions."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 30,
        "lineStart": 30,
        "section": "User Interface",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "aca7f3860849bb08"
      },
      "requirementId": "REQ-016",
      "text": "After login, Customer navigation must show My Orders and New Order, Designer navigation must show Submitted Orders and Assigned Orders, and Production Manager navigation must show All Orders and Production Queue; every role can open searchable order lists and permitted order details with visible status history, Customer can open proof review only for the customer's own PROOF_READY orders, Designer can open proof publication only for assigned orders, Production Manager can open production actions only for APPROVED or IN_PRODUCTION orders, Customer must not see or directly access Submitted Orders, Assigned Orders, All Orders, Production Queue, or proof-publication workflows, Designer must not see or directly access New Order, proof-approval, or Production Queue workflows, and Production Manager must not see or directly access New Order, proof-review, or proof-publication workflows; a blocked direct navigation attempt must display an authorization error or redirect to a permitted destination without changing order state."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 31,
        "lineStart": 31,
        "section": "User Interface",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "15bddd04497ff10e"
      },
      "requirementId": "REQ-017",
      "text": "The frontend must show clear validation and authorization errors without silently changing order state."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 32,
        "lineStart": 32,
        "section": "User Interface",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "c7e66814af955a02"
      },
      "requirementId": "REQ-018",
      "text": "The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overflow and with primary workflow actions visible and usable."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 33,
        "lineStart": 33,
        "section": "User Interface",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "c8fe8f22ea00865d"
      },
      "requirementId": "REQ-019",
      "text": "The visual design should suit a modern print-production workspace, distinguish workflow statuses clearly, and avoid a generic one-page CRUD layout."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 37,
        "lineStart": 37,
        "section": "Demo Runtime",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "0779978f41ef3574"
      },
      "requirementId": "REQ-020",
      "text": "The delivered demo must include documented synthetic accounts for Customer, Designer, and Production Manager and must not contain real credentials."
    },
    {
      "classification": "REQUIRED",
      "provenance": {
        "lineEnd": 38,
        "lineStart": 38,
        "section": "Demo Runtime",
        "sourceDocument": "requirement-workflow/runs/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r2-20260904T153000/requirements/custom-print-production-requirements-r2.md",
        "textHash": "5ff96947fa044a11"
      },
      "requirementId": "REQ-021",
      "text": "The full-stack demo must run with Docker Compose, initialize its own database state, expose reachable backend and frontend services, and include concise startup and shutdown instructions."
    }
  ],
  "status": "PASS"
}

## Requirement Coverage Matrix

{
  "obligationToSources": {
    "ACC-001": [
      "REQ-001"
    ],
    "ACC-002": [
      "REQ-002"
    ],
    "ACC-003": [
      "REQ-003"
    ],
    "ACC-004": [
      "REQ-004"
    ],
    "ACC-005": [
      "REQ-005"
    ],
    "ACC-006": [
      "REQ-006"
    ],
    "ACC-007": [
      "REQ-007"
    ],
    "ACC-008": [
      "REQ-008"
    ],
    "ACC-009": [
      "REQ-009"
    ],
    "ACC-010": [
      "REQ-010"
    ],
    "ACC-011": [
      "REQ-011"
    ],
    "ACC-012": [
      "REQ-012"
    ],
    "ACC-013": [
      "REQ-013"
    ],
    "ACC-014": [
      "REQ-014"
    ],
    "ACC-015": [
      "REQ-015"
    ],
    "ACC-016": [
      "REQ-016"
    ],
    "ACC-017": [
      "REQ-016"
    ],
    "ACC-018": [
      "REQ-016"
    ],
    "ACC-019": [
      "REQ-017"
    ],
    "ACC-020": [
      "REQ-018"
    ],
    "ACC-021": [
      "REQ-019"
    ],
    "ACC-022": [
      "REQ-020"
    ],
    "ACC-023": [
      "REQ-021"
    ]
  },
  "schemaVersion": 1,
  "sourceToObligations": {
    "REQ-001": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API"
        ],
        "obligationId": "ACC-001"
      }
    ],
    "REQ-002": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-002"
      }
    ],
    "REQ-003": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION",
          "VISUAL"
        ],
        "obligationId": "ACC-003"
      }
    ],
    "REQ-004": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-004"
      }
    ],
    "REQ-005": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-005"
      }
    ],
    "REQ-006": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-006"
      }
    ],
    "REQ-007": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-007"
      }
    ],
    "REQ-008": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-008"
      }
    ],
    "REQ-009": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-009"
      }
    ],
    "REQ-010": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION",
          "VISUAL",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-010"
      }
    ],
    "REQ-011": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-011"
      }
    ],
    "REQ-012": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION"
        ],
        "obligationId": "ACC-012"
      }
    ],
    "REQ-013": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-013"
      }
    ],
    "REQ-014": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE"
        ],
        "obligationId": "ACC-014"
      }
    ],
    "REQ-015": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-015"
      }
    ],
    "REQ-016": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE"
        ],
        "obligationId": "ACC-016"
      },
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "BROWSER",
          "PERSISTENCE",
          "AUTHORIZATION",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-017"
      },
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE"
        ],
        "obligationId": "ACC-018"
      }
    ],
    "REQ-017": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE"
        ],
        "obligationId": "ACC-019"
      }
    ],
    "REQ-018": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "VISUAL"
        ],
        "obligationId": "ACC-020"
      }
    ],
    "REQ-019": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE",
          "VISUAL"
        ],
        "obligationId": "ACC-021"
      }
    ],
    "REQ-020": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "NEGATIVE_BEHAVIOR"
        ],
        "obligationId": "ACC-022"
      }
    ],
    "REQ-021": [
      {
        "criticality": "REQUIRED",
        "evidenceRequirements": [
          "BACKEND_API",
          "PERSISTENCE"
        ],
        "obligationId": "ACC-023"
      }
    ]
  },
  "unaccountedRequiredRequirementIds": []
}

## Engineering Standards

# Engineering Standards V1

Implement production-shaped behavior for required workflows.

- Use real persistence for stateful customer workflows.
- Ensure frontend actions call real backend behavior.
- Validate important inputs and state transitions.
- Implement authentication when requirements imply account identity.
- Implement authorization when requirements imply actor-specific permissions.
- Keep source structure maintainable and understandable.
- Handle loading, empty, error, disabled, and unauthorized states.
- Keep runtime configuration production-like, with environment templates where needed.
- Do not commit secrets or machine-local credentials.
- Provide buildable backend and frontend projects when those surfaces exist.
- Provide container or startup instructions sufficient for independent runtime verification.
- Keep logs and errors useful enough for follow-up repair.

These standards intentionally do not require Java package names, DTO names, controller layouts, response wrappers, database table names, frontend source organization, or component names.

## Generation Discipline

# Generation Discipline V1

Complete the customer system, then check it.

- Implement every required customer obligation, including negative cases and side effects.
- Do not leave TODOs, placeholder pages, or mock-only required workflows.
- Do not create buttons, links, filters, uploads, approvals, or forms that have no real effect.
- Do not show fake success messages for actions that did not persist or complete.
- Do not present placeholder analytics as real operational truth.
- Do not use dummy authorization where requirements demand permission behavior.
- Make every visible required action reach backend behavior or a truthful unavailable/error state.
- Run backend build/tests when present.
- Run frontend build/tests when present.
- Resolve obvious compiler, type, dependency, and startup failures before returning.
- Include unresolved generation issues honestly in the structured result.

Generation-time self-review is encouraged. Self-review is not canonical acceptance.


# Customer Completeness Rules V1

The generated application must feel like a finished customer system.

- Required records can be created, read, updated, deleted, submitted, approved, rejected, assigned, booked, paid, uploaded, or otherwise acted on when the requirements say so.
- Stateful changes survive refresh and are observable through another read path.
- Actor-specific surfaces show only appropriate actions.
- Negative cases reject invalid, unauthorized, duplicate, unavailable, or insufficient-resource operations.
- Core workflows have confirmation, failure, and recovery paths.
- Customer-facing text uses domain language from the requirements.
- Demo or seed data may support testing, but must not replace required production behavior.

## Canonical UI Quality Contract

# Canonical UI Quality Contract V1

Use the canonical UI foundation as a quality system, not as a fixed page template.

Quality requirements:

- Clear typography hierarchy with readable body text and restrained headings.
- Consistent spacing and alignment.
- Strong visual hierarchy for primary tasks.
- Semantic colors for status, risk, success, warnings, and destructive actions.
- Distinct primary, secondary, tertiary, and destructive button hierarchy.
- Polished forms with labels, help text where useful, validation, and disabled states.
- Tables and lists that support scanning, filtering, sorting, and responsive overflow where appropriate.
- Cards only for repeated items, contained records, modals, or truly framed tools.
- Modals, drawers, and confirmations with clear titles, actions, cancel paths, and focus behavior.
- Loading, empty, error, unauthorized, and offline states for core surfaces.
- Navigation that matches the domain's mental model.
- Responsive layouts that avoid clipping, overlap, and horizontal page overflow.
- Localization consistency and text that fits its containers.
- Accessible names for interactive controls and reasonable keyboard/focus behavior.
- Media should render real assets or stable placeholders when the customer workflow needs images.
- Visual finish should feel intentional rather than scaffolded.

Composition remains project-specific. This contract does not mandate a sidebar, hero, KPI cards, charts, tables, or any fixed arrangement for every customer.

## Project UI Design Brief

{
  "accessibilityPriorities": [
    "accessible control names",
    "keyboard-reachable primary workflows",
    "visible validation feedback"
  ],
  "antiTemplateCloneGuidance": "Share canonical quality foundations, but vary information architecture and page composition to fit this domain.",
  "audience": "business users and administrators",
  "compositionFingerprint": {
    "chartProminence": "low unless analytics are required",
    "detailInteraction": "context panel or dedicated detail page based on workflow depth",
    "heroType": "domain media or none, depending on product need",
    "homepageType": "action queue organized by urgency, owner, and state",
    "kpiArrangement": "only when real operational metrics exist",
    "layoutDensity": "compact",
    "navigationType": "QUEUE_NAV",
    "primaryWorkspaceType": "queue plus decision context workspace",
    "tableProminence": "high"
  },
  "dashboardStrategy": "show operational facts only when backed by generated data or persisted state",
  "domain": "scheduling operations",
  "domainRationale": "The composition follows the dominant workflow signals in the raw requirements and frozen obligations.",
  "homepageComposition": "action queue organized by urgency, owner, and state",
  "informationDensity": "compact",
  "interactionStyle": "review, approve, reject, and audit with clear feedback",
  "localization": "use customer requirement language consistently; avoid mixed locale labels",
  "mediaIntensity": "medium",
  "navigationModel": "QUEUE_NAV",
  "notableScreens": [
    "primary workflow workspace",
    "role-aware sign-in or account surface",
    "approval queue",
    "creation or submission form",
    "detail/read-back view",
    "responsive user-facing workflow"
  ],
  "primaryWorkspacePattern": "queue plus decision context workspace",
  "schemaVersion": 1,
  "uiDesignBriefHash": "4a797083eabb8f9c15c3b4d8c60211a9e811e9f18751ab9e37260dea7e6eb8e4",
  "uiDesignBriefVersion": "black-box-ui-design-brief-v1",
  "visualDirection": "polished operational interface with domain-specific hierarchy"
}

## Security / Workspace Constraints

# Security And Workspace Rules V1

Work only inside the assigned customer workspace.

- Do not modify the framework repository.
- Do not modify frozen inputs or compiled prompt artifacts.
- Do not write outside the approved customer workspace.
- Do not depend on hidden conversation history.
- Do not use Desktop or iCloud-managed paths.
- Do not commit or print secrets.
- Prefer environment variables and example environment files for local configuration.
- Keep generated source portable enough for independent build and startup verification.


{
  "approvedCustomerRoot": "/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers",
  "canonicalGenerationResultPath": "/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T162000/customer/generation-result.json",
  "compiledPromptMutationAllowed": false,
  "customerWorkspace": "/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T162000/customer",
  "forbiddenPaths": [
    "/Users/liuchenghan/Desktop/canonical-business-template"
  ],
  "frameworkMutationAllowed": false,
  "frozenInputMutationAllowed": false
}

## Technical / Runtime Constraints

{
  "authentication": "CODEX_MANAGED_CHATGPT_AUTH",
  "businessAcceptanceInStage2": false,
  "openAiApiKeyRequired": false,
  "preferredCodingAgent": "CODEX_CLI"
}

## Completion Checklist

- All required frozen acceptance obligations are implemented.
- All required workflows have real frontend/backend behavior where applicable.
- Backend build/tests pass when a backend exists.
- Frontend build/tests pass when a frontend exists.
- Frontend reaches backend in normal runtime configuration.
- Persistence exists for stateful customer workflows.
- Authentication and authorization exist where required.
- Loading, empty, error, disabled, unauthorized, and responsive states exist.
- No required workflow is mock-only or frontend-only.
- No obvious TODOs, placeholders, fake controls, or fake success messages remain.
- Runtime startup configuration exists.

## Structured Generation Result Instructions

The canonical filesystem result artifact is required.

You MUST write the final structured generation result to this exact absolute path:

`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T162000/customer/generation-result.json`

The customer workspace is:

`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T162000/customer`

Write the result file only after implementation is complete, generated files are finalized, and your own local build/test/startup attempts have completed.

The result file must be valid JSON only. Do not wrap it in Markdown. Do not print it only in stdout. Write the filesystem file before your final textual response.

Use this JSON shape:

```json
{
  "backendBuild": "PASS | FAIL | NOT_PRESENT",
  "compiledPromptHash": "ceec9e79c05ab0173ce3d154901da88d71809cbd731a84da88250aa034b987e7",
  "customerTests": {
    "count": 0,
    "status": "PASS | FAIL | NOT_PRESENT"
  },
  "customerWorkspace": "/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/black-box-agentic-v1-clean-e2e-benchmark-custom-print-r3-20260904T162000/customer",
  "frontendBuild": "PASS | FAIL | NOT_PRESENT",
  "generatedFilesSummary": [],
  "notes": "",
  "runtimeStartup": "PASS | FAIL | NOT_RUN",
  "schemaVersion": 1,
  "status": "GENERATED | FAILED",
  "unresolvedGenerationIssues": []
}
```

If generation fails, still write this result file with `status` set to `FAILED` and describe the unresolved issues.

Do not include canonical business acceptance claims such as requirement pass/fail or final acceptance.
