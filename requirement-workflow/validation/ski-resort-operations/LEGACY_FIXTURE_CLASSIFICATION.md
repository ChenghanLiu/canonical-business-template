# Ski Resort Legacy Fixture Classification

The files under `requirement-workflow/validation/ski-resort-operations/normalized/` are retained as a legacy mixed-stage regression fixture.

They are valuable because they preserve a real normalized Ski Resort acceptance package, but `customer-spec.yaml` currently mixes three concerns that V1 now separates:

- P1 customer intent: system identity, locale, actors, actor goals, capabilities, entities, workflows, lifecycle expectations, invariants, non-functional requirements, integrations, media needs, reporting expectations, exclusions, unresolved items, conflicts, and assumptions.
- P2 Canonical mapping: module selection, direct reuse/domain adaptation/new module classifications, role permission mapping, data scope, implementation owner, escape hatches, and status/action mappings.
- P3 product planning: UI preset, page archetypes, navigation concept, role landing pages, media opportunity plan, terminology, homepage/listing/detail/auth/dashboard choices, and analytics/chart plan.

V1 normalized fixtures derived from the ski material live under `requirement-workflow/fixtures/valid-ski-v1/`.

Do not delete the legacy package. It continues to serve regression value for prompt-era compiler output and architecture/productization validation.
