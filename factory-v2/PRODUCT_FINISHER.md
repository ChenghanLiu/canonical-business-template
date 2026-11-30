# Product Finisher Foundation

Visual-First update: this is explicit optional maintenance, not an initial-generation
design authority. Reference-guided Builder cannot also run this stage. No canonical
shell, palette, Profile or Hero is mandatory. The example catalog below is retained
for isolated low-level presentation/media tests and optional reference use only.
Existing customer Hero components are no longer overwritten when supplying helpers.
The active prompt preserves customer visual language rather than selecting a template.

Opt-in only. Normal Builder/Fixer execution and functional acceptance are unchanged.
No real customer has been finished as part of this implementation.

## Boundary

`--finish-product` adds one post-functional presentation stage. Only FINAL FUNCTIONAL
PASS, with real executed API/browser receipts and the Functional Completeness Floor,
can enter it. The existing configured model remains `gpt-6.1-sol`, honoring CODEX_MODEL.
The Finisher has one CLI attempt (including transport failures), an 1800-second deadline,
no fallback, no second pass, no Fixer routing and no automated aesthetic score.

The agent edits `product-finisher/workspace/frontend`, not the accepted source. Backend,
requirements, checklist, operation/test expectations, endpoint inventory, smoke suites,
UI guidance and complete Golden page references are outside its writable sandbox.
Network is still disabled. No backend source is sent in the prompt.

Only frontend `src/` and `public/` presentation changes are promoted. API clients,
stores, router, configuration, packages and test code are frozen; changes fail closed.
Source symlinks are rejected. Input/source byte and mode receipts live in `freeze.json`.
The accepted frontend is retained separately for a later human BEFORE/AFTER comparison.
This is a pragmatic regression boundary, not a proof of arbitrary JavaScript equivalence.

After the one call: UI Floor, frontend-only build, owned frontend-only Compose rebuild,
canonical reset, browser regression, console/request/image sanity and Functional Floor.
The backend is not rebuilt and API smoke is not reexecuted: its accepted receipts are
reused with the unchanged backend, test expectations and endpoint inventory. Required
browser controls and action/role evidence are checked again, without weakening any oracle.
Failures preserve a functional PASS receipt but make the overall presentation run FAIL.
There is no presentation repair loop. Normal runtime cleanup still runs.

## Screenshots

During the final accepted browser batch, V2's shared browser fixture optionally attaches
the first six passing-test page screenshots plus URL/console/network diagnostics. This
small execution-order policy reuses actual role authentication/navigation from the tests;
it adds no route/selector/login DSL or Screenshot Planner. Only the final PASS batch is
supplied to Finisher. Prefer login, primary user landing, workflow, operations landing
and management views in the application's ordinary browser tests where they exist.

An older existing source may not implement the optional screenshot fixture. If it supplies
no accepted screenshots, the limitation is explicit and Finisher inspects source/routes;
the host does not guess role credentials, claim unserved screenshots or modify old tests.
Historical customer sources are never changed: `--existing-source` copies them first and
reverifies functional acceptance before finishing the copy.

## Golden Compositions

Three additions, only in the V2 Golden library:

- `ProductHero`: product identity, supporting copy, primary/secondary actions, status
  slot and optional stats. Optional local `image`/`imageAlt`; no-image is first-class.
  Optional `identity` and paired `tone="light|dark|media"` coordinate surface, text
  and primary/secondary CTA colors, including hover/focus. Defaults: light without
  media, media with a local image. Existing props/events/slots are preserved.
- `OperationalHero`: compact operations heading, context/date, actions and inline stats.
- `ContextHero`: lightweight workspace title, optional existing icon, context/actions.

All use existing Vue/Element Plus, Golden palette tokens and responsive constraints.
No new UI framework, fixed business composition or giant hero above every CRUD table.
Actions are events/slots; components do not contain domain or authorization rules.
ProductHero rejects remote image URLs; Vite-imported raster data URLs and `/assets/...` local paths
work. Login can compose existing forms with product identity without adding business scope.

### Presentation Enrichment V3

Functional preservation does not mean preserving Builder layout. The same one-pass
Finisher may substantially restructure user presentation: tables into cards/lists/workspaces,
current work ahead of history, regrouped details/filters/actions, readable existing dates,
enum labels and numeric units, and different pagination presentation. Required information
must remain accessible; routes/actions/role visibility, API values and Functional Floor
are unchanged. Administrator CRUD remains compact and efficient, usually tables/grids,
not decorative galleries. These are permissions, not a card-vs-table rule engine.

