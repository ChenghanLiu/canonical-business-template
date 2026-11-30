# Demo Content And Web Assets

Stage 2 compiles the demo-content rules and UI Design Brief into the existing
Master Generation Prompt. The coding agent chooses native customer seed code,
coherent fictional records, valid relationships/ownership and useful workflow
states. Role accounts must be documented, explicitly demo-only, and use normal
authorization. Bootstrap must be deterministic, idempotent on restart, preserve
user changes, and support a documented known-baseline reset. Explicit frozen
requirements for an empty state take priority. There is no business seed schema,
ORM graph generator or new reset protocol. Seeds do not satisfy dynamic acceptance.

## Optional Imagery

Only use imagery when it materially helps the domain/UI. Real reusable web images
are allowed; AI-generated illustrative/photo assets and generated placeholder
artwork are prohibited. Icons, initials and data-driven charts remain allowed.
The model must inspect actual source/reuse information. A search result or a
provenance record does not establish redistribution rights. Do not acquire private
or authenticated content, PII photos, watermarked previews or arbitrary copyrighted
search-result images. Omit optional imagery if an appropriate source is unavailable.

## Acquisition Contract

When external images are used, the customer root contains exactly one
`demo-assets-manifest.json`: `{"schemaVersion":1,"assets":[...]}`. Entry fields:

- `origin`: `WEB`; `required`: boolean.
- `localPath`: customer-relative regular source file, not a symlink or build cache.
- `publicPath`: plain same-origin frontend-service URL path, optionally proxied to
  the backend. No remote hotlinks, traversal, escaping, queries or fragments.
- `sourceUrl`: exact HTTPS image URL (preferred), or authorized image source page
  with the explicit browser target described below; `sourceProvider`: provider/creator.
- `licenseId`, `licenseUrl`, `licenseNote`: known reuse terms plus attribution.
  Supported IDs: PUBLIC-DOMAIN, CC0-1.0, CC-BY[-SA]-2.0/3.0/4.0.
  Public HTTPS license citations may include a section fragment, retained verbatim
  in provenance; they are not download targets. Direct `sourceUrl` download URLs
  remain fragment-free. Neither URL allows credentials, private hosts or non-443 ports.

The model may leave entries pending, without placeholder files or invented
receipts. After the real provider returns its canonical generation result, Stage 2
acquires these entries before independent builds and source hashing. The confined
coding provider gains no extra network or filesystem permissions.

The host boundary records `retrievedAt` (UTC), `contentHash` (SHA-256), `mimeType`,
`width`, `height` and `byteLength`. Already-local acquisitions require all receipt
fields. The boundary does not silently remove customer markup. Required functional
images must pass; optional presentation failures remain explicit degradation as
described below, never successful web acquisition. Alternate sources must be
explicitly predeclared as exact-byte, licensed mirrors as described below.
No manifest is needed for an application without external imagery.

## Browser Image Acquisition

New requests may declare `acquisitionRequirement: "VISIBLE_IMAGE"` only when the
frozen requirement permits a local capture of the intended visible image. Missing
declarations retain legacy `ORIGINAL_BYTES` behavior. `ORIGINAL_BYTES`,
`ORIGINAL_RESOLUTION`, and any acquisition-plan `expectedContentHash` forbid a
screenshot; original files, downloadable originals, hashes and original resolution
must not be silently replaced. This declaration never overrides frozen truth.

Direct download remains first, with its existing retry/mirror policy. An eligible
failure may then make one browser attempt: HTTP 403/429/502/503/504, a transport
failure, or a correctly typed HTML wrapper. Unsafe URLs, TLS trust errors,
redirects, byte/dimension limits, corrupt/unsupported image payloads and hash
contradictions cannot trigger capture. Retry-After is still honored; an excessive
wait blocks fallback rather than evading a rate limit.

For HTML pages, declare `browserTarget: {"imageUrl":"https://..."}` or
`browserTarget: {"selector":"img#licensed-photo"}`, or both. The selector is
ordinary CSS for one img, not a browser workflow. A direct image document supplies
its own exact source identity. An undeclared HTML image, multiple matches, a
responsive source contradicting imageUrl, or missing target decode proof blocks
acquisition. There is no LLM target guess and no whole-page screenshot.

