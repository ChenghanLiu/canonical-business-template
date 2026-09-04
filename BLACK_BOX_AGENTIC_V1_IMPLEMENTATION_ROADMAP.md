# Black-Box Agentic V1 Implementation Roadmap

This roadmap is intentionally small. It does not implement the architecture in this task.

## Stage 1: Acceptance Plan And Traceability

Build:

- Acceptance Plan schema
- plan compiler from raw requirements or Semantic Blueprint output
- obligation IDs and source refs
- `Unaccounted Required Obligations = 0` gate
- small result format

Reuse:

- requirement compiler concepts
- Semantic Blueprint semantic compression
- artifact/schema validation patterns

Exit:

- frozen Acceptance Plan with atomic obligations
- no implementation-specific fields

## Stage 2: Codex Provider And Customer Workspace Boundary

Build:

- Codex CLI generation runner
- frozen inputs passed to Codex: requirements, Acceptance Plan, UI Design Brief, UI foundation, technical constraints
- framework/customer workspace guard
- source hash identity
- adapter-generation boundary

Reuse:

- executor provider-boundary concepts
- protected framework hashing
- workspace safety checks

Exit:

- generated customer source
- generated black-box adapter manifest
- source identity captured

## Stage 3: Backend Black-Box Acceptance

Build:

- API acceptance runner
- adapter execution harness
- oracle evaluator against frozen obligations
- HTTP capture and read-back evidence
- negative testing support

Reuse:

- P5 command/build/runtime helpers
- Docker/runtime probes

Exit:

- backend obligation statuses PASS/FAIL/BLOCKED

## Stage 4: Browser E2E And State Isolation

Build:

- Playwright/browser runner driven by adapter manifest
- fresh runtime/database reset per layer
- console/network gate
- screenshot capture
- browser evidence mapped to requirement IDs

Reuse:

- P6 browser sample concepts
- Docker runtime identity lessons

Exit:

- browser obligation statuses PASS/FAIL/BLOCKED

## Stage 5: Visual QA And UI Diversity

Build:

- UI Design Brief schema
- deterministic layout checks
- visual QA result model
- composition fingerprint review aid

Reuse:

- UI DNA
- UI System
- UI Conversion Rules
- Visual QA Checklist
- UI component foundation

Exit:

- Visual QA PASS/FAIL with actionable findings

## Stage 6: Bounded Repair

Build:

- small finding model
- max-2 customer-code repair loop
- frozen oracle protection
- full affected black-box revalidation after each round

Reuse:

- P7 customer-only repair boundary
- transaction/rollback/freshness principles

Exit:

- repaired customer source or first blocking owner

## Stage 7: Portable Delivery

Build:

- accepted source hash gate
- sanitized delivery staging
- archive verification
- concise delivery report

Reuse:

- P8 delivery sanitizer
- archive verification patterns

Exit:

- portable customer delivery
- verified archive

## Stage 8: One Clean Benchmark

Run one fresh small/medium domain benchmark after implementation exists.

Do not add domain-specific framework rules during the benchmark. Record:

- requirements coverage
- backend black-box result
- browser black-box result
- visual QA result
- repair rounds
- delivery path
- total duration
- first blocker if any

## Safe Parallelism

Allowed:

- backend build, frontend build, and static quality checks when they do not mutate shared state
- artifact validation and source hash capture

Not allowed:

- stateful API and browser acceptance against the same mutable database at the same time
- repair and validation concurrently against the same customer workspace

## Performance Targets

For small/medium systems:

- generation remains the dominant AI time
- black-box validation should take minutes, not hours
- repair is bounded to two rounds
- Docker images/builds are reused when source identity is unchanged
- mutable state is reset without rebuilding immutable source artifacts

