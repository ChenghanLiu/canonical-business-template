# Canonical Mapper V1.1

Canonical Mapper V1.1 automates P2 only.

It consumes P1 `customer-requirements.yaml` after P1 has passed and produces:

- `canonical-mapping.yaml`
- `role-capability-matrix.yaml`
- `module-selection.yaml`
- `domain-extension-plan.yaml`
- `canonical-escape-plan.yaml`
- `mapping-result.yaml`
- optional `mapping-review-questions.md`

## What P2 Does

P2 answers how Canonical should implement the normalized customer intent:

- map requirements to Canonical modules
- account atomic child requirements through proven parent mappings when direct capability mappings would be the wrong granularity
- pass cross-cutting requirements such as product language and demo/non-production policy forward without inventing fake business capabilities
- classify strategies as `DIRECT_REUSE`, `CONFIGURATION_RELABEL`, `DOMAIN_EXTENSION`, `CUSTOMER_SUPPORTING_ENTITY`, or `CANONICAL_ESCAPE_REQUIRED`
- derive module selection from mapped requirements, dependencies, and explicit exclusions
- map roles, capabilities, data scope, workflow actions, statuses, and invariant ownership
- preserve explicit P1 roles with `p1RoleId` and `displayName`
- preserve negative capabilities
- enforce `NO CAPABILITY -> NO SURFACE`
- prevent ADMIN from becoming a universal business persona
- create typed domain-extension plans when Canonical owns the lifecycle but customer data is specific
- create customer supporting entity plans when independent customer-owned entities are referenced by Canonical workflows
- create escape plans and review questions when Canonical V1 cannot safely represent a requirement

## Traceability Accounting

P2 separates requirement identity from capability mapping. Every REQUIRED
requirement remains present in the P2 trace, but it may be accounted in one of
several explicit ways:

- `DIRECTLY_MAPPED`: the requirement owns independent module, workflow, role,
  capability, or stateful-operation mapping semantics.
- `ACCOUNTED_BY_PARENT_MAPPING`: an atomic child requirement is inside a
  source-proven parent scope that is directly mapped. The child requirement ID
  is still carried into P3 as its own implementation obligation.
- `CROSS_CUTTING_PASSTHROUGH`: a global requirement such as product language,
  demo/non-production policy, or global UI constraint flows downstream without
  a fake capability mapping.
- `UNMAPPED` or `BLOCKED`: a REQUIRED requirement is not safely accounted and
  P2 must not pass.
- `NOT_APPLICABLE`: non-required rows or justified non-applicable requirements
  do not block.

Parent accounting is conservative. It requires source hierarchy, shared
semantic grouping, or equivalent evidence; P2 must not assign an ambiguous
child to a parent merely because strings look similar.

## V1.1 Hardening Rules

- Mapped requirements plus allowed role capabilities plus Canonical dependencies form the minimum enabled module closure.
- A module referenced by an active mapping cannot remain disabled at P2 PASS.
- Safe split-artifact contradictions are repaired deterministically, such as `MEDIA` mapped but accidentally disabled.
- True explicit exclusions that conflict with required capabilities produce `MANUAL_REVIEW_REQUIRED`.
- Explicit P1 business roles are preserved by default. Role merge/split requires explicit rationale and must not erase negative requirements.
- Data scopes stay distinct: `OWN`, `ASSIGNED`, `ALL`, `PUBLIC`, and `SCOPED`.
- P2 distinguishes self-service, assisted operation, management, execution, and audit intents.
- Escape is last resort after direct reuse, relabel, domain extension, and supporting entity checks.
- `mapping-result.yaml` includes `explicitRoleCoverage`, `moduleMappingConflictCount`, `supportingEntityCount`, and escape recheck metrics.

## What P2 Does Not Do

P2 does not choose UI DNA, visual style, media assets, card layout, chart visual type, Vue components, Java classes, SQL, Docker changes, or customer source code.

## CLI

```bash
python3 requirement-workflow/mapper/canonical_mapper.py \
  --input requirement-workflow/runs/demo/p1/customer-requirements.yaml \
  --output requirement-workflow/runs/demo/p2
```

Fixture mode:

```bash
python3 requirement-workflow/mapper/canonical_mapper.py \
  --input requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml \
  --fixture requirement-workflow/mapper/fixtures/model-responses/schema-repair.yaml \
  --output /tmp/p2
```

Live mode uses an OpenAI-compatible chat-completions endpoint:

```bash
OPENAI_API_KEY=... python3 requirement-workflow/mapper/canonical_mapper.py \
  --input requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml \
  --output /tmp/p2 \
  --live \
  --model gpt-5-mini
```

No API key is committed or required for tests.

## Human Decisions

Use `mapping-decisions.yaml` through `--decisions` when a human has resolved a P2 ambiguity. The mapper reruns with those decisions as data.

## Validation

The mapper validates schema shape, cross-artifact consistency, module references, disabled-module conflicts, role grants/denials, data scopes, domain-extension parents, escape references, and P3/P4 leakage.

Generated P2 output can be checked with:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --p2-dir /tmp/p2 \
  --p1 requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml
```

## P3 Handoff

When `mapping-result.yaml` has `status: PASS`, P3 may consume the P1 and P2 artifacts. `MANUAL_REVIEW_REQUIRED` and `FAIL` block P3.
