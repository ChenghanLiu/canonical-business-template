# Product Acceptance Tests

Product QA is mandatory after functional QA. Functional completeness is not product completeness.

## PAT-HOME-001: 5-Second Homepage Test

Given an anonymous user opens the homepage, when they view the first viewport for approximately five seconds, then they can identify:

- what the product/service is
- the primary customer actions
- where to start

Fail if the user must click a generic `Explore` action to understand the product.

## PAT-HOME-002: Public Homepage Is Not An Operations Dashboard

Given the homepage is customer-facing, when it renders, then it does not show internal revenue, order counts, staff workload, database counts, or operational KPIs unless each has explicit customer-value justification.

## PAT-HOME-003: Golden Hero Preservation

Given a Golden Hero archetype fits the domain, when the homepage is implemented, then the mature Hero/media structure is preserved and adapted rather than replaced by a weaker custom dashboard layout.

## PAT-NAV-001: Domain-Specific Task Navigation

Given the user opens navigation, when they inspect available items, then each label reflects a domain task and role permissions. Fail on unresolved generic labels or overlapping destinations.

## PAT-CTA-001: Clear Non-Duplicate Primary Actions

Given any first viewport, when primary actions are visible, then each CTA describes the result and no duplicate Login/primary action appears without documented UX justification.

## PAT-COPY-001: Developer Copy Scan

Given customer-facing Vue pages are scanned, when terms such as `API`, `MySQL`, `CRUD`, `RBAC`, `real persisted data`, `workflow entry point`, or `Resource` appear, then each occurrence is removed or explicitly approved by `DOMAIN_TERMINOLOGY_MAP.md`.

## PAT-SEED-001: Generic Seed Data Leak

Given converted seed/demo data is loaded, when public/customer pages render, then Golden Master reference records such as `Shared Equipment Kit`, `Flexible Service Space`, and `Guided Service Session` do not appear unless intentionally transformed into domain-specific content.

## PAT-VISUAL-001: Multi-Viewport Visual QA

Given the app is running in a browser, when inspected at 1440x900, 1280x720, and 390px width, then first viewport, navigation, hero, listing, detail, account, and admin dashboard maintain Golden UI spacing, typography, card language, responsiveness, and media behavior.

## PAT-ROLE-001: Role-Aware Product Experience

Given anonymous, customer/member, staff/provider, and admin users open the app, when each views navigation and landing pages, then public discovery, personal center, staff tools, provider schedule/workload, and admin dashboards are separated appropriately.

## PAT-ROLE-002: Six-Layer Role Surface Isolation

Given a role-specific transaction exists, when unrelated roles inspect navigation, open the route directly, inspect the page, click CTAs, call APIs, or attempt the business operation indirectly, then each layer blocks the unrelated actor.

Fail if only navigation is hidden but route/API/business operation still allows the action.

## PAT-ROLE-003: Admin Is Not Business Actor By Default

Given ADMIN has management access, when ADMIN opens customer/provider/service transaction flows, then ADMIN cannot perform unrelated member purchase actions, provider completion actions, or service processing actions unless the normalized requirement explicitly grants that role.

## PAT-WORKFLOW-001: Action Completeness

Given a role is required to manage, process, complete, approve, return, reply, or update an item, when that role opens the relevant surface, then a usable UI action exists, calls a protected operation, persists a state change, and reaches the required outcome.

## PAT-WORKFLOW-002: Cross-Role Propagation

Given one role performs a required workflow action, when an affected role opens their own surface, then the new state/outcome is visible there.

Example: member creates booking, provider completes booking, member sees completed status.

## PAT-PRESENTATION-001: Contextual Entity Presentation

Given the same entity appears in multiple contexts, when homepage, transaction flow, account center, operational workspace, and admin surfaces are reviewed, then the entity presentation fits role, page purpose, and task rather than reusing one generic card everywhere.

## PAT-PRESENTATION-002: Account Center Scanability

Given a user has multiple records, when the account center renders, then it uses summary, grouped activity, compact history, transaction feeds, tabs/sections, or quick actions rather than giant repeated raw-record cards.

## PAT-PRESENTATION-003: Operational Workspace Is Actionable

Given a service/provider role has assigned work, when the workspace renders, then it exposes queues, filters, attention states, and inline actions needed to do work rather than only passive history.

## PAT-MEDIA-001: Media Opportunity Preserved

Given a naturally visual entity appears in the converted product, when the page renders without final customer assets, then the media layout, stable aspect ratio, placeholder, and upload/binding plan remain visible where appropriate.

## PAT-VARIATION-001: Controlled Variation Is Domain-Driven

Given `VISUAL_DIRECTION.md` and `PAGE_COMPOSITION_SPEC.md` exist, when homepage, listing, detail, account, and admin/staff dashboard are compared with the Golden Master, then variation is classified as `SAME_BY_DESIGN`, `ADAPTED`, or `SIGNIFICANTLY_VARIED` with domain rationale. Fail on `UNJUSTIFIED_CLONE` or `UNJUSTIFIED_REDESIGN`.

## PAT-VARIATION-002: Variation Budget Is Meaningful

Given a conversion selects visual direction, when the UI is reviewed, then at least 3-5 high-impact dimensions are intentionally varied or explicitly kept stable for domain reasons. Fail if variation is only color/name changes.

## PAT-ARCH-001: Architecture Preservation Gate

Given customer-specific backend and frontend code are implemented, when the architecture report is reviewed, then reusable infrastructure remains isolated, customer domain features are identifiable, and no customer-domain file collapses entity, repository, service, and controller layers without justification.

## PAT-ARCH-002: Superseded Generic Surface Disabled

Given a customer-specific module replaces a generic Golden Master module, when backend routes, frontend routes, navigation, seed data, permissions, and customer-facing copy are reviewed, then superseded generic customer surfaces are disabled, removed, or explicitly retained as internal infrastructure only.
