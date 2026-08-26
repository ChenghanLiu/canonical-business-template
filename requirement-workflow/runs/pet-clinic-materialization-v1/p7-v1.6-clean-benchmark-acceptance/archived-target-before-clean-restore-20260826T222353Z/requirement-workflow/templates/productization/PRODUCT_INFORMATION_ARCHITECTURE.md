# Product Information Architecture

Purpose: define the product's customer-facing structure before implementation.

Do not derive navigation directly from backend entities, database tables, or generic Golden Master modules. Navigation reflects user tasks.

## Product Structure

| Area | Target users | User task | Customer-facing label | Notes |
| --- | --- | --- | --- | --- |
| Public discovery | Anonymous, customer | Understand the product and start primary journeys | `[label]` |  |
| Primary service 1 | `[role]` | `[task]` | `[label]` |  |
| Primary service 2 | `[role]` | `[task]` | `[label]` |  |
| Authenticated center | `[role]` | View/manage personal activity | `[label]` |  |
| Operational workspace | `[staff role]` | Perform staff operations | `[label]` |  |
| Administration | ADMIN | Manage platform and analytics | `[label]` |  |

## Route Grouping

| Route group | Role | Purpose | Include | Exclude |
| --- | --- | --- | --- | --- |
| `/` | Anonymous/customer | Product discovery | Hero, major actions, featured content | Internal KPIs, developer copy |
| `[route]` | `[role]` | `[purpose]` | `[content]` | `[forbidden content]` |

## IA Validation

- [ ] Customer-facing structure is task-oriented.
- [ ] Backend entities are not copied directly into navigation.
- [ ] Generic Golden Master modules are not visible unless they are true customer terms.
- [ ] Role-specific operational information appears only in appropriate authenticated surfaces.
- [ ] Every major required customer journey has an obvious route.
