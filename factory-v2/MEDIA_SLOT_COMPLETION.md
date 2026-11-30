# Media Slot Completion V1

Optional, provider-free, explicitly invoked **after FINAL FUNCTIONAL PASS**. The normal
runner is unchanged. No Builder, Fixer, Finisher, planner or visual judge is required.
Default: disabled. This is presentation metadata, never business image CRUD.

## Explicit Invocation

From `factory-v2/`, only after separately authorizing a real customer experiment:

```sh
python3.11 -B -m factory.media_completion --enable \
  --source /absolute/accepted-run/source \
  --functional-result /absolute/accepted-run/result.json \
  --intents /absolute/media-intents.json \
  --desktop-smoke frontend/smoke/media-desktop.mjs \
  --backend-url http://127.0.0.1:OWNED_BACKEND_PORT \
  --output /absolute/fresh-media-completion
```

Omit `--enable` for a no-work/no-write result. No provider is imported/invoked by this
command. Enabled runs require executed passing API/browser tests and completeness,
matching result/source paths, explicit slots,
and an existing ordinary desktop Playwright script. No result-file search is performed.
The caller owns the fresh backend/runtime and reset when its smoke script needs them;
the command owns/closes its ephemeral built-frontend preview and Chromium. API calls
are proxied to the explicit loopback backend, never a guessed route/login.

## Supported Binding Contract

Optional starter media primitives have additive opt-in props:

- `ProductHero`: `media-slot="overview"`.
- `EntityImage`: `entity-type="collection" :entity-id="existingId"`.
- Historical customer `HeroSection`/`ProductLanding` hero slots and
  `EntityCard`/`ProductLanding`/`MediaBrowse` entity slots remain readable for media
  compatibility only; these compositions are no longer copied by Starter/Builder.
  Their `entity-type="collection"` forwards
  the existing display record's `id`. ID zero, numeric IDs and stable string codes work.
- Existing `getEntityMedia(entityMedia, type, id)` still reads the same type-plus-ID
  key convention. No display-name mapping or new business fields are introduced.

Vue/TypeScript parsers resolve actual component imports and static explicit slot/type
props. Arbitrary DOM, unknown aliases and dynamic slot/type names are not inferred.
The two small shipped data-bridge helpers must be byte-identical: older/custom data
bindings are **UNSUPPORTED**, not automatically rewritten or migrated. Page/component
wording and styling may already be adapted; they are preserved, with actual slot
forwarding proved in the browser. There is no page/component rewriter.
No slot props means no change. Explicit existing image/media props take priority.
Any existing slot-map entry is preserved conservatively, including an unverified entry;
completion is not a repair mechanism for existing bad mappings.

Only `frontend/src/presentation/media-slots.json` and new localized assets/credits under
`frontend/public/assets/product/completion/` change. No page, component, CSS, profile,
route, action, label, API, authentication, database, seed or acceptance file is rewritten.
Component geometry stays native to the customer layout; no universal Hero split is forced.
Missing/broken images retain no-image fallbacks and existing actions. Representative
media is explicitly disclosed; public credits preserve creator/source/license links.

## Intent And Acquisition

Use the existing query/purpose/aspect/dimensions representation with one explicit target:

```json
{
  "version": 1,
  "requests": [{
    "slot": {"kind": "hero", "key": "overview"},
    "query": "representative fieldwork photograph",
    "purpose": "representative",
    "aspect": "landscape",
    "approvedLocal": {
      "path": "/absolute/approved/photo.jpg",
      "provenance": {
        "sourceUrl": "https://source.example/photo.jpg",
        "pageUrl": "https://source.example/photo",
        "creator": "Actual photographer",
        "license": "CC BY 4.0",
        "licenseUrl": "https://creativecommons.org/licenses/by/4.0/",
        "aiGenerated": false,
        "sha256": "EXACT_APPROVED_BYTES_SHA256"
      }
    }
  }]
}
```

