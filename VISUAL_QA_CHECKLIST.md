# Visual QA Checklist

Use this as a hard delivery gate for customer systems.

Inspect in a real browser. Screenshots must be reviewed, not merely generated.

Required viewport sizes:

- desktop: 1440x900
- small desktop/laptop: 1280x720
- mobile: 390px width

Required surfaces:

- first viewport
- navigation and mega menu
- homepage Hero
- major listing page
- major detail page
- account page
- admin/staff dashboard
- role-specific workspace for each non-admin business role when present

## Product First Viewport

- anonymous user understands what the product/service is within approximately five seconds
- primary customer actions are visible
- one clear dominant visual focal point
- primary CTA describes the result of clicking
- no duplicate Login or duplicate primary action unless intentionally justified
- no inappropriate public operational KPIs
- no developer copy or implementation explanations
- media area is present or intentionally justified

## Layout

- no overflow
- no clipping
- no overlapping elements
- no broken spacing
- no giant accidental blank regions
- no horizontal scrolling except intentional tables

## Typography

- hierarchy clear
- no inconsistent sizes
- readable line heights
- no bad text wrapping

## Navigation

- menu opens reliably
- hover behavior does not flicker
- click works
- ESC closes
- outside click closes
- mobile works without hover
- permissions hide unauthorized destinations
- role-specific transaction actions are hidden from unrelated roles
- `NO CAPABILITY -> NO SURFACE`: no visible `DEAD_SURFACE` links, forms, tabs, or CTAs for roles that cannot complete the action
- labels are domain-specific and task-oriented
- no unresolved semantic duplicates
- all major customer tasks reachable

## Media

- placeholders render
- aspect ratios correct
- listing card media uses the selected UI DNA ratio and stays centered/aligned across desktop and mobile widths
- broken image URLs handled
- upload works
- replacement works
- delete works
- reordering works
- persistence works after restart

## Forms

- validation
- labels
- loading state
- disabled state
- successful save feedback
- useful error messages

## Data Pages

- loading
- empty
- error
- pagination
- filters
- status
- executive dashboard charts render from backend data, not frontend fixtures
- chart canvas is nonblank at desktop, small desktop, and mobile widths
- chart text summary values match the dashboard API payload
- trend chart buckets are ordered and missing days render as zero
- chart titles, axes, empty states, and summaries localize in supported locales

## Business UX

- primary action easy to identify
- dangerous actions clearly different
- workflow state easy to understand
- required workflow actions are visible to the intended role
- wrong roles do not see transaction CTAs
- no impossible action visibly enabled
- public customer pages do not look like admin dashboards unless explicitly required
- account center is scan-friendly, not a raw record dump
- operational workspace is actionable, not passive history
- entity presentation fits page purpose and role
- converted UI does not look like only a recolored/renamed Golden Master clone
- page composition differences or sameness are justified by `PAGE_COMPOSITION_SPEC.md`
- any significant variation is traceable to `VISUAL_DIRECTION.md`
- no custom variant is visibly weaker than the closest Golden archetype

## Branding

- no scattered default colors
- no old template name in customer-facing UI
- no unrelated domain words
- placeholders/media match configured presentation
- no Golden Master generic seed records
- no Golden Master generic terminology unless explicitly approved by the terminology map
- visual personality matches `VISUAL_DIRECTION.md`
- media intensity and information density match the selected variation budget
- naturally visual entities have image/placeholder surfaces where expected
- media slots from `MEDIA_OPPORTUNITY_MATRIX.md` are represented or explicitly justified

## Controlled Variation

- `UI_VARIATION_REVIEW.md` completed
- no `UNJUSTIFIED_CLONE`
- no `UNJUSTIFIED_REDESIGN`
- at least 3-5 meaningful variation-budget choices or explicit stability justifications
- variation is domain-driven, not random
- Golden Master quality floor preserved

## Customer-Facing Language Scan

Flag these in Vue templates/customer pages for review:

- resource / resources
- persisted
- API
- MySQL
- workflow
- CRUD
- RBAC
- backend
- frontend
- configurable
- real data / real persisted data

Do not blindly fail developer docs or the Golden Master template itself. Fail converted customer UI when these terms leak without explicit domain justification.