The isolated host Chromium reuses the framework's Playwright dependency, with
page scripts/workers/websockets/downloads disabled. Every document/image/style
request is intercepted; Python's existing bounded HTTPS worker validates public
DNS, pins TLS and checks response bytes. Chromium DNS is disabled. No cookies,
credentials, proxy fetch, redirect or customer browser session is used. The capture
budget is at most 20 seconds, eight resources and 8 MiB of resource bodies, all
inside the existing 60-second batch deadline. Individual response limits remain
3 MiB. Requests to other documents or resource types are blocked. Owned browser
and worker processes are always closed; there is no external fetch during restore.

Only a decoded, uniquely selected, unobscured img within the bounded 1440x1000
viewport is captured, at device scale 1. Overlapping elements, decorative frames,
filters/transforms, changed identity/geometry and missing source-image decode facts
fail closed. The worker takes an element PNG screenshot; Python independently
decodes it and applies the existing byte/pixel/dimension limits. JPEG/WebP paths
use deterministic non-generative format conversion followed by the same validation.
Validated files publish through the existing atomic localization path.

New receipts identify `acquisitionMethod: DIRECT_DOWNLOAD` or
`BROWSER_SCREENSHOT`. A screenshot retains the original licensed source and uses
`origin: PUBLIC_PAGE_SCREENSHOT_FALLBACK`. Its portable `browserAcquisition`
records requested/final URL, UTC capture time, selection method, exact target
identity, decoded source hash/dimensions, capture bounds, request hash, local path,
output MIME/dimensions/bytes/hash and the direct failures that caused fallback.
The native Stage-2 attempt list also retains direct and browser failures. Offline
validation binds this receipt to the unchanged request and actual local bytes.

Successful capture is acquired imagery, not a presentation placeholder. Failure
remains explicit nonrepairable ENVIRONMENT acquisition unavailability; malformed
host proof is FRAMEWORK-owned. Required unavailable assets still block verified
quality while independent evidence continues. A missing/corrupt completed local
file remains a customer integrity defect. Existing optional placeholders remain
separate DEGRADED evidence and are never counted as acquired images.

During Stage 2 customer repair, host finalization evidence is bound to the exact
post-finalization customer source, repair round and receipt hash before independent
revalidation. An offline pending-file observation cannot erase a known acquisition
or integrity failure, or change its owner. Successful finalization never replaces
fresh local-byte validation. Stale source/round bindings and altered receipts fail
closed. Revalidation does not repeat acquisition; actual customer asset defects may
enter the remaining bounded repair round, while environment unavailability remains
non-repairable.

Limits: 20 single-frame PNG/JPEG/WebP images, 3 MiB each, 30 MiB total, dimensions
16-4096 pixels and at most 16 megapixels, 64 KiB completed manifest. Download budget:
15 seconds per attempt, at most three attempts per asset across all providers, and
60 seconds per batch. No redirects, credentials,
cookies or proxies; resolved addresses must be public and TLS uses the original
hostname. A bounded worker also caps DNS/TLS/header stalls. Exact duplicate URLs
are fetched once per batch; there is no global image cache or media repository.
Host Python needs Pillow only when images are declared. Missing Pillow is an
environment blocker; use a maintained Pillow installation in the framework runtime.

Pinned TLS sockets explicitly negotiate HTTP/1.1 through ALPN, retaining normal
certificate and hostname validation. Pinning must not drop HTTPSConnection's
normal protocol negotiation. No alternate address or identity is used to evade
a source's rate limit.

## Bounded Resilience

429/502/503/504 and connection resets/timeouts may retry, at most twice after the
initial attempt. Retry-After accepts integer seconds or an HTTP date. Waits are
capped at fifteen seconds and the remaining batch deadline: a longer requested wait
suppresses that retry, never retries early. Without a usable header, backoff is
one then two seconds. TLS trust errors, 401/403, ordinary 404 and invalid image,
license or hash data are not transient retries. A preapproved mirror may follow
an unavailable source (including 404/410), but never a content-integrity failure.
Persistent source unavailability remains ENVIRONMENT, not PASS or CUSTOMER.