Entity target: `{"kind":"entity","type":"collection","id":7}`. These IDs must already
exist; the desktop check must witness those actual bindings. `purpose` is representative
or context, never fabricated location/rating/availability. Missing semantic query means
NO_MEDIA for that target. At most **six requests/localized assets**, not a quota; approved
local SHA or selected URL reuse avoids duplicate acquisition. Shared assets must satisfy
each target's dimensions. One 90-second acquisition deadline spans the whole run.

For a selected network asset, omit `approvedLocal`, provide `sourceUrl`, `extension`
(`.jpg`, `.png`, `.webp`) and `provenance` with matching source URL and the same approval
fields (the downloaded bytes receive their own hash). Otherwise the existing bounded
Commons catalog search is used with reusable metadata enabled: photographer, license,
photographic category and no known synthetic/AI labeling. Missing trustworthy metadata
fails closed to NO_MEDIA. The legacy Finisher search defaults are unchanged.
CC BY, CC BY-SA, CC0 and public-domain license URLs are admitted; caller/source metadata
is not a legal or image-authenticity certification. No AI-image capability exists.

Native `MediaAcquirer` handles HTTPS safety, capped bytes, decoding/dimensions, direct
download and technical-failure-only exact-image screenshot fallback. Screenshot capture
retains the same attribution/license; invalid bytes do not trigger synthetic replacement.

## Desktop Validation And Promotion

The protected customer-owned `.mjs` exports `verifyDesktop(page, context)`, using ordinary
Playwright assertions, not a navigation DSL. Context supplies `frontendUrl`, `backendUrl`,
`output` and `inspectMedia()`. It navigates/authenticates through known customer code,
calls `inspectMedia()` on relevant served surfaces, exercises existing CTA/entity actions,
and returns `{heroActions: ['overview'], entityActions: ['["collection","7"]']}`. These
are execution receipts, not instructions or generated routes. The host independently
requires all requested bindings to render, correct decoded dimensions/served byte hashes,
credit links, 1440 x 900 screenshots and no console/page/network/HTTP errors. Scripts
must write their own optional evidence outside source. See the neutral test fixture.

The source is copied excluding generated outputs/dependencies. Source identity and
frozen PASS/intents are recorded. `npm ci`, typecheck/build and desktop validation run
against that isolated copy. All other files/modes, original source, input evidence and
all customer configuration are rechecked. Only then is the workspace atomically renamed to the fresh
output's `source/`, with `promotedSource` set. This never overwrites the accepted input.
Failure retains diagnostics/candidate but no promoted source, no automatic repair/retry,
and no downgrade/mutation of the earlier Functional PASS.

Outcomes: COMPLETED, PARTIAL, NO_MEDIA, UNSUPPORTED, VALIDATION_FAILED. Exit 0 includes
advisory NO_MEDIA/PARTIAL; exit 1 is unsupported/validation failure. Inspect `result.json`.
No-media/all-preserved runs perform no extra build or promotion. Optional Finisher is
still separate; its existing helper-copy mechanism supplies blank slot data/compatible
Hero helper to older frontends without replacing their entity-media map or adding a call.

## Provider-Free Verification

```sh
python3.11 -B -m unittest discover -s tests -p test_media_completion.py -v
python3.11 -B tools/check_media_completion.py /absolute/fresh-fixture-output
python3.11 -B -m unittest discover -s tests -v
```

One domain-neutral fixture reuses the approved real reference photograph for one empty
Hero and three typed IDs, intentionally sharing one asset. Test-only list/grid layouts build/render
at desktop only, with CTA/navigation, entity actions, metadata, unmapped fallback and
broken-image fallback exercised. Fixture PASS inputs are controlled test data, never a
claim of real customer functional acceptance. Existing responsive regression checks are
left intact; the optional completion adds no mobile visual workflow or aesthetic score.
Fixture dependency installs use offline npm/cache; acquisition tests use controlled
transports and bytes. Install prerequisites beforehand; no live catalog is needed.

Limitations: no automatic slot migration, arbitrary page edits, semantic intent inference,
new image CRUD, mobile visual campaign or proof that missing business requirements are
implemented. Human visual review remains final. A real customer benchmark needs separate
authorization; this implementation task does not run one.
