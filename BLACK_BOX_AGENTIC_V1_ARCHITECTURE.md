# Black-Box Agentic V1 Architecture

Architecture = REQUIREMENTS_DRIVEN_BLACK_BOX_AGENTIC_V1
Primary Validation Principle = OBSERVABLE_BEHAVIOR

## Purpose

Black-Box Agentic V1 is a simplified customer-system generation and acceptance pipeline. Its quality standard is not whether a generated application matches a framework-invented internal shape. Its quality standard is whether the running customer system satisfies the customer's requirements through executable evidence.

Core rule:

```text
Validate observable behavior, not internal implementation shape.
```

## Target Flow

```text
Raw Customer Requirements
        |
        v
Requirements Understanding / Acceptance Planning
        |
        v
Frozen Acceptance Plan + UI Design Brief
        |
        v
Codex Customer-System Generation
        |
        v
Build + Runtime Startup
        |
        v
Requirements Coverage Validation
        |
        v
Backend/API Black-Box E2E
        |
        v
Fresh Runtime / State Isolation
        |
        v
Browser Black-Box E2E
        |
        v
Visual/UI Quality Validation
        |
        v
Findings
        |
        v
Bounded Codex Repair
        |
        v
Full Revalidation
        |
        v
Portable Delivery
```

## Central Artifacts

V1 should have one central machine-readable customer truth after requirements analysis: the Acceptance Plan.

The plan states what must be proven. It must not prescribe Java class names, DTO names, controller structure, response wrappers, frontend source files, enum names, database naming, or package layout.

Recommended high-level shape:

```yaml
schemaVersion: 1
system:
  name: string
  domain: string
actors:
  - actorId: string
    name: string
obligations:
  - requirementId: R-001
    description: string
    actor: actorId
    preconditions: []
    action: string
    expectedResult: string
    validationStrength: REQUIRED
    backendApiRequired: true
    browserRequired: true
    visualRequired: false
    negativeCase: false
    persistenceRequired: true
    sideEffects: []
    authorizationExpectation: string
qualityGates:
  backendBlackBox: REQUIRED
  browserBlackBox: REQUIRED
  visualQa: REQUIRED
  deliveryVerification: REQUIRED
```

## Oracle Separation

The frozen Acceptance Plan owns expected business outcomes. Generated customer-specific adapters may know how to interact with the generated system, but they may not define pass/fail truth.

```text
Adapter: how to log in, call an endpoint, click a button, extract an id.
Oracle: what state, authorization result, side effect, persisted record, or UI evidence is required.
```

This replaces the old trend toward a generic runtime-interface DSL. The framework should not model arbitrary response wrappers. It should execute adapters, capture evidence, and compare actual outcomes to frozen obligations.

## Generated Acceptance Adapters

Customer-specific executable acceptance adapters are allowed and preferred over generic source scanners. They are generated after the Acceptance Plan is frozen.

They may encode:

- actual endpoint paths
- login mechanics
- response-wrapper extraction
- created-record id extraction
- browser routes and selectors
- setup data needed for a workflow

They may not encode:

- whether an obligation is required
- expected business state
- final pass/fail declaration
- relaxed quality thresholds
- replacement requirements

## Deterministic Framework Responsibilities

The generic framework owns:

- artifact freezing and hashing
- workspace and framework boundary protection
- build execution
- Docker/runtime startup
- database/state isolation between validation layers
- black-box API test execution
- browser E2E execution
- screenshots, console, network, and persistence evidence capture
- visual quality checks
- finding classification
- bounded repair orchestration
- full revalidation
- delivery sanitization and archive verification

## What Replaces customerInterfaceHandoff

The replacement is smaller:

```text
Frozen Acceptance Plan
+ UI Design Brief
+ Generated Black-Box Acceptance Adapter Manifest
+ Evidence/Oracle Runner
```

The adapter manifest describes executable adapter entrypoints and evidence outputs. It does not describe generated implementation internals. The oracle runner reads the frozen obligations and the captured evidence, then assigns PASS, FAIL, or BLOCKED for each obligation.

## Build And Runtime Gates

Before acceptance:

- backend build/test must pass when present
- frontend build must pass when present
- runtime must start through project-declared commands, preferably Docker Compose
- readiness must be proven by a generic health endpoint or equivalent HTTP reachability
- no acceptance layer may run against stale source/build/runtime identity

## Backend Black-Box Standard

Backend acceptance uses real HTTP interactions against the running customer backend. Evidence should combine appropriate checks:

- HTTP status
- response semantics
- read-back query
- persisted state
- workflow state transition
- authorization result
- cross-entity side effect
- negative condition rejection

Internal source organization is not primary evidence.

## Browser Black-Box Standard

Browser acceptance uses a real served frontend. It must:

- authenticate through the real login flow where login exists
- click real controls
- submit real forms
- observe backend requests
- verify final UI state
- capture screenshots for important states
- fail on unexpected required-network 4xx/5xx, failed fetches, and console errors
- verify persisted state where useful

## State Isolation

API validation and browser validation must not contaminate each other. V1 should use simple isolation:

- one immutable built source identity
- fresh database/runtime state per major acceptance layer
- deterministic seed/setup per layer
- final full revalidation from a clean state

## Finding Model

Keep the finding model small:

- CUSTOMER_CODE
- ACCEPTANCE_TEST
- FRAMEWORK
- ENVIRONMENT
- UI_QUALITY
- DELIVERY

Each finding must include affected requirement IDs, expected result, actual result, evidence, owner, and repair eligibility.

## Repair

Codex repair receives:

- immutable acceptance expectations
- failing requirement IDs
- API requests/responses
- browser screenshots
- console/network evidence
- expected vs actual state
- customer source

Codex repair may modify only customer source. It may not modify requirements, the acceptance oracle, framework code, or quality thresholds.

Maximum repair rounds: 2.

## Final Gate

```text
Requirements Coverage = PASS
Backend Black-Box = PASS
Browser Black-Box = PASS
Visual QA = PASS
Delivery Verification = PASS
=> ACCEPTED
```

## Complexity Budget

- no custom runtime-interface DSL
- no source regex discovery as primary acceptance authority
- no domain-specific production rules
- no role-runtime formalization unless required for adapter execution
- no response-wrapper taxonomy inside the generic framework
- no more than one central Acceptance Plan format
- no more than one small finding model
- no more than one bounded customer-repair loop
- normal run reports stay concise; machine evidence may be detailed

## Conceptual Example

Requirement:

Requester creates and submits a request. Approver approves it. Administrator completes fulfillment. Insufficient resource prevents fulfillment.

Acceptance Plan:

- R-001 Requester can create draft request.
- R-002 Requester can submit draft request and state becomes SUBMITTED.
- R-003 Approver can approve submitted request and state becomes APPROVED.
- R-004 Administrator can fulfill approved request and state becomes FULFILLED.
- R-005 Fulfillment fails when required resource is insufficient.
- R-006 Unauthorized actors cannot approve or fulfill.

API adapter:

- logs in as requester, approver, and administrator
- calls generated endpoints
- extracts generated ids
- captures read-back records

Oracle:

- verifies states and persisted records
- verifies resource count changes
- verifies insufficient-resource rejection
- verifies unauthorized status and unchanged state

Browser adapter:

- performs the same workflow through real UI routes and controls
- captures screenshots and network evidence
- verifies visible state changes and persisted read-back

The generic framework never needs to know controller names, DTO names, Java packages, or Vue component names.

