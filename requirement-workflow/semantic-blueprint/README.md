# Semantic Blueprint V1

Semantic Blueprint V1 is the Canonical Workflow V2 soft semantic frontend.

It runs in parallel compatibility mode:

- legacy `P1 -> P2 -> P3` remains the default path
- `SEMANTIC_BLUEPRINT_V1` is explicitly selectable
- P4-P8 core semantics are not changed by this package

Flow:

```text
RAW REQUIREMENTS
  -> Semantic Blueprint Agent V1
  -> Blueprint Validator V1
  -> Template/module catalog snapshot
  -> Blueprint to P4 compatibility adapter V1
```

The agent emits:

- `business-blueprint.json`
- `business-blueprint.yaml`
- `blueprint-validation-result.*`
- `template-catalog-snapshot.*`
- P4 compatibility artifacts such as `customer-build-spec.yaml`, `product-plan.yaml`, and `module-selection.yaml`
- prompt/model/version metadata

## CLI

```bash
python3 requirement-workflow/semantic-blueprint/semantic_blueprint_agent.py \
  --input requirements.md \
  --output requirement-workflow/runs/example/semantic-blueprint \
  --mode SEMANTIC_BLUEPRINT_V1
```

The default client is deterministic/offline and intended for local validation.
Live LLM mode is available through the same OpenAI-compatible boundary used by
other workflow phases:

```bash
python3 requirement-workflow/semantic-blueprint/semantic_blueprint_agent.py \
  --input requirements.md \
  --output requirement-workflow/runs/example/semantic-blueprint \
  --live --model "$SEMANTIC_BLUEPRINT_MODEL"
```

## Boundaries

Semantic Blueprint V1 intentionally uses semantic compression: one meaningful
capability may contain fields, statuses, actions, pages, workflows, filters,
roles, source refs, and atomic details.

The validator keeps deterministic gates for:

- schema/version presence
- unique IDs
- role/entity/workflow/navigation references
- product language as cross-cutting data
- major source section accounting
- atomic detail accounting
- template/catalog IDs
- giant-capability guard
- over-fragmentation guard

No hidden reasoning is persisted. Only structured source refs, included atomic
details, and compact grouping/template evidence are stored.

## Stage 2

Recommended next step after Stage 1:

`RUN_STAGE2_BLUEPRINT_TO_P4_ISOLATED_AB_MATERIALIZATION`
