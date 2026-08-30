# Canonical Workflow V2 Capability Boundaries

Baseline ID = canonical-workflow-v2-generalization-baseline

## Proven

- Entity/list/detail/form surfaces.
- Relationships and selector-style cross-entity references.
- Search and filter surfaces where represented in Blueprint/P4 outputs.
- Role-scoped navigation and role capability assignments.
- Stateful workflows as bounded generated status/action flows.
- Dashboard composition.
- Localization for proven Chinese benchmark systems without hard-coding Chinese globally.
- Demo data and local media acquisition.
- Notifications/announcements as generic operational content.
- P8 portable delivery with verified archive boundary.

## Partially Proven

- Rich transactional workflows are represented as generated CRUD/status/demo-logic surfaces unless a deterministic primitive already exists.
- Bounded cross-entity effects are supported where expressed through generated relationships/status transitions, but production-grade locking and settlement semantics are not part of the baseline.
- Complex media, certification, and institutional concepts are materialized generically and validated by visible/runtime evidence, not by domain-specific framework rules.

## Not Yet Proven

- Production payment settlement.
- External messaging delivery.
- Real enterprise HR/SSO integration.
- Real third-party certification authority integration.
- Production high-concurrency seat/capacity locking.
- Production queue/event-sourcing semantics.
- Real certificate signing or document signing.

## Non-Production Defaults

Generated showcase systems default to non-production behavior for payments, external messaging, identity integrations, high-concurrency locking, real financial settlement, and real certification/institution integrations unless explicitly supported by a future generic capability.

## Future Agentic Switch Criteria

Reconsider agentic P4 only if multiple unrelated open-world semantics repeatedly require deterministic primitives, P4 systematically flattens rich Blueprint semantics, patch-hell threshold is reached across domains, or materialization cost grows faster than validation benefit.

## Future Framework Change Requirements

Any future baseline-changing framework modification must include generic justification, affected contract, focused tests, baseline divergence acknowledgement, appropriate regression tier, and explicit new-baseline promotion only after validation.

Capability Boundary Document Created = YES
