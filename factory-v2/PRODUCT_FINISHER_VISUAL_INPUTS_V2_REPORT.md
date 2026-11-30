# Product Finisher Visual Inputs V2

Implemented reusable inputs only. No real Builder, Fixer, Finisher or customer
generation was invoked. No customer code, historical run, V1 source, backend,
Functional Floor, Builder/Fixer contract or other Golden Hero was changed.
The historical charging functional PASS and first AFTER remain untouched.

## Governing Evidence

The [completed visual audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/runs/product-finisher-visual-quality-audit-20261001T020906Z/PRODUCT_FINISHER_VISUAL_QUALITY_AUDIT.md)
identified weak flagship composition, broken surface/CTA pairing, administrative
grammar on personal pages, missing real media, and insufficiently concrete examples.
This implementation addresses those input families, not customer presentation defects.

## ProductHero

Evolved the existing `ProductHero.vue`; no ProductHero2 or Hero framework was added.
Existing props, events and slots remain compatible. Two optional props were added:
`identity` and `tone="light|dark|media"`. Defaults: light without media, media with
validated local media. Each tone pairs actual surface, text and primary/secondary
action colors internally, including hover/focus. Ordinary external class overrides
cannot silently replace one half of that pairing. No `!important`, gradients or blobs.

No-image mode uses intentional full-width visual mass, a 44px display title, separate
identity/eyebrow/copy/actions, and optional context/status/stats. Empty statistics are
not rendered. Media mode leaves **56% of desktop width exposed** instead of a thin
upper image strip; the copy has a solid readable tone rather than covering most of
the photograph. Mobile uses fixed 32px display type, balanced/strict headline wrapping,
wrapped usable actions and a 180px image after the identity/task. No viewport-sized type.
OperationalHero and ContextHero are byte-identical to the baseline; only examples changed.

## Six Concrete References

The [manifest](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/manifest.json)
has six bounded examples, each with Vue source, desktop PNG and a short annotation:

| Example | Presentation principle | Desktop evidence |
| --- | --- | --- |
| Product entry | Large product identity, compact sign-in task, strong no-image tone | [Entry](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/entry-desktop.png) |
| Product landing | Flagship real-media anchor, current task before supporting material | [Landing](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/landing-desktop.png) |
| Discovery | Filters, entity metadata and an inspected selection rather than CRUD grammar | [Discovery](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/discovery-desktop.png) |
| Active workflow / history | Selected work leads; history uses readable dates/status rows, no invented telemetry | [Workflow](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/workflow-desktop.png) |
| Operations | Urgent work, supporting totals and queues have distinct priority | [Operations](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/operations-desktop.png) |
| Management | Restrained filters/table/edit controls; no compulsory decorative Hero | [Management](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/screenshots/management-desktop.png) |

Entry, landing and workflow also have mobile PNGs: nine curated screenshots total.
All were rendered through real Vue/Element Plus and inspected visually. They adapt
root LoginView, HomeView/HeroSection, ResourcesView, TaskWorkspaceView, DashboardView
and AdminTableView presentation patterns without importing root APIs, auth, laboratory
media, domain semantics or UI-DNA machinery. Golden components/canonical tokens are
reused; `fixture.css` is isolated example styling, not a new production design system.
The fixture host needs no backend or real authentication. Interactions are fixture-local,
not business acceptance. Source, selection, form and navigation behavior are exercised.

Native finishing copies this pack to frozen `inputs/docs/product-references` outside
the writable frontend. A permanent boundary regression rejects reference tampering
before promotion. No AI Reference Planner, archetype engine or runtime UI DSL was added.

## Real Media And Exact Capture

One bounded real-media probe selected one existing Commons file. Its original download
failed, and an explicitly selected preview of the **same file** was acquired successfully:
960x638 JPEG, 217346 bytes, SHA-256
`e377432ba50f22e88f8ff8a44c9af8805bb6aa6873334ac5512f1f290ab9b4a7`.
Acquisition method: **download**, native host localization and independent raster decode.
The local image renders in the reference landing without remote requests.

The real source page renders thumbnail URLs, not the original URL. The historical
candidate even included different tracking parameters. Source-page inspection recorded
**zero exact original-source img matches**. Strict original-only matching therefore
explains the recorded selection failure; it was not a missing-image business defect.
The current bounded original-URL diagnostic returned **HTTP 429**. Historical direct
response details were not retained, so this report does not assign that status to the
historical benchmark or speculate about TLS/403 responses.

The narrow generic fix accepts an explicitly selected `renderedSourceUrl` plus the
existing optional selector. Matching remains exact, unique and img-only. Original
source, rendered source and selector stay in provenance. Lazy images are scrolled and
decoded before capture; post-capture URL/geometry checks remain. Failed capture now
retains both the direct technical cause and selection/capture error. No fuzzy URL match,
general visual DOM search, full-page screenshot or additional search provider was added.
Automatic Commons catalog selection still does not guess an exact source-page preview;
that metadata must be supplied explicitly when needed. Security/resource/timeout limits
and invalid-content fail-closed behavior remain unchanged.

