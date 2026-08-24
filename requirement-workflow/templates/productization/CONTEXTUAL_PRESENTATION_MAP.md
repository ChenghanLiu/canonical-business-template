# Contextual Presentation Map

Purpose: ensure data is composed into product experiences instead of merely rendered.

Core principle:

```text
DATA MUST BE COMPOSED INTO PRODUCT EXPERIENCES, NOT MERELY RENDERED.
```

Do not default to:

```text
API response -> generic v-for -> identical large white cards -> printed raw fields
```

Presentation must derive from:

```text
Entity + Role + Page Purpose + User Task
```

## Presentation Matrix

| Entity | Context / Page | Role | User Task | Presentation | Density | Primary Action | Media Treatment | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[entity]` | Homepage | Anonymous/customer | Discover | Media-rich promotional card | Comfortable |  | Cover/hero/thumbnail |  |
| `[entity]` | Booking or purchase flow | Customer/member | Decide and act | Availability/service card | Comfortable |  | Relevant thumbnail/profile |  |
| `[entity]` | Account center | Customer/member | Scan own activity | Compact activity card/feed row | Compact |  | Minimal or thumbnail |  |
| `[entity]` | Operational workspace | Staff/provider | Process queue | Table/actionable queue | Compact |  | Thumbnail only when useful |  |
| `[entity]` | Admin | Admin | Manage/audit | Management table/dashboard panel | Compact |  | Optional preview |  |

## Account Center Rule

A personal account center should not default to one huge card per record. Prefer:

- summary
- upcoming items
- compact history
- grouped activity
- tabs/sections
- transaction feed
- relevant quick actions

## Operational Workspace Rule

Operational roles need task-oriented surfaces:

- queues
- tables
- actionable lists
- status filters
- pending/attention states
- inline actions where useful

Do not turn service/provider workspaces into passive history pages.

Apply `NO CAPABILITY -> NO SURFACE` when composing these pages. If a role cannot complete the workflow action, hide or block the navigation item, route, tab, form, and CTA instead of leaving a `DEAD_SURFACE`.

## Dashboard Typology

| Dashboard Type | Purpose | Typical Presentation |
| --- | --- | --- |
| Executive / Admin Dashboard | Overview and trends | KPIs, charts, alerts, summaries |
| Operational Dashboard | Do work | Queues, pending actions, filters, exceptions, shortcuts |
| Personal Workspace | My upcoming work/activity | Next booking/task, schedule, recent history |
| Account Center | Customer-owned activity/assets | Orders, bookings, wallet, tickets, profile |

## Compact Vs Expanded Data

Not every record deserves a 300px card. Use table rows, compact cards, grouped sections, timelines, list items, calendar/schedule views, or transaction rows where they support the task better.
