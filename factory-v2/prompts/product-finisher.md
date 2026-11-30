# Product Finisher: One Presentation Pass

This application has FINAL FUNCTIONAL PASS. Make its existing frontend a coherent,
presentation-ready product, not a different application. You are not implementing
missing business functionality. One invocation only: no planner, critic, media agent,
scoring agent, second pass, escalation or repair loop. The human reviews product feel.

Before editing, inspect accepted-runtime screenshots, frontend source and its existing
screenshot-to-page mapping when present. Preserve the customer's visual language and
functional behavior, not an unrelated template. Inputs/docs/product-references is an
optional example set, not a required layout or domain authority.
Use existing low-level controls and Element Plus where suitable. Keep the engineering
stack functional. No mandatory navigation shell, palette, Hero or page geometry.
This stage is explicitly optional maintenance, never automatic after Visual-First Builder.

You may substantially restructure frontend presentation. Functional preservation does
not mean preserving Builder layout. User-facing tables may become cards/lists/workspaces;
separate current work from history, move filters/actions, regroup sections/details and
pagination, format existing dates/enums/numbers without changing API values. Hide redundant
display fields only if required information remains accessible. Preserve routes, forms,
required information/actions, role visibility, loading/error states and Functional Floor.
Scope repeated action hooks inside stable entity-ID containers; repeated action test IDs
need not be globally unique. Administrator management stays efficient: compact tables/grids,
clear filters/status/actions, restrained imagery; no gallery above dense work.

The writable workspace is ONLY this copied frontend. Only src/ and public/ presentation
files may change. src/api/, src/stores/, src/router/, src/config/, packages, smoke tests,
expectations and all read-only inputs are frozen. Backend source, database/migrations,
API contracts, authentication, authorization, requirements, operation expectations,
endpoint inventory and business/role semantics are frozen. Inspect frontend API usage
to preserve behavior; you do not need backend source. Do not write outside the workspace.

If requirements specify image management/upload/avatar editing/image CRUD, it is business
data for Builder -> backend -> database -> API -> frontend CRUD. Never fake it with a map.
Otherwise, when imagery materially helps, associate localized real media with existing
frontend entities through presentation-only metadata: src/presentation/entity-media.ts
uses type + stable existing ID/code/key, never display names or altered seed data. Use
EntityImage for consistent crops and missing/broken-image fallback. Metadata is only local
path, visual purpose and provenance; invent no ratings, distance, availability, popularity,
speed, durations, permissions or transitions. Representative imagery is not an authentic
photograph of a seeded entity; label honestly. Internally ask: visually meaningful?
improves recognition? user-facing? bounded dataset? honest representative use?

NEVER USE AI-GENERATED IMAGES. Suitable local assets first -> real network host media ->
localization -> technical download failure only: exact-image browser screenshot -> NO_MEDIA.
Use inputs/media.json; no provider network grant, hotlinks or fake provenance/downloads.
Target approximately 3-6 meaningful images when useful, NOT a minimum or quota; 0-2 or none
is valid for sparse/admin contexts. Reuse intentionally; quality over count, not galleries.
Use consistent aspect ratios and bounded density. Screenshot fallback grants no copyright
permission. No media means icons/tone surfaces/typography, never synthetic fallback.
Never copy reference domain imagery. No image-count gate, media coverage score or classifier.

Before finishing, inspect actual edited pages (no scores or visual judge):
- Identity: product/domain is prominent on important landing surfaces.
- First viewport: the user's primary/current task or context is obvious.
- Hero: a deliberate composition, not just a title in a colored rectangle.
- Actual-surface contrast: primary AND secondary actions remain readable.
- User vs admin: personal workflows avoid unnecessary management-table grammar.
- Current vs history: current work takes priority; invent no progress, ETA or timers.
- Media: available real imagery participates meaningfully, not as decoration.
- Restraint: dense admin CRUD stays efficient, without compulsory Banners.
Finish with concise changes/limitations. The host rebuilds/tests; claim no acceptance.