The [Commons source page](https://commons.wikimedia.org/wiki/File:Car2Go_Charging_Station_Stuttgart_2013_01.jpg)
identifies this real Stuttgart photograph as Julian Herzog's work under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution, license link,
source/original URLs, timestamp, acquisition method and hash are retained in
[provenance](/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2/visual/product-references/assets/provenance.json)
and displayed in the reference. CSS cropping is disclosed; downloaded bytes are unchanged.
This is an older validation photograph, **not a modern Chinese customer location** and
not approved customer entity media. Screenshot fallback grants no new license.
AI-generated images remain prohibited; no image-generation capability was introduced.

## Small One-Pass Contract

The contract is now **52 lines / 460 words**, with a six-reference selection map and
eight short actual-page checks: identity, first viewport, Hero composition, actual-surface
contrast, user/admin distinction, current/history priority, media integration and CRUD
restraint. Concrete examples take priority over generic adjectives. No score or visual
judge. One Finisher invocation, no retry/critic/second pass/repair loop, frontend-only
scope and frozen business/acceptance contracts remain unchanged. Builder was not changed.

## Verification And Coverage

All command receipts are isolated under
`factory-v2/validation/product-visual-inputs-v2-20261001T023448Z`.
The authoritative final suite receipt is `closing-full-regression.json`; final result
and preservation checks are summarized in `result.json` and `preservation-final.json`.

Final full suite: **257 tests, 256 passed, one intentional opt-in live MySQL skip**,
114.156 seconds. Maven: **5 tests passed, package PASS**. Frontend build: **PASS**.
Compose configuration, 36-module Python syntax, three JS syntax checks,
`git diff --check` and `git fsck --full`: **PASS**. Hero checks cover 54 tone/palette/
viewport combinations plus hover/focus. All six references / nine captures passed;
all 11 protected-identity comparisons passed. Real provider calls: **0**.

| Requested checks | Permanent coverage / real evidence |
| --- | --- |
| 1-9: Hero modes, tone pairing, readable actions, overrides, desktop/mobile | `test_finishing.py` + real `check_product_heroes.mjs`: 1440/390/320 widths, six palettes x three tones, hover/focus, action events, optional stats, local/data images, rejected remote URL, exposed media geometry, bounds and balanced Chinese headline |
| 10-20: bounded complete references, six categories, source/PNG/annotation, no backend/new system | `test_visual_inputs.py` + native `render_product_references.mjs`: six Vue examples, nine screenshots, real local interactions, request/console/overflow checks and mobile sign-in visibility |
| 21-27: bounded real acquisition, exact fallback, no whole page, local render/provenance/no AI | `test_media_acquisition.py`, `test_product_media.py`, reference tests and the preserved real-media probe/decode receipts |
| 28-35: readable frozen references, short checks, no judge/extra call/critic, frozen Builder/Floor/frontend-only | `test_finishing.py`, `test_visual_inputs.py`, provider-role/one-attempt tests and before/after protected identities |

The full provider-free suite intentionally leaves the opt-in **owned real MySQL** test
skipped unless `FACTORY_V2_MYSQL_TEST=1`. No Docker runtime was started for this task.
This is not a claim that the live MySQL integration test was executed. Maven test/package,
frontend build, Compose configuration, Python/JS syntax, diff check and Git integrity
were also checked; build warnings about bundle size/Java agents are retained in receipts.

One concurrent fixture check exposed shared Vite dependency-cache invalidation. Both
tools now use their output-local `.vite` caches. A permanent concurrent-render regression
and isolated rerender cover that correction. The failed check remains preserved as
`hero-command.json`; it was not hidden or converted into PASS.

## Preservation And Stop

Protected identities cover all historical V2 runs (including the original PASS, first
Finisher AFTER and visual audit), root V1 frontend/backend, existing tracked worktree
diff, Git HEAD, charging requirements, starter backend, Builder/Fixer contracts,
Functional Floor and both other Heroes. Generated dependency/build caches are excluded
from source identities. Existing dirty worktree changes were neither reverted nor cleaned.

Authorized framework changes are only ProductHero, reference fixtures/package, Finisher
input copying/contract, exact selected-image handoff and its tests/tools/docs. The
framework's visual inputs changed intentionally; historical framework receipts did not.
All owned fixture browsers/servers are closed after verification. No owned customer
runtime/container was created, and unrelated runtimes were not stopped.

STOP before any real Finisher benchmark. This proves stronger, readable reusable inputs
and a real media path, not future customer visual acceptance. Human review still decides
product quality. A separately authorized comparison must start from the same immutable
functional BEFORE into a fresh NEW AFTER, never from the first AFTER.
