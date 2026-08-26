# Golden UI Template System v2

This template uses a three-layer UI production system.

## Layer 1: Stable UX Foundation

Stable foundation files live under `frontend/src/components/ui`, `frontend/src/config`, and `frontend/src/styles.css`.

This layer standardizes:

- navigation behavior
- page hierarchy
- spacing and typography
- form sections and drawers
- loading, empty, and error states
- status badges
- filters and search
- table/list patterns
- pagination
- destructive confirmations
- workflow timelines
- responsive behavior
- media placeholders and upload controls

Future customer conversions should preserve this layer unless a bug or missing reusable capability is discovered.

## Layer 2: Controlled Layout Variants

The template exposes controlled variants rather than asking future agents to invent pages from scratch:

- home variants
- listing variants
- detail variants
- user center variants
- dashboard variants
- CRUD pattern
- workflow detail pattern

The development route `/ui-showcase` demonstrates these variants.

## Layer 3: Brand And Domain Presentation

`frontend/src/config/uiProfile.ts` controls the active profile:

- brand preset
- navigation variant
- page archetypes
- dashboard style
- density
- card treatment
- hero treatment

Brand presentation is token-driven through CSS variables. Customer conversion should change the profile and domain content first, not scatter one-off colors through components.

## Navigation Architecture

The default architecture is:

```text
Clean Header
+
Hidden / Overlay Mega Navigation
+
Large Workspace Canvas
```

Permanent global sidebars are no longer the default. Admin pages use the same hidden operations mega menu so the canvas remains wide and uncluttered.

The menu supports:

- click open
- ESC close
- outside click close
- permission-aware links
- desktop and mobile/touch behavior

## Media Philosophy

The template is placeholder-first and media-ready. Customer media should be supplied or selected during conversion. The template must not depend on external stock photos.

Media slots preserve aspect ratio even before real media is present:

- hero
- banner
- marketplace card
- avatar
- gallery
- venue/location

Backend media metadata is stored in `MediaAsset`; files persist in the existing Docker uploads volume.

## Directory Structure

- `frontend/src/config/uiProfile.ts`: profile and preset selection
- `frontend/src/config/demoContent.ts`: neutral showcase data
- `frontend/src/components/ui`: reusable UI components
- `frontend/src/views/dev/UIShowcaseView.vue`: visual review route
- `frontend/src/styles.css`: tokens, presets, layout, component styling
- `backend/src/main/java/com/example/ops/model`: reusable media entity/API alongside existing template modules
