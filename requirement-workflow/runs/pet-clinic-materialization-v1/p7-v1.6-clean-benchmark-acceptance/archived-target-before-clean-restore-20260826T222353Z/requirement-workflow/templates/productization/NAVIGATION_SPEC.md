# Navigation Spec

Purpose: define role-aware, task-oriented navigation before frontend implementation.

## Navigation Groups

| Group | Visible to | Items | User goal | Notes |
| --- | --- | --- | --- | --- |
| `[group label]` | `[roles]` | `[items]` | `[goal]` |  |

## Navigation Items

| Label | Route | Visible to | User task | Primary/secondary | Overlap check |
| --- | --- | --- | --- | --- | --- |
| `[label]` | `[route]` | `[roles]` | `[task]` | `[primary/secondary]` | `[none or resolved]` |

## Duplicate / Overlap Detection

If two destinations serve the same user goal, the Conversion Agent must:

- merge them
- establish a clear hierarchy
- or rename them to make the distinction obvious

Example failure:

`Explore -> Resource -> Equipment Kit` and `Equipment -> Equipment` overlap and must be resolved.

## CTA Rules

Every major CTA describes the result of clicking it.

Bad: `Explore`, `Open`, `Browse`, `Manage`, `Go`

Better: domain-specific action labels such as `租赁雪具`, `预约教练`, `购买门票`.

Generic CTAs require unmistakable context.

## Validation

- [ ] Navigation is task-oriented.
- [ ] Navigation labels are domain-specific.
- [ ] Navigation is role-aware.
- [ ] No semantic duplicate remains unresolved.
- [ ] No duplicate primary action appears in one viewport without documented justification.
