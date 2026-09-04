# Black-Box Agentic V1 Architecture Design Report

## Top Answers

1. Is the simplified architecture feasible?

Yes. The repo already contains useful foundations for requirement understanding, provider boundaries, Docker/runtime probes, browser evidence, visual QA, bounded repair, and sanitized delivery. The main change is architectural: make observable behavior the acceptance authority.

2. What existing GitHub-baseline components can be reused?

Reuse Semantic Blueprint concepts, requirement intake, Codex/provider boundaries, framework hashing, Docker probes, build runners, P6 browser evidence collection, UI DNA/design-system assets, P7 repair safety principles, and P8 delivery sanitization.

3. What should be removed?

Remove customerInterfaceHandoff, runtime role handoff DSLs, generated-code source scanners as primary acceptance, response-wrapper modeling, controller/DTO introspection, static endpoint assumptions, and large ceremonial normal-run reports from the primary path.

4. What replaces customerInterfaceHandoff?

A smaller bundle: Frozen Acceptance Plan, UI Design Brief, Generated Black-Box Acceptance Adapter Manifest, and Evidence/Oracle Runner.

5. How will backend correctness be proven?

By real HTTP/API tests against the running customer backend, with status checks, response semantics, read-back, persisted state, workflow transitions, authorization checks, side effects, and negative cases.

6. How will frontend/backend integration be proven?

By real browser E2E through the served frontend, including login, clicks, form submissions, network observation, console checks, screenshots, UI state checks, and persisted read-back where useful.

7. How will UI quality be guaranteed?

By a Visual QA layer that combines deterministic layout/network/console/accessibility checks with review against a compact canonical UI quality contract.

8. How will UI diversity be preserved?

By reusing the UI foundation as a design system while requiring a domain-derived UI Design Brief and lightweight composition fingerprint. Fixed page composition is not required.

9. How is Codex prevented from grading itself?

Codex may generate customer code and adapters, but the frozen Acceptance Plan and oracle are controlled by the framework. Deterministic execution assigns PASS/FAIL/BLOCKED from captured evidence.

10. What are the implementation stages?

Acceptance Plan, Codex generation boundary, backend black-box acceptance, browser E2E/state isolation, visual QA/diversity, bounded repair, portable delivery, then one clean benchmark.

11. What is the expected complexity reduction versus the previous architecture?

High. The framework stops modeling arbitrary customer internals and instead validates through HTTP/browser behavior. Customer-specific adapter code handles generated runtime shape, while the framework stays generic.

## Repository Gate

- Active repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`
- Forbidden legacy repository was not read or used.
- `pwd` matched the active repository.
- `git status` was clean.
- `git fsck --full` produced no errors.

## Design Package

Created:

- `BLACK_BOX_AGENTIC_V1_ARCHITECTURE.md`
- `BLACK_BOX_AGENTIC_V1_REUSE_AUDIT.md`
- `BLACK_BOX_AGENTIC_V1_ACCEPTANCE_MODEL.md`
- `BLACK_BOX_AGENTIC_V1_UI_ARCHITECTURE.md`
- `BLACK_BOX_AGENTIC_V1_IMPLEMENTATION_ROADMAP.md`
- `BLACK_BOX_AGENTIC_V1_ARCHITECTURE_DESIGN_REPORT.md`

## Acceptance Test Generation Strategy

Ranked options:

1. Hybrid: deterministic framework owns test intent/oracle, Codex generates only runtime adapters.
2. Codex generates full executable tests from frozen Acceptance Plan, framework executes and protects them.
3. Framework compiles executable black-box tests directly from Acceptance Plan.

Recommended: Hybrid.

Reason:

The hybrid model avoids rebuilding a large runtime-interface DSL while preventing Codex from defining business success. It lets generated adapters handle endpoint paths, response wrappers, selectors, and login mechanics. The deterministic oracle still verifies frozen business outcomes.

## Semantic Blueprint Assessment

Semantic Blueprint remains useful if reframed.

Keep it for:

- requirement completeness
- actor/workflow interpretation
- semantic compression
- source traceability
- acceptance planning
- Codex implementation quality

Do not keep it as:

- runtime implementation contract
- role-to-runtime-role formalization authority
- source-shape validator
- reason to preserve old P5/P6 internal modeling

## Core Risks And Mitigations

Generated adapter cheating:

- require captured HTTP/browser/network evidence
- require read-back for stateful obligations
- reject adapter-only claimed results

Insufficient requirement decomposition:

- freeze Acceptance Plan only after `Unaccounted Required Obligations = 0`
- preserve source refs and negative conditions

Flaky browser tests:

- use stable selectors where possible
- capture screenshots, console, and network evidence
- isolate state per layer

Repair overfitting:

- max two rounds
- full affected revalidation after repair
- final full suite before delivery

Visual subjectivity:

- deterministic checks cover objective failures
- AI/human review handles polish and domain fit
- composition fingerprint flags unjustified clone risk

Latency:

- reuse immutable build artifacts
- reset mutable database state rather than rebuilding images unnecessarily
- parallelize independent builds/checks only

## Required Lines

Architecture = REQUIREMENTS_DRIVEN_BLACK_BOX_AGENTIC_V1

Primary Validation Principle = OBSERVABLE_BEHAVIOR

Custom Runtime Interface DSL Required = NO

Generated Source Scanning Required For Primary Acceptance = NO

Backend Black-Box Acceptance = REQUIRED

Browser Black-Box Acceptance = REQUIRED

Visual QA = REQUIRED

Requirements Coverage = REQUIRED

Bounded Codex Repair = REQUIRED

Maximum Repair Rounds = 2

Canonical UI Generic Work Reused As Design System = YES_IF_AVAILABLE

Fixed Page Composition Required = NO

UI Composition Diversity Required = YES

Customer-Specific Executable Acceptance Adapters Allowed = YES

Acceptance Oracle Controlled By Coding Agent = NO

Framework Implementation Performed In This Task = NO

Fresh Customer Generated In This Task = NO

## Final Decision

PROCEED_WITH_BLACK_BOX_AGENTIC_V1

BLACK-BOX AGENTIC V1 ARCHITECTURE DESIGN COMPLETE
