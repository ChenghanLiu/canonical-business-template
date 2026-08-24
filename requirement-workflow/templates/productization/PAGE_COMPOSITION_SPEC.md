# Page Composition Spec

Purpose: define ordered page sections so conversions can vary composition without rewriting the design system.

Use existing Golden UI components first. Compose them differently for the customer's domain and user priorities.

Design sequence:

```text
REUSE -> COMPOSE -> VARY -> INVENT
```

1. Reuse existing Golden UI components.
2. Compose existing components/archetypes differently.
3. Vary controlled presentation variables.
4. Invent a new component/layout only when the first three cannot satisfy the normalized requirement.

## Composition Table

| Page | Route | Target role | Ordered sections | Primary section | Golden components/archetypes | Variation rationale |
| --- | --- | --- | --- | --- | --- | --- |
| Homepage | `/` | Anonymous/customer | 1. Hero 2. `[section]` 3. `[section]` | Hero | HeroSection, QuickActionCard, EntityCard, SectionHeader |  |
| `[page]` | `[route]` | `[role]` | 1. 2. 3. |  |  |  |

## Section Rules

- Do not prescribe one homepage order for every system.
- Do not preserve identical section order without domain reason.
- Do not invent new layout structures when composition and controlled variation would satisfy the requirement.
- Keep loading, empty, error, media, form, and responsive behavior from the Golden UI.
- Do not use one-card-fits-all rendering. Compose records differently by role, page purpose, and task.
- Account centers should favor summaries, grouped activity, compact rows/feeds, and quick actions.
- Operational workspaces should favor queues, status filters, attention states, tables, and inline actions.

## Component Variant Rules

Allowed controlled variants should use the same tokens and interaction rules.

| Component/archetype | Candidate variants | Notes |
| --- | --- | --- |
| EntityCard | image-dominant, balanced, compact, metadata-heavy | Select based on media/information density |
| Hero | split, full-bleed, editorial, search-centered, destination | Select based on homepage purpose and visual direction |
| SectionHeader | centered, editorial-left, compact | Select based on page rhythm |
| Data/list | grid, horizontal-card, structured-list | Select based on user task and scan density |

## Invention Justification

| Proposed new component/layout | Why reuse/compose/vary cannot satisfy | Quality risk | Validation plan |
| --- | --- | --- | --- |
|  |  |  |  |

## Validation

- [ ] Major pages have ordered sections before implementation.
- [ ] Composition differs where domain/user priorities warrant.
- [ ] Identical Golden Master composition is marked `SAME_BY_DESIGN` with justification.
- [ ] New major components/layouts have written justification.
- [ ] Composition preserves Golden UI quality floor.