Valid pending entries remain pending during offline acceptance and restore. They
are unavailable acquisition dependencies, distinct from completed receipts whose
files were deleted or corrupted (a real integrity failure). Read-only validation
still checks all completed entries; a pending image cannot hide corruption.
Environmental acquisition failure is isolated per image. Independently verified
images and their provenance may be localized, while failed entries remain pending
and the collection remains DEGRADED. Only unavailable required entries' declared build
dependencies are blocked. If this partial publication changes a manifest bound by
an acquisition plan, the host refreshes only that plan's manifest hash and verifies
the write; its source choices, hash constraints and dependency policy do not change.

## Non-Critical Presentation Degradation

Declare `required: true` for assets indispensable to a functional workflow or an
explicit frozen requirement. Declare `required: false` only for non-critical
presentation. Do not relabel required assets to bypass acceptance. This flag never
overrides a frozen business obligation or proves a required photograph exists.

After bounded external acquisition fails (including 429, DNS, or an unsupported
remote image payload), the host may publish a deterministic neutral local panel
for an explicitly optional pending image. This is not AI artwork or a substitute
web photograph. The model must not invent placeholders or acquisition receipts.
The host preserves the original pending web request and failed attempt evidence;
`demo-asset-fallbacks.json` records the separate
`DETERMINISTIC_PRESENTATION_PLACEHOLDER` origin, request hash, reason and actual
local byte/hash/dimension facts, without a web retrieval receipt. Valid localized
images are retained unchanged. Existing files, completed receipts, integrity
mismatches, unsafe URLs, invalid licenses and malformed metadata cannot use this
fallback. No new source or alternate license is invented.

Optional fallback quality remains `DEGRADED` / `ENVIRONMENT`, while independent
builds, runtime, API, browser and visual checks may execute normally. Static asset
imports can use the actual local placeholder file; frontend image decode and HTTP
hash checks still run. Functional acceptance may still fail honestly. Offline
validation and fresh restore verify both real images and separately declared
placeholder bytes without reacquisition. Safe delivery with findings can proceed;
strict accepted-quality delivery is not manufactured from degraded evidence.
Once placeholder bytes are valid locally, their remote source is not a missing
build/runtime input. A subsequent customer process or local serving defect retains
customer ownership; presentation degradation cannot shield it from repair or Visual QA.

An optional **Stage-2-only** `demo-asset-acquisition.json` binds the SHA-256 of the
exact pending manifest. Its shape is:

```json
{
  "schemaVersion": 1,
  "manifestHash": "<sha256 of pending demo-assets-manifest.json bytes>",
  "assets": [{
    "localPath": "frontend/public/demo-assets/photo.png",
    "buildDependencies": [],
    "expectedContentHash": "<sha256 of approved original image bytes>",
    "alternates": [{
      "sourceUrl": "https://mirror.example.org/same-photo.png",
      "sourceProvider": "Original creator / legitimate mirror",
      "licenseId": "CC0-1.0",
      "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
      "licenseNote": "Verified original attribution and mirror redistribution terms"
    }]
  }]
}
```

There are at most two alternates on distinct hosts, in deterministic preference order.
An alternate cannot bypass an origin's Retry-After through a different URL. Every source
requires the same public HTTPS and supported license/credit policy. Alternatives
require `expectedContentHash`; primary and fallback bytes must both match it.
Do not invent a hash or substitute a semantically different image. Without a
verified mirror/hash, omit alternates. The three-attempt total reserves one attempt
for each remaining mirror instead of multiplying the budget by provider count.

`buildDependencies` explicitly names only existing check consumers: `backendBuild`,
`frontendBuild`, `backendTests`, `frontendTests`. Declare checks that import/copy or
assert those image files at build/test time. Runtime-only public images normally
have no such consumers. Source-specific custom build dependencies cannot be
inferred safely from arbitrary executable build scripts; authors must declare them.
The plan is optional for ordinary single-source runtime imagery. It is not an
acceptance, business, route or workflow language.

Stage 2 retains plan hash, failed/successful attempts, provider URL/credit, HTTP
status, Retry-After, actual delay and final byte hash in its native result. The
completed portable manifest retains the base field contract, explicit acquisition
method, browser proof when applicable, and the actual successful source provenance.
Offline validation/restore never interprets the
acquisition plan or contacts any provider. Shared cross-lineage cache is deferred;
only observable within-call duplicate reuse exists.