**Permanent business-data distinction:** requirements for image management, upload,
editable avatars/covers or image CRUD make images business data. Builder must implement
backend, database, API and frontend CRUD; Finisher may not simulate that with a local map.
When no image management is required, localized real imagery may instead be optional
frontend-only presentation metadata. It adds no image-management feature or backend field.

`starter/frontend/src/presentation/entity-media.ts` supplies an initially empty
`entityMedia` map, `entityMediaKey(type, existingId)` and `getEntityMedia(map, type, id)`.
Keys encode a type/identity tuple, keeping namespaces and delimiter-containing codes
separate. Numeric and string forms of the same existing ID match (including zero).
Never use display names, alter identifiers or change demo seeds to support imagery.
Entries contain only root-relative local PNG/JPEG/WebP path, visual purpose
(`representative`/`context`) and provenance reference. Lookup returns these three fields
only; absent/invalid entries return undefined. Remote/protocol-relative/data URLs,
traversal and malformed paths are rejected. No ratings/distance/availability/popularity/
speed or other fabricated business attributes are allowed.

`EntityImage.vue` uses Golden tokens, a stable 4:3 aspect ratio, cover crop, six-pixel radius
and responsive crop. Missing/broken media uses an icon/tone surface with the same geometry;
changing to a valid path restores the image. The representative caption makes no claim
to show the authentic seeded entity. Alt, fallback and representative labels are configurable
for localization. Keep descriptive text and real attribution honest.
Native finishing supplies both helper files to older accepted frontends when absent,
without replacing existing mappings. Only presentation files are promoted after regression.

Internally, consider five questions before repeated imagery: visually meaningful entity?
helps recognition? user-facing? bounded dataset? honest representative use? There is no
domain taxonomy, separate planner, coverage artifact, score or required image count.
Containers keep existing stable entity identity; shared repeated action hooks are located
within that container, not forced globally unique. Existing oracle meanings are preserved.

Six concrete read-only examples live in `visual/product-references/`: entry, landing,
discovery, active workflow/personal history, operations and management. Each has Vue
source, a desktop PNG and a short manifest annotation; four also have mobile PNGs.
They adapt root presentation patterns only, with Golden/Element Plus and canonical
tokens, no root APIs, authentication or old UI-DNA engine. Native finishing copies the
pack to `inputs/docs/product-references` before freezing inputs, outside the writable
frontend. The existing single call selects relevant examples; no planner or new stage.
The contract adds eight concrete, unscored actual-page checks and stays short.
The sample real photo is teaching material, not an approved image of a customer entity.

## Real Media

AI-generated imagery is permanently prohibited. Existing suitable local assets first.
Optional `--product-media /absolute/media.json` supplies a small JSON array (max six
requests, max six acquired images overall). Requests can express intent before the
single Finisher invocation.

When imagery materially helps, approximately 3-6 meaningful localized real images is a
target, **not a minimum or quota**. Zero to two (or none for dense admin tools) is valid.
One login/Hero, one landing and two to four entity visuals is only a possible allocation.
Intentional reuse is encouraged over near-duplicate acquisitions; do not fetch one image
per row in large datasets. Quality/recognition/hierarchy/context matter, not count.
No image-count gate, media-coverage score or aesthetic judge is added. The existing
90-second total budget, per-request three-candidate limit and per-file safety limits remain.

Example intent:

```json
[{"query":"electric vehicle charging station","purpose":"user landing ProductHero","aspect":"landscape","count":1}]
```

`aspect` accepts `landscape`, `portrait`, `square`, or a numeric ratio (0.25-4).
Optional `width`/`height` are minimum usable dimensions, default 320/180. `count` is
1-3, default one. One Wikimedia Commons MediaWiki API query returns at most five
file candidates, retaining description-page URL, original image URL, dimensions,
MIME and size. No pagination, recursive search, inference selector or aesthetic score.
Size/format/orientation checks reject unsuitable candidates; aspect distance and pixel
area determine a stable order. At most three candidates are tried per request.

