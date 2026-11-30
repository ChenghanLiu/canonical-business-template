# Autonomy-First Requirement Resolution And Chinese Rich Demo B3

Status: `BLOCKED`

## Phase A

Implemented a generic, model-assisted pre-freeze resolver in
`requirement-workflow/blackbox/requirement_resolution.py`. It preserves raw
requirements and records only material decisions with `resolutionId`, raw source
traceability, interpretation, rationale, confidence, mode, and resolved original-
language requirement text. Its strict contract uses `AUTONOMOUS` and
`HUMAN_REQUIRED`; the latter blocks freezing for consequential unsupported truth.

The compiler now freezes the resolution artifact and resolved requirement revision
into the acceptance plan, hashes both, supplies the same frozen interpretation to
the generation prompt, and prohibits repair from reinterpreting it. Regression
coverage includes Chinese key controls, English/Chinese reservation totals, refund
and undefined eligibility escalation, raw-trace validation, least-privilege source
preservation, and plan/prompt/repair propagation.

## Phase B

The immutable B2 history was inspected without modification. Its 242 candidates
were model-generated parameterized role/state/screen/viewport variants; `REQ-027`
alone contributed 54 layout observations. This was not caused by a numeric compiler
limit.

The semantic contract now requires a unique `semanticKey` for each
`BUSINESS_OBSERVABLE` fact. The generic prompt and validator reject duplicate
semantic identities and implementation leaves, and direct the model not to multiply
one fact by role, lifecycle state, screen, viewport, evidence modality, or
paraphrase. No B3 rule, sports ontology, Chinese keyword table, translation step, or
hard obligation cap was added. A 28-requirement fixture proves identity uniqueness
without asserting an arbitrary exact output count.

## Verification

- Stage 1 resolver/compiler tests: `PASS` (`70` tests).
- `git fsck --full`: `PASS`.
- `git diff --check`: `PASS`.
- `mvn test`: `PASS` (`26` tests).
- `mvn package`: `PASS`.
- `npm run build`: `PASS`.
- Full generation regression: `FAIL`.

The first blocker is `STATIC_FRONTEND_INTEGRATION_STAGE4_STATUS_MISMATCH`, owned by
the framework regression suite. In
`requirement-workflow/blackbox/generation/tests/test_frontend_integration.py`, two
static-fixture tests expect an intentional Stage 4 `FAIL`, while the current real
revalidation returns `BLOCKED` because its browser obligation is unaccounted after
adapter execution. This gate existed outside the Phase A/B changes and must be
reconciled before a fresh B3 customer is created.

## B3 Boundary

B3 did not start. No customer workspace, generated customer source, Codex whole-app
generation, adapter regeneration, repair round, runtime, delivery, or Stage 3-7
benchmark execution occurred. Thus all B3 counts are `0` or `NOT_REACHED`; no
framework mutation occurred during a benchmark because no benchmark existed.

Recommended next action: `RESOLVE_STATIC_FRONTEND_INTEGRATION_STAGE4_STATUS_MISMATCH`

AUTONOMY-FIRST REQUIREMENT RESOLUTION + JAVA/SPRING BOOT RICH CHINESE BENCHMARK B3 BLOCKED
