# V1 UI DNA Archaeology And Minimal V2 Diversity Design

Audit / Design Only = COMPLETE
UI DNA Implementation Performed = NO
Provider / Builder / Fixer / Finisher Calls = 0 / 0 / 0 / 0
Customer Generations / Benchmarks = 0 / 0
Recommendation = Small historical subset, not restoration of V1 architecture

Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`.
Audit directory: `architecture-audits/v1-ui-dna-controlled-diversity-20261001T221532Z`.
The supplied brief ends mid-item 34; this report covers the complete preceding A-Z
scope and migration comparison. Existing dirty worktree changes were preserved.

## Executive Findings

1. **V1 had real runtime variation**, not just a design document: four TypeScript
   presets, six palettes, dataset-driven tokens, Hero/list/detail/dashboard branches,
   section ordering, media gates, and a development showcase. Rows versus grids,
   category rails, gallery-first detail, density/whitespace, and Hero proportions
   change geometry, not just labels.
2. **Its planned DNA artifact was not reliably connected to that runtime.** P3
   emits flat `uiDna` fields; P4 `APPLY_UI_DNA` writes YAML only. The frontend reads
   `VITE_UI_DNA_PRESET` and TypeScript, not that YAML. The archived pet customer
   says `HEALTHCARE_CLEAN` / split auth in YAML, but its copied default runtime is
   scientific blue / minimal auth. A successful artifact materialization test is
   not proof that the selected presentation reached the browser.
3. **Enum breadth overstates composition breadth.** Several section IDs share
   identical markup/data; cardStyle and mediaLayout are metadata rather than
   independent render switches. `sidebar_legacy` is reserved, not a runnable shell.
   Old lowercase variant names are not current TypeScript selector values.
4. **Historical quality safeguards were mixed.** Reusable controls, bounded grids,
   breakpoints, API-backed data and role guards are real. Source checks, browser
   geometry/diagnostics, repair evidence and manual review exist. None establishes
   that every enumerated combination is Golden-quality. Preserved pet evidence
   includes untranslated generic content and unrelated catalog imagery; its repair
   report honestly remains not converged.
5. **Stage 5 is a validator, not a DNA producer or designer.** The inspected
   black-box visual/diversity evaluators invoke no model, select no variant, and
   make no customer source edits. Diversity compares normalized supplied structure,
   not pixels. Functional browser acceptance remains Stage 4. Stage 6 repair is
   separate, and may consume provider calls.
6. **Three preserved domains show diversity, but not proof of DNA causation.** Pet
   clinic uses copied canonical Vue; accepted A8 library uses custom native JS;
   room booking also uses custom native JS. Their independent layouts must not be
   credited to the preset engine. Room captures inspected here show login despite
   filenames naming rooms/management; they cannot prove those protected layouts.
7. **Current V2 has a real homogeneity risk.** Its seven runnable compositions
   share one overlay shell, fixed density/surface defaults, split landing Hero,
   directory browse, and fixed workspace/dashboard grammar. Palette changes alone
   do not resolve that. Preserve this proven baseline and add only a bounded,
   rendered/tested subset, selected once by the existing Builder.

## Method And Evidence

Required documents inspected: `UI_DNA.md`, `UI_DNA_ACCEPTANCE.md`, `UI_SYSTEM.md`,
`UI_VARIANTS.md`, `UI_CONVERSION_RULES.md`, `VISUAL_QA_CHECKLIST.md`,
`TEMPLATE_GUIDE.md`, `TEMPLATE_INVENTORY.md`, `CANONICAL_VS_GOLDEN_MASTER.md`,
`BLACK_BOX_AGENTIC_V1_UI_ARCHITECTURE.md`, the Stage-5 report, and
`CANONICAL_ROLE_SURFACE_UI_POLISH_UPSTREAM_REPORT.md`.

Source anchors and SHA-256 identities are in [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md)
and [source-evidence.json](source-evidence.json). Paths below are relative to the
repository unless explicitly absolute. No historical pipeline was executed, no
fresh screenshots were generated, and no current tests/builds were rerun: those
would add unrelated writes for this read-only task. Existing receipts were read,
not newly certified. Six existing PNGs were actually viewed.

The archived customer comparison is against CURRENT root source, not a rebuilt
historical root. Byte similarity measures reuse, not aesthetics. Screenshot and
source timestamps are different lifecycle samples; a screenshot is not claimed
to be a fresh rendering of the archived tree. Claimed four-preset captures under
`reports/ui-dna/` and `current-ui-dna.json` are absent from this repository now.
Their documented 24 captures and conversion-percentage estimates are historical
claims, not available direct proof.

## A. Intended Historical Model

Historical freedom layers, retained verbatim in terminology:

| Layer | Intended boundary |
| --- | --- |
| A. Design System Foundation | LOW: spacing, type hierarchy, controls/forms/modals/states, accessibility, responsiveness |
| B. Component / Archetype Selection | MEDIUM: home/list/detail/account/dashboard choice |
| C. Page Composition | MEDIUM-HIGH: order, prominence, rhythm, information/media density |
| D. Brand / Domain Expression | HIGH: palette, imagery, copy, ratios, whitespace personality |

`UI_DNA.md` calls the runtime `variation` fields foundationFreedom=low,
archetypeFreedom=medium, compositionFreedom=high, brandFreedom=high. They describe
policy; they do not enforce permissions on generated CSS. Preserve -> adapt ->
extend and reuse -> compose -> vary -> invent are instructional quality boundaries.
The foundation was not meant to freeze every customer's page composition.

## B/I. Exact Dimensions And Actual Maturity

Classification scope is the inspected CURRENT V1 code. `IMPLEMENTED AND USED`
means a reachable consumer exists, not that every option has customer acceptance.
Showcase-only use and unused normal preset options are distinguished below.

| Historical dimension / exact values | Classification | Actual behavior / limit |
| --- | --- | --- |
| Presets: SCIENTIFIC_INSTITUTIONAL, INDUSTRIAL_SERVICE, OUTDOOR_PREMIUM, WARM_MARKETPLACE | IMPLEMENTED AND USED | `uiDna.ts:115`; normal build selects one; showcase renders choices |
| Palettes: SCIENTIFIC_BLUE, INDUSTRIAL_DARK, OUTDOOR_ICE, WARM_LIFESTYLE, PREMIUM_NEUTRAL, HEALTHCARE_CLEAN | IMPLEMENTED AND USED | Six 20-token sets + CSS; last two have showcase swatches but no stock preset selects them |
| Personality: scientific, institutional, technical, industrial, outdoor, premium, warm, editorial, minimal, professional, service-oriented | IMPLEMENTED BUT UNUSED for layout | Typed/persisted/reported metadata; no personality-to-render dispatch |
| color.mode=light; contrast=medium/high; saturation=restrained/balanced/vivid | IMPLEMENTED BUT UNUSED as switches | Actual contrast/tone comes from concrete palette, not these labels; INDUSTRIAL_DARK still declares mode=light |
| density=medium/relaxed | IMPLEMENTED AND USED | Relaxed changes body font 16 -> 17 and line height; stock presets use these two |
| density=compact | IMPLEMENTED BUT UNUSED by stock runtime presets | CSS reduces padding/nav height/gap; offline SERVICE planner selects compact, but YAML-only write does not activate it |
| whitespace=compact/medium/generous | IMPLEMENTED AND USED | Gap/padding; generous increases public width 1180 -> 1240 |
| radius=small/medium/large | IMPLEMENTED AND USED | Small card 8px; base medium 14px; large 22px. Not all controls bind every radius token |
| elevation=flat/subtle/elevated | IMPLEMENTED AND USED | Card/surface shadow variables, not universal elevation on every component |
| homepage=INSTITUTIONAL/MARKETPLACE/PREMIUM_VISUAL/SERVICE_FIRST | IMPLEMENTED AND USED | Preset section/hero selection; PREMIUM also changes featured count. Not four independent complete page components |
| homepage=EDITORIAL | IMPLEMENTED BUT UNUSED in normal presets | CSS content-grid proportion exists; no stock selection |
| Hero=SPLIT_MEDIA/FULL_BLEED_MEDIA/SEARCH_HERO/SERVICE_HERO | IMPLEMENTED AND USED | Normal presets select these; same Hero component, CSS geometry |
| Hero=EDITORIAL_HERO/MINIMAL_HERO | IMPLEMENTED AND USED in showcase only | CSS exists; not stock app selection or proven customer variant |
| listing=VISUAL_GRID/SEARCH_DIRECTORY/CATEGORY_EXPLORER | IMPLEMENTED AND USED | Grid, media rows, category rail in normal page; retains filter/status/pagination |
| listing=DENSE_LIST/SPLIT_LIST_DETAIL | IMPLEMENTED AND USED in showcase; unused normal presets | CSS plus actual normal-page branches exist; dense page size 12, split 8; split preview uses first row rather than a full selected-record interaction |
| listing=EDITORIAL_CARDS | IMPLEMENTED BUT UNUSED declaration | Type/validator allow it; no distinct normal-page or showcase render implementation |
| cardStyle=TECHNICAL/VISUAL/COMPACT/EDITORIAL | IMPLEMENTED BUT UNUSED as selector | Card receives listing archetype, not cardStyle; geometry comes from listing-shell rules |
| listing mediaRatio=1/1,4/3,3/2,16/10 | IMPLEMENTED AND USED (except unused stock 1/1) | CSS variable drives repeated media; preset image semantics unchanged |
| detail=TECHNICAL_DETAIL/PRODUCT_DETAIL/SERVICE_DETAIL/GALLERY_FIRST | IMPLEMENTED AND USED | Grid proportions / service-process block / top gallery; same permission-gated workflow forms |
| mediaLayout=SIDE_GALLERY/TOP_GALLERY/INLINE_GALLERY/LOW_MEDIA | IMPLEMENTED BUT UNUSED as selector | Branches use detail.archetype and media.detail instead |
| dashboard.admin=EXECUTIVE/OPERATIONAL | IMPLEMENTED AND USED | Chart/KPI-first versus operational queue; real dashboard DTO/Chart.js |
| dashboard.operator/worker/user mapping | IMPLEMENTED BUT UNUSED as normal-page DNA switches | Values stored/reported; DashboardView selects dashboard.admin. Role capability tabs are independently real |
| PERSONAL_WORKSPACE/ACCOUNT_CENTER | IMPLEMENTED AND USED in showcase/CSS; unused stock admin preset | Do not equate labels with automatic per-role DNA rendering |
| auth=MINIMAL/SPLIT_MEDIA | IMPLEMENTED AND USED | Login DOM/layout switch with local supplied media and guarded auth workflow |
| navigation.style=STANDARD_HEADER/DARK_HEADER/TRANSPARENT_HERO_HEADER | IMPLEMENTED AND USED | Same AppHeader/MegaMenu. Background/tone changes; transparent is tinted sticky header, not a different navigation topology |
| navigation.style=COMPACT_APP_HEADER | IMPLEMENTED BUT UNUSED in stock/showcase preset selection | CSS min-height 58px; no separate compact navigation implementation |
| navigation.tone=light/dark/transparent | IMPLEMENTED AND USED | Header styling; transparent preset is governed by style-specific CSS |
| media.homepage/catalog/detail=none/low/medium/high/very-high | IMPLEMENTED AND USED | Binary display gates and extra galleries for high/very-high; not five calibrated image-density layouts |
| media.dashboard | IMPLEMENTED BUT UNUSED | Recorded; no dashboard media gate consumer found |
| catalog.mediaIntensity | IMPLEMENTED BUT UNUSED as render authority | Duplicate metadata; normal pages actually use media.catalog |
| variation freedom fields | IMPLEMENTED BUT UNUSED as enforcement | Policy metadata, not a sandbox or visual invariant checker |
| Typography hierarchy / container / responsive rules | IMPLEMENTED AND USED | Shared CSS foundation; no font-family DNA chooser or per-product breakpoint selector |
| visualVariationRisk / LOW_VISUAL_VARIATION | IMPLEMENTED AND USED for report/showcase | Counts matches to ONE fallback across seven fields; not cross-customer visual measurement or quality blocker |

### Homepage Section Reality

Exact allowlist: FEATURED_CATALOG, CATEGORY_EXPLORER, ANNOUNCEMENT_STRIP,
EDITORIAL_FEATURE, MEDIA_FEATURE, QUICK_ACTIONS, TRUST_SIGNALS, HOW_IT_WORKS,
POPULAR_ITEMS, RECENT_ITEMS, FEATURED_LOCATIONS, CAPABILITY_GRID, STATS_BAND,
CTA_BAND, SEARCH_DISCOVERY, CATALOG_DISCOVERY, ANNOUNCEMENTS.

`HomeView.vue:110` iterates the selected ordered sections, a real composition
control. QUICK_ACTIONS, SEARCH_DISCOVERY, category rail, announcement and forum
branches are distinct and used. But FEATURED_CATALOG / POPULAR_ITEMS /
RECENT_ITEMS / CATALOG_DISCOVERY use the same `featured` slice, not distinct
popularity/recency queries. CAPABILITY_GRID / TRUST_SIGNALS / HOW_IT_WORKS /
FEATURED_LOCATIONS use the same four capability tiles. MEDIA_FEATURE / CTA_BAND /
STATS_BAND use the same fetched-count stats band, not three media/CTA compositions.
RECENT_ITEMS, FEATURED_LOCATIONS, STATS_BAND, CATALOG_DISCOVERY and ANNOUNCEMENTS
have branches but are absent from the four stock section lists. Do not expose
these labels as independent mature V2 variants or invent business facts for them.

Exact dashboard section IDs: KPI_STRIP, TREND_CHART, COMPARISON_CHART,
DISTRIBUTION_CHART, ACTION_QUEUE, ATTENTION_REQUIRED, ACTIVITY_TIMELINE,
QUICK_ACTIONS, STATUS_DISTRIBUTION, WORKLOAD_PANEL, SCHEDULE_PANEL, RECENT_ITEMS,
NOTIFICATION_FEED, PROGRESS_OVERVIEW. `dashboardSections` maps labels, but the
normal dashboard dispatches KPI/chart versus archetype-specific queue/status
groups and capability tabs, not fourteen independent widgets. ACTIVITY_TIMELINE
is never selected in that map. Worker/user assignment is not a verified engine.

### Older UI_VARIANTS Vocabulary Is A Different Generation

| Older names | Current evidence / classification |
| --- | --- |
| professional/outdoor/warm/natural/premium/minimal | IMPLEMENTED BUT UNUSED: legacy data-brand CSS survives; current applyUiDna never sets data-brand |
| mega_overlay | IMPLEMENTED AND USED concept: actual hidden MegaMenu + mobile full-screen behavior, not a current enum |
| sidebar_legacy | DOCUMENTATION ONLY / reserved; no permanent sidebar shell implementation found |
| hero_marketplace/service_hub/content_discovery/portal_dashboard | DOCUMENTATION ONLY as current selector names; doc says exists, but no current dispatch for these exact strings |
| split_hero/full_bleed_hero/search_hero/editorial_hero | DOCUMENTATION ONLY as those proposed names; newer uppercase Hero CSS exists separately, not aliases |
| marketplace_hero/destination_home | DOCUMENTATION ONLY complete-page proposals |
| marketplace_grid/compact_cards | Base card fallback, not two distinct current geometries; compact_cards default string has no special CSS rule |
| data_list | IMPLEMENTED BUT UNUSED normal page variant: component class + 180px/media split CSS survives; new pages pass uppercase archetypes |
| visual_catalog/dense_catalog/editorial_feed/search_first | DOCUMENTATION ONLY exact names; do not count their newer conceptual analogues twice |
| commerce_detail/service_detail/information_detail | DOCUMENTATION ONLY as current lowercase selector names |
| commerce_gallery/booking_detail/service_profile/content_detail/facility_detail | DOCUMENTATION ONLY proposed taxonomy |
| account_hub/sidebar_account/activity_hub/contextual_sidebar | DOCUMENTATION ONLY current selectable variants; account tabs/forms exist, but no selectable local/permanent sidebar engine |
| analytics/operations | Real conceptual dashboard functionality under newer uppercase naming; not independent old-name runtime variants |
| workload/monitoring | DOCUMENTATION ONLY proposed complete dashboard variants |
| comfortable/compact | comfortable is DOCUMENTATION ONLY current enum; compact CSS is real as noted above |

Historical earlier versions may once have dispatched older names. This audit does
not reconstruct deleted releases or silently promote document claims to current
runnable implementation. Those past exact implementations remain UNCLEAR.

## C/D/T. Artifacts, Selection And Lifecycle

**Actual Persisted DNA Artifact = YES, with separate authorities.**

| Artifact | Producer | Consumer / lifecycle | Validation / selection |
| --- | --- | --- | --- |
| `frontend/src/config/uiDna.ts` nested UiDna type and four presets | Maintainer-authored source | main.ts/App.vue apply root datasets; normal views read activeUiDna; build-time env chooses preset | TypeScript types; invalid env falls back to SCIENTIFIC_INSTITUTIONAL; sections allowlist sanitization |
| `config/ui-dna.yaml` root nested mirror | Maintainer-authored | Policy/document mirror; a policy_loader reader exists but no caller found; NOT imported by frontend | No demonstrated standalone schema-to-runtime validation; mirror even contains personality=precise outside TS union |
| `product-plan.yaml.uiDna`, `customer-build-spec.yaml.uiDna` flat P3 maps | Product Planner; offline heuristic or live model | P4 validates cross-artifact agreement and persists customer config | Product-plan schema + planning_validator enums and media/module/role semantics |
| Customer `config/ui-dna.yaml` flat map | P4 APPLY_UI_DNA | Persisted per copied customer; inspected operation does not write TS, env, CSS or rendered composition | Executor test asserts YAML values, not actual browser-selected DNA |
| `uiDnaReport` runtime object / claimed `reports/ui-dna/current-ui-dna.json` | Runtime derived object; report-file writer not established | Showcase reads object; claimed JSON absent now | LOW_VISUAL_VARIATION informational comparison to fallback only |
| Black-box `ui-design-brief.json` | Deterministic ui_brief.py | Compiled into whole-app Master Prompt; model can interpret it; not a TS/YAML preset loader | Has hash and compositionFingerprint; distinct later architecture |

Example ACTUALLY persisted pet map (full original untouched in archived config):

```yaml
preset: SCIENTIFIC_INSTITUTIONAL
palette: HEALTHCARE_CLEAN
density: medium
homepageArchetype: INSTITUTIONAL
heroArchetype: SPLIT_MEDIA
listingArchetype: SEARCH_DIRECTORY
authArchetype: SPLIT_MEDIA
mediaIntensity: HIGH
```

That flat map is not the root nested runtime shape, whose fields include
`color.palette`, `layout`, `homepage.hero`, `catalog`, `detail`, `dashboard`,
`auth`, `navigation`, `media`, `variation`. P3's maintained product-plan schema is
at `requirement-workflow/schemas/product-plan.schema.yaml:28`; it is an artifact
contract, not a universal frontend JSON schema. Validation covers enum membership
and semantics, but does not prove every allowed palette/preset/custom override is
consumed. Nor does it establish universal density/navigation consistency.

Selection is NOT random/hash-based in the inspected mechanism:

- Canonical runtime: explicit build env or fixed fallback; showcase selection is
  manual and changes datasets locally, not the compiled activeUiDna object used
  across normal pages. It is not a persisted whole-product live switch.
- P3 heuristic: `choose_profile` uses domain/name/purpose/presentation keyword
  rules (resort, grocery, health, lab, service), then deterministic profile maps.
  HEALTH chooses a healthcare palette inside scientific preset; these independent
  choices expose the materialization mismatch. Do not restore this classifier.
- P3 live: one model planning call, with at most two artifact-repair calls.
  Planner emits both presentation and build plans in that call; no extra call
  uniquely required for each DNA field. Offline/fixture planner provider calls=0.
- Semantic Blueprint -> P4 compatibility adapter selects fixed INDUSTRIAL_SERVICE
  with DENSE_LIST/technical detail (`adapter.py:20`), not domain-diverse selection.
- Later black-box brief: deterministic requirement-signal inference; generated UI
  remains whole-app model discretion, with no copied preset engine guaranteed.

**Could two products intentionally differ? YES** by selecting different actual TS
presets/build env or explicitly adapting shared layouts. P3 artifact selection
alone is NOT sufficient proof. **Was random diversity demonstrated? NO.** Browser
protocol randomness is unrelated to design selection.

## E/F/G/L. Diversity And Quality Floor

| Dimension | Visible change | Invariant / safety boundary | Evidence strength |
| --- | --- | --- | --- |
| Hero | Split proportion, one-column search/minimal, taller stacked full-media | Same CTA/data component; collapse breakpoint | Real CSS/source; stock preset screenshots claimed but absent; full-media is constrained, gradient-backed + separate image slot, not true viewport photo background |
| Listing | Media row vs grid, dense row, category rail, preview pane | Same filters/status/actions/pagination/API | Strong runnable branches; new V2 row rendered; whole historical variant set not Golden-certified |
| Detail | Side vs top gallery, service context, information proportions | Same entities/role-gated workflow forms | Real CSS/branches; mediaLayout metadata adds no independent authority |
| Navigation / shell | Light/dark/tinted/compact header | Same identity/action/overlay architecture, focus/ESC behavior | Token/height variation only; no proven sidebar topology |
| Density / rhythm / widths | Padding, body line height, nav size, gap, public width | Readable controls; bounded page canvas | Real CSS; no automatic proof for all combinations, compact options not stock-selected |
| Radius / shadow / tone | Surface silhouette and contrast | Status meaning and action contrast | Real tokens; large radius/full-dark palettes must be requalified, not copied wholesale |
| Section order | Actual ordered blocks and prominence | Only genuine capabilities/content | Real iteration; aliases do not create genuine new semantics |
| Media | Hide/show, extra galleries, controlled ratio | Real owned/local/provenanced media and honest placeholders | Real API/read gating; intensity labels are not quotas; unrelated media can still degrade usefulness |
| Typography | Shared type hierarchy, relaxed body size | Font/system/localization/readability | No independent historical typography personality engine |

Intended invariants: API/permission/business logic, established Vue/Element Plus
control APIs, loading/error/empty states, useful navigation, readable hierarchy,
bounded widths, consistent crop ratios, usable forms/modal actions, responsive
collapse, keyboard access and action hierarchy. Some are enforced by existing
components/role policies; some only by instructions/manual checklist. Do not
describe shared CSS as immutable or a theorem that every derivative is good.

Actual acceptance layers:

1. **Source/artifact checks:** P3 enum/cross-artifact/module/media validation; P4
   materialization and copy receipts; conversion validator's source anchors for
   executive chart payload/grouping/Chart.js (`validate_conversion.py:607`). These
   do not verify YAML -> runtime DNA equality or visual appeal.
2. **Early P6 browser validation:** read-only live browser collector; DOM geometry,
   overflow/centering/card ratio/login/accessibility/network/console checks;
   screenshots and actionable repair handoff. `check_overflow`, `check_gutters`,
   `check_card_media` at 1809/1824/1843 are concrete. Repeated-card height/ratio
   thresholds are heuristics, not aesthetic judgment. BOUNDED_AI_ASSISTED exists
   as an evidence classification for supplied media-semantic observations; no
   model invocation implementation was found in this collector/evaluator.
3. **UI_DNA_ACCEPTANCE.md:** documents four preset builds and manual/recorded
   browser comparison. Its referenced screenshot directory/report are absent;
   not an executable comprehensive Golden-variant acceptance service today.
4. **Manual checklist/productization reviews:** visual direction, composition,
   variation justification, human QA; useful review intent, not demonstrated
   machine enforcement. The exact review-document markers have no executable
   enforcement found in inspected Python consumers.
5. **Later Stage 4/5:** frozen adapter execution, real browser evidence, geometry
   and diagnostics; genuine functional assertions remain independent of visual
   evidence. No beauty score and no guarantee that all domain/media copy is good.

Historical quality preservation is therefore **PARTIAL, not globally proven**.
Useful foundation and checks are real. Unsupported variants, no rendered-path
selection assertion, generic content/media leakage, and incomplete repair
convergence are evidence-backed weaknesses. Current controlled V2 comparison
also reproduces root mobile band overflow and Feedback split-collapse omission;
V2 corrects those fixture integrations without modifying root. No new mobile
product scope or customer repair is proposed by this audit.

## H. Stage-5 Visual QA / UI Diversity Actual Behavior

`requirement-workflow/blackbox/acceptance_revalidation.py:233` invokes Stage 5
via `run_visual_qa`, with frozen plan, adapter/binding and owned runtime context.
The visual collector runs through an adapter command or generic binding executor.
If unsafe Stage-4 state isolation prevents reuse, current revalidation code can
start a fresh independent visual runtime; it does not manufacture Stage-4 PASS.
When `diversityRequired` is enabled, a separate supplied adapter collects at
least two system descriptions and `evaluate_diversity` compares them.

Consumed visual evidence: viewport/route, DOM element boxes/visibility/enabled
state/labels/clipping, blank/crash markers, image decode evidence, screenshots,
network/console errors, optional cosmetic observations. Findings are categorized
CRITICAL/IMPORTANT/COSMETIC with evidence. Source hash is attached for bindings.
Current result explicitly delegates obligation accounting to STAGE_4_BROWSER_E2E.

Diversity consumes declared `requirementTraits`, routes, navigation, actions,
formGroups, workflowScreens, roleViews, dashboardSections and pageTypes. It
normalizes selected English domain terms then uses Jaccard/counter similarities.
Collapse requires materially different traits, >=6 high-similarity metrics, and
no meaningful workflow/page-type difference. Color/theme differences do not count.
Limit: regex normalization is ASCII-oriented; Chinese-only descriptions may
normalize away. Input descriptions/collection quality matter; it is not visual
pixel inspection or complete semantic evidence of non-cloning.

| Question | Actual answer |
| --- | --- |
| AI/provider invocations by inspected Stage-5 evaluators | 0; adapter generation/whole-app generation/Stage-6 repair are separate |
| Customer source mutation | None by evaluators; read-only collection and results |
| DNA produced / variants selected | NO / NO |
| Repair performed | NO; findings may feed separately bounded Stage 6 |
| Material contribution to good UI | Can reject broken/unusable required views and suspicious structural cloning; cannot create a good composition or certify aesthetics |

The historical Stage-5 smoke still has a real receipt in
`/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/stage5-live-smoke-1788408891/visual-qa/output/visual-qa-result.json`:
PASS, 3 pages / 3 screenshots / 3 viewports, 0 findings. It is a small static smoke
system, not three rich customers. The diversity suite includes synthetic approval,
scheduling, incident and inventory descriptions; test names explicitly cover
renaming-only collapse and shared components with different workflows. Those are
mechanism regressions, not evidence that historical customers received good DNA.

## J/K. Preserved Three-Domain Customer Comparison

Source identities/manifests are captured in source-evidence.json. All source trees
were read only; no application was started.

| Dimension | Pet clinic copy-conversion | A8 library acquisition | Room booking |
| --- | --- | --- | --- |
| Exact source location | `requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-clean-benchmark-acceptance/archived-target-before-clean-restore-20260826T222353Z/frontend/src` | `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/java-spring-boot-stable-track-benchmark-a8-20260905T072800Z/customer/frontend/src` | `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/coherent-demo-rooms-20260908T135629Z/customer/frontend/src` |
| Reuse | 118 files; 68 shared root paths, 60 exact bytes | 3 files; 0 shared source paths | 4 files; only styles.css shared path, 0 exact bytes |
| Shell / navigation | Canonical dark sticky header, mark/name/menu/account, hidden overlay | Custom white header + visible horizontal role links | Custom white header + visible navline/role links (source); login split captured |
| Hero / entry | Copied preset Hero; YAML requests split auth but stock source defaults minimal | Dark green editorial login intro with Georgia heading; no queue Hero | Teal intro/login, serif headline; operational pagehead instead of Hero (source) |
| Width | Canonical public 1180/admin 1440 | Custom max1240 + 32px padding | Main max1304 + 24px; aligned header inner1256 |
| Card / list | Canonical SEARCH_DIRECTORY horizontal media rows | Native table + detail panel, 1.35:1 queue split | 3-column room cards with 190px photos; date/list rows; detail/booking splits (source) |
| Tone / type | Scientific blue, shared system sans; Chinese identity plus generic English labels in viewed shot | Green/off-white, system body + serif entry/guidance | Teal/white, system body + serif intro |
| Density / rhythm | Preset medium/shared spacing | Explicit compact table labels, bounded custom gaps | Custom filters/metrics/list spacing, wider content grid |
| Section composition | Stock blocks plus Blueprint extensions | Creation form/guidance and role queue/detail | Room discovery, booking history, arrivals, maintenance (source) |
| Media | Catalog photos/placeholder; viewed microscope and unrelated generic items | CSS book-like intro shapes; no fetched photographic catalog | Source has local room image slots and fallback; protected-room rendering NOT proven by shots inspected |
| Admin | Shared dashboard/table grammar and role-driven tabs | Librarian decision workspace | Space manager/front desk layouts in source; capture reached login |
| DNA authority | TS fallback; flat planned overrides not automatically applied | No historical preset engine imported | No historical preset engine imported |

Rendered observations, not aesthetic scores:

- Pet `p6-v1-post-p7-revalidation/screenshots/owner-resources-1440x900.png` visibly
  retains canonical media rows and dark overlay header, while customer identity
  coexists with `Catalog`, `Shared Equipment Kit` and a microscope photograph.
  That is direct evidence of incomplete domain adaptation, not successful DNA
  identity expression. P7 V1.6 reports 4 original findings still open and
  VALIDATE_REPAIR_REVALIDATE_LOOP=NOT_CONVERGED; keep that historical truth.
- A8 `initial-validation/revalidation/stage5/desktop-librarian-approved-detail.png`
  visibly shows green/white visible tabs and table/detail geometry, distinct from
  the canonical catalog. Its benchmark-result.json records 28/28, Stages3/4/5/7
  and restore PASS, zero repair. Stage5 receipt has 48 captures / 4 viewport
  configurations / no findings. This proves that historical measured functional
  outcome, not universal aesthetic acceptance or preset-engine success.
- Room `roomsManager-desktop-0.png` and `rooms-medium-0.png` visibly show login
  and `Please sign in to continue.` The Stage5 receipt is FAIL, 120 critical
  findings /108 screenshots/3 viewports, with auth-me 401 console errors. Names
  of captures cannot substantiate successful protected-room layouts. Do not
  diagnose/reclassify that historical failure here; presentation remains source-
  evidenced, and application-quality certification is unavailable.

**Domain-driven** differences: entity names, content/roles/actions, workflows and
media subject. **DNA/variant-driven** differences require an actual selection ->
consumer -> geometry chain. Pet has canonical fallback, not evidence the requested
healthcare override was applied. A8/rooms differ structurally through independently
authored model output. Across these samples the claim that DNA prevented cloning
is **NOT PROVEN**. The runtime's capacity for controlled diversity IS implemented.

## M. Cost And What Not To Restore

The runtime preset library itself requires **no planner, Blueprint or provider**.
Explicit configuration activates it deterministically. P3 product planning adds
locale/terminology/roles/navigation/media/analytics/build-spec contracts and may
use 1 live call + <=2 repairs, or 0 calls offline. Semantic Blueprint is a separate
compatibility path, not a prerequisite of TS tokens/layouts. Later UI brief is
cheap deterministic prompt input, not a design agent.

Do not restore: domain-keyword profile classifier; duplicate flat/nested mirrors;
P3/P4 orchestration just to choose style; semantic UI graph/Blueprint; mandatory
multi-product diversity scoring; full fourteen-section dashboard taxonomy;
seventeen semantic homepage labels; aesthetic judge or visual critic; extra DNA
provider stage; visual repair loop as a substitute for vetted reusable variants.
Keep useful local controls, CSS/layouts, explicit selection and cheap rendered
invariant checks. Existing functional acceptance must remain independent.

## N. Current V2 Fixed Dimensions

Actual `factory-v2/starter/frontend/src/config/uiDna.ts:25` accepts palette env
only, default OUTDOOR_ICE, then sets navTone=dark, density=medium, radius=small,
elevation=subtle. Six palettes survive, but no profile or structural selector.

| Surface | Current fixed grammar | Homogeneity consequence |
| --- | --- | --- |
| Shared shell | Dark header, identity/actions, authored grouped overlay menu; public1180/admin1440 | Same first-level chrome across products; nav groups vary only as authored content |
| ProductEntry | Split image/product side + bounded auth panel | Same entry mass; no minimal selector |
| ProductLanding | Helper hardcodes SPLIT_MEDIA; quick/featured/capability/update defaults | Same Hero and section rhythm; sections can already be removed/reordered by props |
| MediaBrowse | Hardcoded SEARCH_DIRECTORY; repeated horizontal image rows | Strongest systematic row-only discovery signature |
| ActiveWorkspace | Queue/detail admin-split 1.1:.9 | Same current-work proportions; actual actions/states supplied by domain |
| TwoPaneWorkspace | Form/history split | Useful invariant, but identical form/history visual rhythm |
| OperationalDashboard | KPI + OPERATIONAL queue/status lanes + analytics tab | Same KPI/queue arrangement; real chart data remains supplied |
| ManagementSurface | Filters/table/icon actions/edit/delete dialogs | Similarity is usually desirable for repeated management work, not necessarily a defect |

Viewed existing V2 ProductLanding and MediaBrowse fixture shots confirm split Hero,
directory rows and common chrome. Fixture uses SCIENTIFIC_BLUE, not default outdoor;
the reused street-charging photo is explicitly representative fixture content,
not a customer/domain-DNA selection. Existing verification records 30 PNGs and
provider-free tests; it proves supplied composition render/interaction, not how
a future Builder adapts it. UI Floor enforces structural/import/token anchors,
not selected profile identity or pixel-fidelity/Golden quality.

## O/P/R/S/Y. Migration Boundary

| Historical mechanism | V2 classification | Proposed boundary, NOT implemented |
| --- | --- | --- |
| Concrete palette tokens | DIRECTLY REUSABLE | Already extracted; vet actual surface/control contrast for any exposed profile |
| Shared canvas / type / controls / states | DIRECTLY REUSABLE as invariants | Preserve readable hierarchy, efficient management, modal/focus/navigation and responsive grammar |
| Directory rows vs VISUAL_GRID | REUSABLE WITH SIMPLIFICATION | Two actual MediaBrowse structures, same data/actions/filters/pagination; fixture gate before exposure |
| Medium vs compact/relaxed density and gap | REUSABLE WITH SIMPLIFICATION | Coherent profile-level presets; avoid contradictory density+whitespace overrides; efficient admin baseline remains bounded |
| Small/medium/large radius and shadow | REUSABLE WITH SIMPLIFICATION | Do NOT re-export 22px cards/30px section radii wholesale; bounded <=8px repeated cards unless established system requires otherwise |
| Light/dark header tone | REUSABLE WITH SIMPLIFICATION | Same shared shell and overlay topology, contrast-tested pair only |
| Transparent/compact header and sidebar_legacy | NOT NEEDED now | Not evidence of alternative mature shell; no new permanent sidebar/frontend duplication |
| Hero SPLIT_MEDIA/MINIMAL/SERVICE/full-media | REUSABLE WITH SIMPLIFICATION | Keep split first; later qualify a genuinely useful alternative. Full-media's historical naming is not trustworthy photo-background proof |
| Landing section order | DIRECTLY REUSABLE | Existing sections prop; reorder genuine supplied blocks, no fabricated popularity/statistics/trust |
| Detail layouts / category rail / split preview | NOT NEEDED for first experiment | Possible later bounded reuse if required and fixture-qualified, not automatic whole catalog restoration |
| Two-pane proportions / dashboard arrangements | REUSABLE WITH SIMPLIFICATION later | Preserve current-work hierarchy, chart semantics and actions; no additional variant initially |
| Media gates / ratio | REUSABLE WITH SIMPLIFICATION | Optional legitimate media, stable crops; no per-entity semantic rewriting or mandatory media quota |
| Typography personality engine | NOT NEEDED | No mature historical engine exists; shared hierarchy/localization stays invariant |
| Personality/contrast/saturation/freedom descriptors | NOT NEEDED | Not independent render authority; persist a rationale instead of decorative knobs |
| Duplicate YAML/runtime presets | INCOMPATIBLE | One selection artifact actually consumed by all compositions, not another inert mirror |
| Planner + Blueprint + semantic section ontology | TOO COMPLEX | No restoration for V2 diversity |
| Structural-collapse heuristic as quality gate | NOT NEEDED | Can confuse functional structural traits with visual personality; do not add a score/judge pipeline |
| Per-page free styling / domain classifier / random CSS | INCOMPATIBLE | Consistency within product, explicit reproducible selection across products |

Canonical invariants should cover established components/API contracts, truthful
business states/permissions, accessible and readable action hierarchy, data-bound
charts/forms, loading/empty/error behavior, stable media/control geometry, shared
shell alignment, responsive collapse and local/provenanced imagery. Widths may
be bounded profile values only if independently qualified; no arbitrary CSS.

Structural candidates are NOT automatically interchangeable: a page's legitimate
primary task can determine its composition, while its profile controls supported
presentation. A profile must never force a public landing, photos, admin KPI,
sidebar or workflow capability absent from requirements. Dense operational screens
may appropriately keep low/no imagery within an otherwise media-rich product.

## Q. Small Variant Budget, Not Seven Times Three

| Composition | Recommended first experiment | Later candidate only after proof |
| --- | --- | --- |
| AppShell | One overlay topology; optional paired light/dark tone | No sidebar until independent UX evidence demands it |
| ProductEntry | One proven split composition, honest optional media | Minimal entry from real historical login branch |
| ProductLanding | One split Hero, two coherent rhythms using actual section order | Minimal/full-width Hero only after real-media/first-viewport checks |
| MediaBrowse | Two: directory rows / visual grid | Dense list only for genuine use, not variety quota |
| ActiveWorkspace | One current-work queue/detail | At most two bounded proportions after fixtures |
| TwoPaneWorkspace | One form/history | No alternative merely to multiply variants |
| OperationalDashboard | One operational arrangement | Executive/chart emphasis only when real required analytics exist |
| ManagementSurface | One efficient management grammar | Density tuning, not public galleries/redesign |

**1-3 per major composition is sufficient as an upper bound**, not a target.
Two coherent product profiles with one strong row/grid switch can test the thesis.
Do not expose partial EDITORIAL_CARDS, misleading full-bleed, aliased semantic
sections, or any candidate that has not met the same floor as the default.

## T/U/V/W. Selection, Artifact And No New Agent

| Choice | Within-product consistency | Reproducibility / debugging | Cost / caveat |
| --- | --- | --- | --- |
| Small explicit profile artifact | Strong if all consumers bind it | Inspectable/versioned, frozen with source | Best; tiny enum contract, no design DSL |
| Builder discretion in prompt only | Possible, not guaranteed | Difficult to distinguish coherent selection from drift | No extra call, but weak authoritative evidence |
| Deterministic customer hash | Consistent | Repeatable but unrelated to user/domain needs | Avoid random-looking mismatches; unnecessary mechanism |
| Variants without artifact | Depends on component choices | Multiple hidden local choices | Simpler initially, but inconsistent pages/debugging risk |

Recommended conceptual shape: a small `frontend/src/config/uiProfile.ts` selection
with **version + supported profileId + concise rationale**. Resolved preset lives
in the maintained composition library; do not duplicate every token into a YAML
mirror or store routes/selectors/business facts. The existing Builder inspects
requirements, chooses ONE supported profile once, persists it, and adapts relevant
compositions. Selection is model-decided once and deterministic thereafter.
Changing the chosen profile is an explicit product decision, not each render.

A minimal future check should reject unsupported IDs and prove rendered attributes/
geometry agree with selected configuration. It should not silently fall back to
a contradictory default. No planner, classifier, UI DNA agent, new provider call,
new semantic acceptance surface, score or repair stage is required.

## X. Product Finisher Relationship

Current V2 Finisher already freezes src/config, routes, auth/API/stores/packages,
acceptance truth and backend, and validates promotion/build/functional smoke. It
is one optional provider invocation, independent of DNA selection. However its
prompt expressly allows substantial presentation restructuring, and CSS/component
files remain writable. Frozen config bytes alone do NOT prove chosen geometry
survives; a hardcoded class can bypass an unchanged profile.

Future contract should preserve the profile and its supported structural choices,
polishing hierarchy/contrast/copy/crops within them. Require existing profile
bindings to remain effective, not merely a frozen inert file. No hidden profile
change or free redesign by Finisher. Existing human review remains product-feel
authority; do not add a critic/LLM judge. Existing Functional Floor stays separate.

Media participates as presentation: technical restrained ratios, discovery grids
with useful real photos, and low/no-image operations. Preserve entity stable-ID
bindings, provenance/local paths, alt/fallback and honest representative labels.
No fake ratings, progress, location, popularity, capability or availability.
AI images and mandatory hotlinks remain excluded. Shared shell/profile can remain
coherent while admin surfaces intentionally use less media.

## Z. Options And One Next Implementation Experiment

| Option | Diversity | Quality floor | Reproducibility | Builder / Finisher burden | Complexity / provider / maintenance |
| --- | --- | --- | --- | --- | --- |
| A. No DNA; one composition style | Low beyond content/domain workflow | Strong starting defaults; homogeneity persists | High default repeatability | Low / polishing one grammar | Lowest; 0 extra calls |
| B. Small historical subset + runnable variants | Meaningful bounded geometry + tone | Strong only after each exposed variant is fixture-qualified | High with one persisted selection | Small coherent choice / preserve profile | Small; 0 extra selection calls; finite support matrix |
| C. Full historical UI DNA | Broad theoretical choices; partial real maturity | Uneven and materialization mismatch risk | Multiple authorities/metadata | High planner/repair/QA coupling | High; live planner up to1+2 calls plus downstream stages; reject |
| D. Free Builder redesign | Potentially high, uncontrolled | May lose proven hierarchy/controls | Depends on generated source, no predictable profile | High / Finisher may redesign again | Low initial implementation, high regressions; no warranted quality guarantee |
| E. Palette-only coherent profile | Cosmetic difference | Easiest token-safe subset | High | Very low | Lowest incremental; 0 extra calls; fails to answer structural cloning concern |

**Recommend B**, limited to **two profiles**, not full historical restoration.

One next task:
`IMPLEMENT_FACTORY_V2_CONTROLLED_UI_PROFILES_V1`

Its single bounded experiment should:

1. Derive a restrained directory profile from SCIENTIFIC_INSTITUTIONAL and a
   visual-discovery profile from WARM_MARKETPLACE. Preserve useful historical
   token/composition mechanisms, not their domain-keyword rules or all token values.
   Initially vary directory-row/grid browse, paired surface/header tone and
   qualified medium versus relaxed landing rhythm; pin efficient admin grammar.
2. Persist one small profileId/version/rationale in customer config and make the
   existing seven compositions consume the same resolution. Builder chooses it
   within its EXISTING invocation. Default/fallback must be explicit and coherent.
   No new inference role/provider call, design DSL or planner.
3. First use the SAME fixture records/images/actions under both profiles. Compare
   actual desktop/mobile screenshots, DOM geometry, long labels, media/no-media,
   loading/empty/error and navigation/form/dialog interactions. Same-content
   comparison isolates DNA effect from domain text/images. Reject any weak variant;
   do not require an aesthetic score or arbitrary pixel-difference threshold.
4. Preserve composition functions, meaningful controls/states/action hierarchy,
   keyboard behavior, readable contrast and bounded geometry; configuration and
   rendered output must agree. Add tiny selection/unknown-ID/binding regression
   checks plus existing functional tests, not a new quality architecture.
5. Finisher preserves selected profile and structural bindings and remains optional.
   Once fixture qualification is green, a later separately authorized two-domain
   RAW Builder comparison can measure cross-product diversity and within-product
   consistency with equivalent floor. No such benchmark is run in this audit.

This answers the narrow question: visibly different products from the same
canonical composition floor, WITHOUT restoring V1 planning/QA complexity.
Everything above is a design recommendation. No profile/variant has been added.

## Preservation And Closure

Only this new audit directory was written. The final preservation-result.json
compares repository source/config/historical evidence with the initial 70,278-file
identity baseline, including HEAD and staged/unstaged tracked diffs. Generated
dependency/build/cache directories and .git are excluded from file hashing; Git
identity is separately recorded. The existing preview server/cache is not new
customer execution. Selected external historical frontend identities are checked
separately in customer-preservation-result.json. No runtime/container transitions
were performed, and no earlier output was overwritten.

Final authoritative audit counts/results are in machine-result.json. No delivery,
customer PASS or future Golden-variant certification is manufactured here.
STOP: the recommended implementation is not executed.
