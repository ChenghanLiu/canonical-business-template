# Page Purpose Matrix

Purpose: define every major page before implementation.

| Route | Target role | Page purpose | Dashboard / surface type | Primary user question | Primary CTA | Secondary CTA | Data displayed | Presentation pattern | Media requirements | Golden UI archetype | Composition source | Forbidden content |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `/` | Anonymous/customer | Product discovery | Discovery homepage | What can I do here? | `[domain action]` | `[domain action]` | Featured services/content | Hero + promotional/service cards | Hero image or placeholder | Golden Hero Homepage | `PAGE_COMPOSITION_SPEC.md` | Internal KPIs, API/database copy |
| `[route]` | `[role]` | `[purpose]` | Executive dashboard / operational dashboard / personal workspace / account center / catalog / detail | `[question]` | `[CTA]` | `[CTA]` | `[data]` | `[contextual presentation]` | `[media]` | `[archetype]` | `[composition]` | `[forbidden]` |

## Required Checks

- [ ] Every major normalized requirement maps to at least one page.
- [ ] Every page has a clear purpose and primary user question.
- [ ] Every page has a domain-specific primary CTA or explicitly has no CTA.
- [ ] Data shown supports the page purpose.
- [ ] Forbidden content is listed before implementation.
- [ ] Customer and operational pages are separated by role and route.
- [ ] Page sections and order are specified in `PAGE_COMPOSITION_SPEC.md`.
- [ ] Presentation choice is justified by entity + role + page purpose + user task.
- [ ] Account centers avoid raw record dumps.
- [ ] Operational workspaces expose task queues/actions rather than passive history only.
