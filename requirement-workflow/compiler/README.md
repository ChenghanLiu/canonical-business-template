# Requirement Compiler V1

Requirement Compiler V1 automates P1 of Canonical Conversion Workflow V1.

It converts raw customer requirement text into `customer-requirements.yaml`: a normalized, machine-readable description of what the customer wants. It stops before Canonical mapping, product planning, and implementation.

## P1 Owns

- system identity and purpose
- locale/language requirements
- actors and actor goals
- capabilities and data scope when stated
- negative requirements and prohibitions
- entities/concepts
- workflows, states, transitions, and completion semantics
- invariants
- non-functional requirements
- explicit technical constraints
- explicit UI/media/analytics requirements as customer intent
- integrations, exclusions, assumptions, conflicts, unresolved items, traceability

## P1 Does Not Own

- Canonical module choices
- `DIRECT_REUSE` / `DOMAIN_EXTENSION` decisions
- UI DNA preset choices
- chart library/type choices
- Java/Vue/database architecture
- customer code generation
- product planning

## Input

Supported input formats:

- `.md`
- `.txt`

## Output

Each run writes a predictable directory:

```text
requirement-workflow/runs/<run-id>/
  input/
    requirements.md
  p1/
    customer-requirements.yaml
    requirement-assumptions.md
    requirement-conflicts.md
    requirement-unresolved.md
    clarification-questions.md
    compilation-result.yaml
    metadata.yaml
```

Empty Markdown finding files are omitted.

## Offline Fixture Mode

```bash
python3 requirement-workflow/compiler/requirement_compiler.py \
  --input requirement-workflow/compiler/fixtures/inputs/simple-valid.md \
  --fixture requirement-workflow/compiler/fixtures/model-responses/simple-valid.json \
  --output requirement-workflow/runs/simple-valid
```

Fixture mode uses `FakeModelClient` and requires no API credentials.

## Heuristic Offline Mode

```bash
python3 requirement-workflow/compiler/requirement_compiler.py \
  --input requirement-workflow/compiler/fixtures/inputs/simple-valid.md \
  --output requirement-workflow/runs/heuristic-simple
```

This deterministic mode is conservative and intended for local smoke use.

### V1.1 Action-vs-data-field clarification contract

In heuristic offline mode, actor-ownership clarification is downstream of
semantic classification. P1 first classifies each structured requirement item as
an action, system/display behavior, state/outcome, data requirement, data field,
or other item. It emits `Which actor owns the referenced critical action?` only
for a classified critical human action whose actor is unresolved after same-line
and section-context actor resolution.

Structured field lists such as `维修记录至少包含： - 负责人` and `Maintenance
record includes: - Owner` are data-field requirements. A noun token such as
`负责人` or `Owner` cannot trigger actor clarification by keyword alone.

Chinese role-scoped action lists such as `客户可以： - 提交租赁申请` and
`运营员工可以： - 确认设备已归还` preserve the section actor for the listed
actions.

## Live Mode

```bash
OPENAI_API_KEY=... REQUIREMENT_COMPILER_MODEL=gpt-5-mini \
python3 requirement-workflow/compiler/requirement_compiler.py \
  --input customer-input/requirements.md \
  --output requirement-workflow/runs/live-smoke \
  --live
```

The live provider is OpenAI-compatible and reads configuration from environment variables. No credentials are stored.

## Clarification Loop

For `MANUAL_REVIEW_REQUIRED`, answer blocking items in a small YAML/JSON file:

```yaml
resolveUnresolved:
  - UNR-001
actors:
  - id: OPERATOR
    name: 运营人员
    goals:
      - Confirm customer orders.
```

Then rerun with:

```bash
python3 requirement-workflow/compiler/requirement_compiler.py \
  --input requirement-workflow/compiler/fixtures/inputs/ambiguous.md \
  --fixture requirement-workflow/compiler/fixtures/model-responses/ambiguous.json \
  --clarifications requirement-workflow/compiler/fixtures/clarifications/ambiguous-resolved.yaml \
  --output requirement-workflow/runs/ambiguous-resolved
```

## Validation

The compiler writes `compilation-result.yaml` with schema validation, semantic gate status, counts, repair attempts, and `nextPhaseAllowed`.

P1 `PASS` allows P2. `MANUAL_REVIEW_REQUIRED` and `FAIL` block P2.

## Future P2 Mapper

P2 Canonical Mapper V1 should consume `customer-requirements.yaml` only after P1 returns `PASS`.
