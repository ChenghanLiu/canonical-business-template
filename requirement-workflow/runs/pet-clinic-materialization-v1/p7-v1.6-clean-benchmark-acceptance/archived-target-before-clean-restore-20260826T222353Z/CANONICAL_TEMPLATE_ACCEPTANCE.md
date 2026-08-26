# Canonical Template Acceptance

Before a template release is considered ready, verify:

- Module manifest matches implemented routes, permissions, status transitions, media slots, and surfaces.
- Admin navigation has a clear entry for every enabled major business module.
- Customer surface exists where the module has customer-facing behavior.
- Permission checks exist at navigation, route, page, action, API, and business-operation layers.
- Workflow actions use explicit endpoints/services and reject invalid transitions.
- Reservation history records meaningful transitions.
- Media upload creates `MediaAsset`, binds owner/slot, exposes public/owned APIs, and renders on business pages.
- Module disable removes navigation, routes, CTAs, role surfaces, dashboard hooks, and permission assignment.
- Customer labels come from mapping/configuration, not internal canonical names.
- Docker uses persistent MySQL and upload volumes and survives restart.
- Tests cover reservation, task, media, order, wallet, review, content, role security, feedback, and forum flows.
- Architecture remains layered; no new giant aggregation files.
- No EAV or giant JSON shortcut is used for customer-specific domain meaning.