This is real **Commons catalog search**, not general Internet image search. It requires
public HTTPS access to `commons.wikimedia.org` and the selected image host. No API key,
new dependency or service. The adapter uses the documented [search generator](https://www.mediawiki.org/wiki/API:Search)
and [image information](https://www.mediawiki.org/wiki/API:Imageinfo). Catalog coverage
and query language determine relevance; metadata filtering cannot detect every baked-in
watermark or establish a copyright license. No license inference is performed.

Existing explicitly selected URL requests remain supported:

```json
[{"sourceUrl":"https://example.org/original.png","localPath":"public/assets/product/anchor.png","purpose":"user landing"}]
```

The host pins public HTTPS destinations, verifies TLS, rejects private/reserved addresses
and revalidates at most two redirect hops. Downloads have a 12-second worker deadline
(8-second socket timeout), 8 MiB byte limit and independent Playwright raster decode.
PNG/JPEG/WebP must match MIME, signature and filename; HTML/corrupt/tiny/oversized images
are rejected. Maximum decoded dimensions are 8192 per axis and 16 million pixels.
Explicit selections default to minimum 128/128 pixels; `minWidth`/`minHeight` can declare
a smaller intentional image (minimum 16). Query requests use their stated dimensions.

Search assets use `public/assets/product/real-<url-hash>[-collision-suffix].png|jpg|webp`.
Explicit selections keep their validated `public/assets/...` path. Symlinks/traversal
are denied, and exclusive writes never overwrite an existing asset. The small manifest
records `localPath`, original `pageUrl`/`sourceUrl`, query/purpose, `acquisitionMethod`,
timestamp, dimensions, SHA-256, byte length and any direct transport failure. No graph.

Technical failures (e.g. 403, anti-hotlinking, timeout or unavailable raw URL) now invoke
the default host-owned **Playwright Chromium screenshot tool**. Existing injected capture
callbacks remain compatible. An ephemeral browser renders the selected page or image;
the host relays every allowed GET document/image/stylesheet through the same public HTTPS
gate, with at most eight resources and 16 MiB total. Chromium's direct DNS/network paths,
scripts, service workers, WebSockets, downloads and other resource types are disabled.
Page Referer is available to the image fetch, without credentials/cookies.

Capture is an element screenshot of exactly one `img` matching the original image URL
or an explicitly supplied `renderedSourceUrl` (with optional `selector`). A source page
may render a preview, not the original download: supply its exact selected preview URL,
never a generic page selector or fuzzy URL match. Original `sourceUrl` is retained in
provenance alongside rendered URL/selector. Lazy images are scrolled/decoded before
capture and checked again afterward. Catalog search does not guess a preview identity;
an explicit selection can supply it. Failed captures retain both the original technical
failure and fallback error. Overlays, borders/padding, clipping, transforms,
decorations, ambiguous identities and off-viewport images are rejected. Animation is
disabled and identity/geometry are checked before/after. No full-page capture or page
chrome. Browser deadline is 25 seconds; owned process/browser cleanup runs on every exit.
The resulting PNG is independently decoded and size-checked before localization.
Invalid image content is not retried as a screenshot. JS-only/authenticated sites and
images that cannot be cleanly isolated remain unavailable; try the next bounded candidate.
A screenshot does not change copyright/license status; prefer clear reuse permissions.

The entire acquisition batch has a 90-second work budget, plus bounded process cleanup.
All failure returns `NO_MEDIA` with advisory warnings, not a customer failure. Acquisition
remains pre-Finisher: further needs do not trigger another provider invocation. No
mid-invocation tool protocol or wider provider network access has been added.

Unavailable/invalid media is advisory: retain no-image composition, typography/icons
and the existing design language. It does not fail functional acceptance or trigger repair.
No V1 media architecture is imported. Its public-address pinning and independent image
decode practices informed these small domain-neutral tools.

## Verification

Provider-free tests cover the gate, one-call/no-retry policy, frozen contracts/inputs,
frontend-only promotion/build/runtime path, browser regression, Hero variants and media
download/validation/capture receipts. Local HTTP fixtures cover catalog search, redirects,
all three raster formats and real anti-hotlink/overlay capture without Internet dependency.
`tools/check_product_heroes.mjs` renders real Vue
components at desktop/mobile/narrow widths with screenshot, local-image, action and
console/layout checks, all six canonical palettes and paired tones, hover/focus,
secondary-action contrast, ordinary consumer overrides and exposed media geometry.
These are deterministic readability/layout checks, not automated aesthetic judging.
Controlled raster fixtures are test data, not supplied product art. The reference pack
has one real attributed local photo and independent provider-free rendering checks.
Discovery intentionally reuses it for two representative fixture places and leaves the
document unmapped. Browser tests prove stable-ID lookup, name-change stability, scoped
repeated action hooks, no remote requests, missing/broken-image fallback and unchanged
business values at desktop/mobile widths. This is component correctness, not product scoring.

```sh
python3.11 -B -m unittest discover -s tests -v
node tools/check_product_heroes.mjs
node tools/render_product_references.mjs validation/product-references
```

Later, separately authorized experiment (NOT executed by the foundation task): use
the usual runner with `--existing-source /absolute/accepted/source --provider codex
--finish-product --output runs/a-fresh-comparison`. It performs no Builder generation.
