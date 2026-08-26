# Homepage Spec

Purpose: prevent public homepages from becoming operational dashboards.

## Homepage Role

| Field | Decision |
| --- | --- |
| Primary audience | `[anonymous/customer/member]` |
| First-viewport question | `[what should the user understand?]` |
| Primary CTA | `[domain action]` |
| Secondary CTA | `[domain action]` |
| Media strategy | `[customer image / existing media / Golden media placeholder]` |
| Golden UI archetype | `[Hero archetype]` |

## Required Structure

For customer-facing systems, normally prioritize:

1. brand/product identity
2. primary value proposition
3. major user actions
4. important services/categories
5. featured/recommended content
6. announcements/events/content where relevant
7. trust/context information
8. footer/support

Use the Golden Master Hero architecture whenever appropriate. If final imagery is unavailable, keep the image area and use the Golden UI media placeholder.

## Public KPI Rule

Operational KPIs must not appear on public homepages unless they have direct customer value.

Normally inappropriate for anonymous users:

- total database equipment count
- rental order count
- revenue
- number of bookings
- internal inventory metrics
- staff workload

Customer-useful stats may appear only when intentionally designed as marketing/trust information.

## 5-Second Test

Within approximately five seconds, an anonymous user should understand:

1. what this system/service is
2. what the primary customer actions are
3. where to start

If they must click `Explore` to discover what the product does, the homepage likely fails.

## Validation

- [ ] Strong visual hierarchy.
- [ ] One dominant visual focal point.
- [ ] Clear value proposition.
- [ ] Clear primary CTA.
- [ ] No duplicate Login or duplicate primary actions in the first viewport.
- [ ] No developer copy.
- [ ] No inappropriate operational KPIs.
- [ ] Golden Hero/media area preserved or justified.