## Stage 2 Evidence

After safe canonical source/manifest validation, asset failure no longer blocks
independent backend/frontend builds or tests. Declared asset consumers use the
existing NOT_RUN status with `blockedBy`; backend tests also depend on a successful
backend build. Coupled Compose runtime requires applicable build prerequisites.
Invalid/unsafe request metadata or workspace escape remains a hard boundary stop.
First blocker and other independent results are retained; all required branches
must pass, including required acquired images and local serving when declared.

When an executed build/test process fails while validated external inputs remain
unavailable, its raw FAIL, exit code, stdout and stderr remain unchanged. The shared
build/test/runtime attribution policy records unproven customer causality and routes
the finding as nonrepairable ENVIRONMENT. This is not proof that the input caused
every failure or that customer code is correct. Missing/invalid metadata detected
before execution, known framework boundaries and corrupt completed assets retain
their ownership. Successful independent processes still run and pass. No log-text
heuristic infers file dependencies; declared dependencies remain the scheduling
authority, and applicable failed builds still block coupled runtime startup.

Runtime bindings are technical: normalized Compose build contexts or Dockerfile
locations identify separate backend/frontend services. A single source-built
root-context service may instead package both directories and serve both layers
on one declared TCP port. Shared layers use one owned published endpoint; separate
services retain separate endpoints. Ambiguous discovery is a framework limitation,
not evidence that customer business code should be repaired. Unsupported or
ambiguous bindings fail explicitly. Existing owned-runtime preparation allocates
loopback ports and isolates resources; Stage 2 does not execute arbitrary host
ports from the generated Compose file. Actual root HTTP responses (2xx-4xx) prove
transport reachability only, not business health; redirects are not followed.
5xx/no response fails the probe. Both layer results are retained independently.
Valid localized images and optional local placeholders require a separate HTTP
byte/hash check. Unavailable required images skip that dependent check without
creating another fake customer finding.
Owned cleanup always runs and must succeed; `compose ps` cannot prove HTTP PASS.

Runtime assembly is still attempted when valid external image inputs are pending.
If it fails in that incomplete environment, the raw failed command/probe evidence
remains intact, but customer causality is unproven and startup is environment-blocked,
not eligible for customer repair. This does not claim that the missing input caused
every such failure or that customer code is correct. Complete inputs are needed to
establish customer ownership on revalidation. Successful independent runtime evidence
remains PASS; image acceptance remains incomplete. Invalid pre-assembly configuration,
known framework boundaries, and deleted/corrupted completed assets retain their
existing ownership. Stage 2 and the shared acceptance/restore runtime use this same
attribution rule; no log wording, domain, endpoint or provider allowlist is involved.

## Validation And Portability

Decode, MIME/extension agreement, dimensions, bytes and hash are checked before
localization. Policy/missing-file/payload failures are customer-owned canonical
Stage-2 findings; network/worker/dependency failures are environment-owned.
Files use atomic replacement after batch validation. An interrupted filesystem
commit cannot produce PASS; partial or missing receipts fail closed on validation.
There is no license or AI-origin forensic classifier: declared policy, provenance
and real byte validity are checked, not comprehensive license/security certification.
Undeclared images are a generation-contract violation, not semantically scanned
customer source.

Later validation is offline and never reacquires. The existing owned acceptance
runtime checks actual local HTTP image bytes against recorded hashes. Browser
adapters must observe image loading/intrinsic dimensions; Stage 5 recognizes
reported required images that fail decoding alongside existing network/geometry
evidence. These checks do not replace Stage 4 actions or add beauty scoring.

Stage 7 reuses ordinary source packaging, archive/source hash checks and fresh
restore. It rejects assets in excluded paths, includes native seed source and
provenance, and requires matching local HTTP serving evidence after restore.
The original image website is not used during restore/display. Missing evidence
cannot be replaced by a callback's bare PASS. Existing credential scanning remains
unchanged; use the documented safe demo-only convention, never production secrets.

Tests use deterministic test-only PNG bytes and mocked public transport. A native
Java fixture proves relationships, states, restart/reset, packaging, clean restore
and real Playwright local rendering. It is not a generated customer benchmark or
proof that every future generated seed implementation is correct.
