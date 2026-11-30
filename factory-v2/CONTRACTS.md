# Small Contracts

## Source Checklist

There is no Planner or semantic plan. `factory.checklist.extract_checklist` assigns
`REQ-001`, `REQ-002`, etc. to Markdown numbered requirement items in source order,
including restarted numbers under arbitrary headings. Each flat record has only
`id`, one-based starting `line`, and original `text`: the numbered line plus its
indented continuation lines (trailing whitespace and intervening blank lines are
omitted). `checklist.json` is written outside the customer source.
No generated entities, modules, cross-references or optional/required inference.

Use `1. Text`, `1) Text` or a digit followed by Chinese enumeration comma (U+3001).
Item text can contain Chinese/English, bold/italic, inline code and punctuation.
Up to three leading spaces are accepted for list markers. Indented non-marker
lines continue the preceding item. A list starts at a block boundary or after a
heading; a `1` marker may also interrupt prose, as in Markdown. Headings, ordinary
prose, bullets, version numbers, quotes and code blocks do not create IDs.

Explicit context-only section labels are `Scope`, `Implementation scope`,
`Implementation notes`, `Examples`, and the four Chinese equivalents listed in
`factory/checklist.py:CONTEXT_HEADINGS`. Optional section numbering and heading
emphasis are ignored for this exact-label match. These are documented input
conventions, not inferred role/business categories. A context-only section includes
its subheadings, ending at the next heading of equal or higher rank. Other headings
are not classified. A functional requirement must not be placed in a reserved
context-only section. Numbered lists elsewhere remain required, even if the prose
describes an item as optional. There is no bold-only or loose/tight-list heuristic.

Fenced examples are skipped, including their headings and numbered lines. Unclosed
fences, malformed list markers and items empty after whitespace/emphasis/code-mark
removal fail clearly before provider invocation. No numbered requirements also
fails clearly. This is a small line scanner, not a full Markdown or NLP parser.

Builder/Fixer still receive the COMPLETE original text, including business-flow,
scope and example content excluded from checklist IDs. The checklist protects
against omission of numbered functional work; it does not replace the document.

IDs are stable for the same numbered-item order, not across edits/reordering.
The original document is the specification, not these short locating excerpts.
Coverage tags cannot prove semantic fidelity of prose or assertions; that still
needs human review. The checklist provides a mechanical omission safeguard for
the supported numbered input, not a natural-language completeness proof.

## Builder

Input: original requirements text, deterministic checklist, copied starter, log folder.
Output: edits inside that copied source. Backend remains Maven/Spring Boot, frontend
remains Vue/Vite, and Compose retains its local mysql/backend/frontend topology.
Builder owns domain migrations, relationships, useful seeded records in meaningful
states, pages, routes, API integration, stable hooks and test code. It extends
`smoke/reset.sql` to restore its own known demo baseline.

### Visual-First Builder And Engineering Floor

The copied Starter supplies Vue/Vite/TypeScript, Router, API/session utilities,
route protection, Element Plus controls, Docker and smoke infrastructure, not a
mandatory product design. Requirements are functional authority; optional customer
screenshots are visual authority. --ui-references supplies native image content in
the initial Builder call, using the existing decoded/bounded/hashed image handoff.
No profile selection, template page map or automatic second visual pass is used.

Builder reproduces corresponding pages, adapts fields/workflows to real requirements,
and extends the reference language to uncovered pages, with one navigation system per
role and no duplicate shells/page trees. frontend/screenshot-map.json uses the existing
bounded screenshot mapping contract: page (including role), module, mode, referenceFiles,
browserTest and adaptations; uncoveredPages and unusedReferences document limitations.
The host checks existing modules, known browser test titles and complete image accounting
after normal discovery. This is not semantic visual-fidelity proof or a new UI DSL.

check_ui_floor enforces usable engineering files/dependencies/imports, Element Plus
initialization and deliberately styled native controls. It does not require any
shell, palette, CSS token vocabulary, page geometry or reusable composition.
Build/typecheck and real API/browser acceptance remain independent gates.
Rich coherent demo states, honest media provenance, customer-upload precedence and
no AI images remain required. Reference screenshots are not product assets.
Functional Fixer preserves the screenshot-derived language within its existing
two-round rebuild/reset/acceptance loop. Explicit existing-source screenshot maintenance
remains separate; it cannot run automatically after initial visual generation.

Write tests while implementing each capability, not in a post-generation mapping
phase. Place ordinary Playwright Test files in `frontend/smoke/`:

- `*.api.spec.mjs`: import `test`, `expect`, `api` from `./support.mjs`. Use real
  HTTP and explicit expectations. The `api` helper attaches redacted request and
  complete response evidence, including transport errors, separately from bounded
  human-readable previews.
- `*.browser.spec.mjs`: import `browserTest as test`, `expect`. Use stable
  `data-testid` hooks for actions; verify successful real backend responses and
  visible results. No mocked backend/intercepted successful responses in customer
  smoke tests. Each test gets an isolated browser context, not a new app runtime.

Use globally unique flat test titles with whitespace-separated coverage tags:

```js
test('@REQ-001 create an item', async ({ page }) => {
  // Implement actual UI action -> successful backend request -> visible result.
});
```

Every checklist ID must occur in API or browser test declarations. Unknown IDs
fail. Builder must retag copied starter examples to match the actual checklist.
Every user-visible area still needs browser tests: reads load real data; mutations
perform a real UI change. Generated module/interaction tags and their relational
checker are removed with the plan; there is no new test-type selection policy.
The ID-presence checker validates declarations only. The additional functional floor
below checks scoped execution evidence, independently of title tags. Do not replace
assertions with tautologies or drop difficult requirements. Human review remains necessary.

Discovery uses Playwright `--list`, not a custom browser interpreter. Both suites
must exist. `.only` is forbidden; retries are zero. Missing, skipped, duplicated,
unexpected or unexecuted selected tests cannot yield PASS, even with exit code 0.

Factory owns the acceptance Playwright installation: starter/frontend package and
lock pin 1.63.0, including playwright-core; Chromium revision is 1243. This is also
the existing Factory visual-tool dependency installation, not a second toolchain.
The customer package/lock and node_modules do not choose the acceptance version.
The runner copies the self-contained frontend/smoke tree unchanged into a run-local
execution directory with Factory-owned dependency ancestry. Config/test/helper
imports resolve together. Nested package boundaries, node_modules and symlinks
inside smoke are rejected; external customer-source/dependency imports are outside
this smoke contract. A thin ordinary-config wrapper rejects external testDir and
custom browser executables, channels or remote connections while preserving the
other config settings. No module loader or per-customer package install is added.

The persistent OS browser cache (or explicit absolute operator cache) is reused.
Browser preparation is explicit infrastructure setup, never an automatic customer
download. Version/path/executable checks and a bounded blank headless launch run
before Provider work, and launch readiness is rechecked before browser acceptance.
Readiness/confirmed launch infrastructure errors are ENVIRONMENT_FAILURE, not
customer repair. Unexplained launch failures preserve UNKNOWN and stop safely;
they are not proof of an executed page assertion. Ordinary page/API assertion
failures retain the existing Generic Recoverability Gate and two-round budget.

Tests run serially against one runtime. Avoid dependence on other test side effects;
create/clean their own mutation records where needed. The runner resets the local
demo database before initial, targeted and final batches, not between reads.
No reset HTTP endpoint is exposed. The reset script is outside both image contexts.

Factory reads `smoke/reset.sql` as UTF-8 and imports through the owned MySQL client
with `--default-character-set=utf8mb4`. Server/table defaults do not control the
client's interpretation of piped input. Customer SQL must not transliterate or
escape Unicode to compensate for the client. The provider-free real MySQL gate is
`FACTORY_V2_MYSQL_TEST=1 python3.11 -B -m unittest discover -s tests -p test_mysql_reset.py -v`.
It needs Docker and the local starter `mysql:8.4` image; it uses one isolated database
container for Chinese/ASCII round trips and repeated resets, then owned cleanup.

## Functional Completeness

This is three small mechanisms around ordinary smoke, not a semantic plan: literal
operation extraction, scoped execution receipts, and a runtime endpoint set.
`checklist.json` and its three-field items/IDs remain unchanged. `operations.json`
maps each ID to zero or more CREATE/READ/UPDATE/DELETE/ACTION categories. Zero means
ID-only fallback, not invalid input or permission to omit the original requirement.

The bounded Chinese lexicon is in `factory/operations.py`: explicit create/read/edit/
delete verbs plus a few overt action predicates. `管理` alone never means CRUD.
`审核订单并填写审核意见` yields ACTION + UPDATE. Descriptions take precedence over
noun-like titles. Negated, automatic-system clauses and recognized scope sections
do not yield operations. The operation-only scope headings add `实现边界说明`,
`技术范围`, `约束说明`, `scope constraints` to existing context labels, without
removing/reordering any checklist IDs. State/noun suffixes and ambiguous predicates
are conservatively ignored. This is deliberately incomplete lexical coverage;
arbitrary prose, English operation inference, entity/object semantics and individual
actions within one ACTION category are not proven. Original text is still authoritative.

Builder fills `frontend/smoke/expectations.json` with exactly three string arrays:
`coreWorkflows`, `roles`, `protectedFamilies`. Names use letters/digits/underscore/hyphen.
For example, `{"coreWorkflows":["processing"],"roles":["USER","ADMIN"],"protectedFamilies":["admin"]}`.
List only genuine central workflows, not every CRUD page. Empty arrays are legitimate
when that concept is absent, not a shortcut for a multi-role workflow app. Choosing
the complete set remains Builder responsibility plus human review; no classifier or
additional model checks it. Lists may grow during repair but may not shrink. Existing
test-title preservation still prevents deletion/renaming of negative/role cases.

The existing `api()` helper records actual request/response receipts with a unique ID,
redaction and an explicit-authentication boolean. Import the following helpers from
`./support.mjs`; they attach evidence only after their real assertions pass:

```js
const response = await api(request, info, 'POST', '/api/items', { data: { name: 'demo' } });
expect((await response.json()).name).toBe('demo');
await operation(info, 'REQ-001', 'CREATE', response);
const read = await api(request, info, 'GET', '/api/items');
expect((await read.json()).some(row => row.name === 'demo')).toBe(true);
await operation(info, 'REQ-001', 'READ', read);
await happyPath(info, 'processing', [response, read]);
await rejected(info, 'processing', await api(request, info, 'POST', '/api/items', {
  data: { name: 'demo' }
}), 409); // Only if duplicate names are actually forbidden by this application.
```

Every extracted pair requires API `operation` evidence in an executed PASS test
tagged with that same ID. CREATE requires POST, READ GET, UPDATE PUT/PATCH, DELETE
DELETE, ACTION POST/PUT/PATCH/DELETE. Each declaration references a real successful
2xx `api()` response in that test, to an inventoried endpoint in this owned runtime.
Multiple operations/tests/IDs are fine; unrelated setup calls are not meaningful proof.
Nonstandard POST-as-delete/update is intentionally not inferred; use standard verbs
for those operations. Read back actual created/changed/deleted records in test code.
Method compatibility is structural, not semantic endpoint-to-requirement verification.

Each declared workflow needs `happyPath` (at least two distinct successful real HTTP
responses) and `rejected` (actual expected 400/401/403/404/409/422/423) evidence. Check
important preconditions/ownership/duplicates and unchanged state on rejection. Do not
force illegal rejection when requirements permit an operation, or demand exhaustive
state transitions. Safe idempotent repeats may be tested normally rather than falsely
labeled rejection. For each protected family, `roleDenied(info, family, role, response)`
requires actual 403 and explicit inappropriate-role Authorization headers passed to
`api()`, not unauthenticated 401. Keep identity/readback assertions in ordinary code.

Browser tests use `roleNavigation(page, info, role, visibleHooks, hiddenHooks)` per
declared role; visible must be nonempty. Shared pages can appear for both, and the
hidden list can be empty only when no exclusive navigation exists. Every non-READ
operation requires `uiAction(page, info, req, op, hook)`: exactly one visible, enabled
button/link/button-role control, not a heading. Open/check the actual form/confirmation
in ordinary test code. `uiMutation(page, info, req, op, hook, method, concretePath)`
clicks the control, waits for its matching real backend response and asserts success.
At least one extracted mutation pair needs this actual browser/backend mutation;
Builder must choose representative important workflows/admin mutations, not claim
that this minimum proves every UI operation. Assert visible result/readback afterward.
Test central state-dependent action availability in ordinary Playwright assertions.
The browser need not duplicate complete API CRUD. Missing controls cannot be covered
by tags or page headings, even if one test claims many IDs.

`EndpointInventory.java` exports actual Spring MVC method/path mappings before server
readiness when the host enables `FACTORY_ENDPOINT_INVENTORY`. Default is disabled.
There is no public inventory or reset endpoint. The host reads the private JSON once
per initial build/rebuild via owned Compose exec, never once per endpoint/test.
No new dependency/OpenAPI agent is needed. The filter excludes HEAD/OPTIONS, `/error`,
`/swagger-ui.html`, `/v3/api-docs.yaml`, and exact/descendant paths of `/actuator`,
`/v3/api-docs`, `/swagger-ui`, `/swagger-resources`, `/webjars`. All other MVC routes,
including authentication and non-`/api` business routes, are included. Static resources
and frontend routes are not MVC handler methods. Use literal route segments and
whole-segment `{name}` parameters; wildcard/regex/mixed-variable routes fail visibly.
HTTP method matters; query strings do not. More-specific literal routes win; ambiguous
matches, missing/malformed/empty inventories are tooling failures, never empty-set PASS.
Keep the fixed root servlet path of the starter; custom servlet prefixes are unsupported.

Endpoint execution is a separate set: every inventoried business identity must have a
real 2xx API-smoke request from a passing executed test. A route string, 403-only call,
mock response, browser traffic, or declaration alone is insufficient. Use disposable
records for mutations/deletes. `completeness.json` records exact missing sets and bad
evidence, with independent operation/endpoint totals, not a quality score.
Only this build's completed selected/remaining batch is considered; final full smoke
starts with empty evidence after reset. Evidence is never imported from old runs.

Concrete missing operations/endpoints/UI actions/critical/role evidence enter the
existing Fixer loop, selecting both suites for revalidation on the same owned runtime.
Assertion failures remain ordinary failures. Environment/tooling/inventory failures
do not consume repair budget. At most two Fixer rounds; final smoke remains terminal.
No per-endpoint Docker recreation, new provider role/call, graph or state engine exists.
Customer test code and helpers are trusted local code, not adversarial attestations:
these checks prevent obvious omission, not forged attachments or incorrect semantics.

## Fixer

### Bounded Authorization And Invariant Evidence

Roles are independent unless requirements explicitly define inheritance. Builder
writes a compact `docs/AUTHORIZATION.md` matrix with source IDs, explicit allow/deny,
unspecified permissions, ownership, prerequisites and conservative assumptions.
No host role classifier fabricates this matrix from absent role mentions.

Optional `frontend/smoke/safety-checks.json` declares at most 12 representative checks:

```json
{"checks":[{"id":"separation","requirement":"REQ-001","kind":"AUTHORIZATION",
"operation":"ACTION","role":"REVIEWER","decision":"DENY","required":true,
"rule":"The cited requirement reserves this personal action for a different role."}]}
```

Kinds: AUTHORIZATION/INVARIANT; operations: CREATE/UPDATE/DELETE/ACTION; decisions:
ALLOW/DENY/UNSPECIFIED/NOT_APPLICABLE. Role is the exact server-reported role, or an
empty string for an anonymous request. `rule` cites observable behavior or explicitly
records its assumption/uncertainty. Do not infer role inheritance or universal denial.
NOT_APPLICABLE needs a substantive rule/reason and cannot be required. Missing/empty
metadata remains NOT VERIFIED for legacy customers, not permission-completeness PASS.
Declared required checks lacking executable evidence block acceptance. Declarations
may be added during repair, but existing rows cannot disappear/change/weaken.

Ordinary API tests import `safetyCheck` from `./safety.mjs`. Pass real api() response
objects: before/attempt/after, actual identity GET, identityPath (DTO wrapper keys),
rolesKey, stateKeys (1-16 durable DTO keys), optional statePath (DTO wrapper keys),
expectedStatus. Wrapper paths are at most four ordinary JSON keys, not a business
rule language; e.g. statePath: ['data'] selects fields inside an ApiResponse wrapper.
Identity must precede the mutation, have the declared role as a member of a real
server-returned array, and share the mutation's explicit Authorization fingerprint.
No raw credentials are stored. The helper attaches evidence before asserting, so
genuine failures preserve receipts for Fixer. Use real login/session tokens, not a
role-name header accepted by a mock server in customer tests.

Readbacks must bracket the attempt in the same test, observe the same resource and
read-session, use successful inventoried owned-runtime GETs, and select real JSON
fields. A denied mutation needs the expected client-error code and identical selected
durable state before/after. Authorization denial requires 403/404 for an authenticated
role (404 may conceal protected resources), or 401/403 for anonymous access; a generic
400 is not authorization proof. Explicit ALLOW needs a successful compatible mutation.
Assert resulting business values, ownership differences, restricted identity and state
preconditions in ordinary tests; host field equality is not semantic rule inference.

INVARIANT also supplies initial/trigger response objects: a successful state-changing
trigger follows the initial read and precedes before/attempt/after. Selected readback
must change from initial to before, proving an observable downstream state effect.
Test exact allow/deny prerequisites yourself. Concurrent contenders use ordinary
Promise.all/transaction tests and meaningful winner/state assertions; this receipt
comparison alone is NOT concurrency or database-lock correctness proof.

New receipts use an independent `safety` attachment, not an unknown legacy `functional`
event. The unchanged Floor parser and missing sets therefore remain intact.
The unchanged Functional Floor result includes additive `safety` accounting with
PASS/FAIL/NOT VERIFIED/NOT APPLICABLE, requirement/role/request/status/state/failure
details. Its ok is conjoined with required safety outcomes, never relaxed. Missing
required evidence is NOT VERIFIED and blocks; executed assertion/receipt failures are
FAIL. Malformed metadata/evidence fails closed. Unspecified optional rules stay visibly
NOT VERIFIED; they never count as verified checks. Normal Fixer receives completeness
and API attachment evidence via its existing two-round rebuild/reset loop. No new role,
planning stage, rule interpreter or model call. No automatic retrofit of historical
customers. Current helper supports explicit Authorization credentials and bounded JSON
readbacks; cookie-only identity and oversized/non-JSON state require truthful unsupported
handling, not a fabricated PASS. Helpers/customer assertions remain trusted local code.

Build routing is procedural: completed customer-controlled commands with usable
current receipts can enter the same Fixer as smoke/startup failures without an
exception-type whitelist. Maven Surefire failures AND errors qualify with fresh,
valid executed-test XML evidence. Cause can remain UNKNOWN while repair is eligible.
Missing/stale/malformed reports, tool crashes, timeouts and confirmed infrastructure
failures still stop; a nonzero exit alone is not sufficient. Full command
receipts remain on disk; Fixer receives the command, working directory, receipt
path and a bounded diagnostic slice, not the whole build log.

Starter regression tests must permit added customer endpoints while retaining
the baseline identity-route and complete snapshot assertions. Corrections to an
obsolete fixed-count test must not remove endpoint inventory or execution coverage.

`fix(source, checklist, requirements, failures, evidence)` writes source edits. Failures
contain test titles, messages and attachment paths, or concrete compiler/startup
errors with log paths; full command/test/runtime reports are
in the surrounding run directory. `repair-N/failures.json` records the input.
Preserve required capabilities and test expectations; do not weaken tests to pass.
At most two invocations. The runner rebuilds Maven/frontend and the same Compose
project, resets its demo baseline and reruns the CURRENT failed test titles. If
those pass, it executes the remaining tests not selected in that batch, including
newly added tests. A different failure discovered there can use the next round.
If a target still fails, it does not run the remaining batch yet. Build/start repair
already selects both complete suites and needs no duplicate remaining batch.
Before success, it resets and executes every discovered API/browser test once again.
That final full smoke runs once and never reenters repair, even with unused budget.
Two actual Fixer invocations exhaust the budget; provider transport retries inside
one invocation and test/runtime retries are not additional customer repair rounds.
After each repair and before the final smoke, tests are rediscovered. Coverage
must still hold and all previously discovered titles must remain in their original
API/browser suite. Newly added tests join the final full smoke. Renaming a test is
not supported during automated repair. Assertion semantics still need human review.

Each invocation gets current failed summaries, requirement IDs and assertions,
attachment paths and available JSON HTTP/browser diagnostics. Inline attachments
are saved in `repair-N/attachments/`; screenshot bytes are not serialized into the
text prompt. The original full failure receipt stays unchanged. Current bounded
runtime logs are captured before smoke repair; a Docker error collecting them
fails before invoking Fixer. There is no automatic historical evidence import.

Source-located Java/TypeScript compiler errors and an exited backend with an
explicit Hibernate schema-validation error while MySQL is healthy can enter this
same bounded loop. Runtime evidence includes container states, exit codes, service
logs and HTTP probe results. After build/start repair, run both full suites, then
the usual reset and final full smoke. These repairs share the two-round budget
with smoke repairs, not an extra budget.

Tool startup/timeouts/missing JSON reports, dependency download failures, unhealthy
MySQL, OOM and unproven startup errors fail visibly without Fixer. A timeout alone
is never customer-code evidence. The readiness timeout remains 90 seconds per
service; an observed stopped service fails earlier. No owner ontology or repair
authorization graph exists. Other build/start failure families remain fail-closed.

For npm dependency preparation, a non-timeout exit 1 with a recognized npm
manifest/lock diagnostic AND a locally proven missing/invalid/mismatched manifest
or lock enters the existing SourceFailure/Fixer loop (shared maximum two rounds).
Environment evidence takes precedence; unknown npm failures with trustworthy
completed-command evidence may use the existing Fixer while retaining UNKNOWN.
Exact npm receipts are retained. Before first discovery, dependency repairs must
preserve the copied smoke/acceptance sources byte-for-byte.
Only after a dependency Fixer round, the host may resolve a still-defective lock
for registry-only declarations in an isolated temporary context using npm
--package-lock-only --ignore-scripts, empty npmrc files, the official registry and
a 120-second timeout. Customer npmrc, scripts, workspaces, overrides and local/git/URL
dependency declarations are not passed to this resolver. No unconditional install
fallback exists. The manifest is not modified; npm must produce a matching lock.
Final installation still uses npm ci, followed by discovery, integrity checks,
builds and required acceptance. Confirmed registry/infrastructure failures never
become customer repair retries. Existing normal npm ci lifecycle behavior is unchanged.

The centralized recovery gate also requires an intact owned copied workspace,
source integrity and remaining shared repair budget. It records executionTrust,
repairMode, known/unknown category, invocation round, repair and revalidation result.
The Fixer receives current command/test evidence and remaining-budget/history
context; it never assigns final acceptance. Final full smoke still cannot reenter
repair. There is no extra diagnostic agent, round or retry budget.
Current Provider has no supported restricted read-only diagnostic invocation.
Incomplete evidence therefore receives deterministic bounded read-only inspection
of owned artifacts, then an explicit diagnostic-unavailable stop, not unrestricted
repair or a prompt-only "read-only" call. The artifact reader uses O_RDONLY and
no-follow component traversal, refuses symlinks/special files/out-of-scope paths,
and bounds JSON/XML inspection to 8 MiB per file. No Provider diagnosis is invoked
or silently charged; no separate budget can be used to obtain a third invocation.

Static `relational.domain-storage` and `relational.relationships` NOT VERIFIED
checks are non-blocking evidence limitations unless explicitly marked blocking or
the architecture report is not ok. They retain INSUFFICIENT_EVIDENCE, never PASS,
and consume no Fixer round by themselves. Safe downstream builds, owned MySQL
runtime, API/browser, Functional Floor and security acceptance still run normally.
Unresolved architecture evidence yields overall PARTIAL only when required
functional/security gates pass. Concrete architecture FAIL retains its existing
mandatory failure/repair path; other mandatory NOT VERIFIED gaps still stop.

## Explicit Source Input

`run(requirements_path, output, existing_source=path, fixer=...)` copies an explicitly
supplied source instead of copying the starter and invoking Builder. The CLI option
is `--existing-source`. Output must be fresh and outside the input source. The same
copy helper excludes dependencies/build artifacts and rejects source symlinks.
Copied source must have the existing V2 infrastructure anchors. Source and original
requirements must be chosen by the operator; no run lookup or compatibility check.

Requirements/checklist, dependency installation, discovery, coverage, builds and
runtime all run again. Historical receipts/results are not read. Fixer can edit
only the new copy. All existing two-round, test-integrity and final-smoke rules
apply unchanged. Existing-source runs have no Builder receipt/directory and zero
`builderSeconds`; old generation costs are not counted as new provider usage.

Both modes check Docker/node/npm/java/mvn executable presence plus bounded Docker
daemon and Compose availability before build or model work. The CLI also resolves
Codex before entering either codex-enabled path. No provider invocation occurs in
these checks. Tool-version compatibility, authentication/model availability,
network downloads and future runtime stability are not certified by preflight.
The pinned Factory Playwright/browser installation and a bounded blank launch
are checked; this does not certify customer UI behavior or later host health.

## Result And Costs

`result.json` has status, duration, provider receipts, build outcomes, API/browser
summaries, repairRounds, runtimeStarts, source output and timings. It may include
coverage, error and cleanupError. Schema: `schemas/result.schema.json`.

Timing fields: checklistSeconds, builderSeconds, buildSeconds, runtimeStartupSeconds,
apiSmokeSeconds, browserSmokeSeconds, repairSeconds, finalSmokeSeconds, totalSeconds.
API/browser totals include targeted and final runs; finalSmokeSeconds is an
overlapping envelope, not another additive cost. Build time includes dependency
installation. Total also includes preflight, discovery, copying, resets and cleanup.

Real agents may expose `usage`: a list of factual call/model/input/output token
receipts. The runner concatenates these without inventing missing counts. There
are no provider invocations in ordinary fixtures; fixture reports have `provider: []`.
Codex agents expose per-role attempt receipts, including failed attempts. Missing
token usage is null, not an invented zero. Provider PASS means invocation completed,
not customer acceptance. Checklist extraction is deterministic and invokes no model.

`AssetLocalizer.localize(url, destination)` is only a future boundary for a
validated local asset and its basic source metadata. No acquisition implementation
or asset proof system is installed.
# Acceptance Fixture Credentials

Treat authenticating with an existing seeded password separately from setting a
new password. Credential-changing browser tests must use a dedicated disposable
identity with policy-compliant new credentials, not mutate shared demo accounts
or restore a legacy short seed through a stricter password-change endpoint.
The starter's smoke/identity-fixture.mjs demonstrates the fixed identity API
convention: retire the new account in finally and verify rejection. Cleanup errors
must fail explicitly, preserving any original failure; never relax security or
silently proceed with corrupted shared credentials. If account deletion is not
supported, report disabled retained records until the normal owned-runtime reset.

The starter security contract is 8-72 characters for newly set passwords. Its
fixture generates strong credentials within that range; an explicit compatible
`passwordPolicy: {minLength, maxLength}` may narrow it. A conflicting customer
contract must be adapted explicitly, never silently overwritten. Seeded short
demo credentials remain login-only. `preparePasswordChange` requires a caller's
observable form-initialization readiness callback before filling and checking
values; it does not infer customer routes, selectors or account APIs.

## Complete Acceptance Evidence

HTTP attachments retain complete redacted JSON bodies and actual content type.
`bodyPreview` is limited to 3000 characters and is never parsed for a verdict.
Non-JSON responses remain text evidence and cannot prove JSON state readback.
HTTP envelopes above 8 KiB use Playwright-owned attachment files. Native smoke
normalization reads complete inline or confined regular files without following
symlinks; HTTP, functional and safety attachments share an explicit 8 MiB parsing
limit. Missing, invalid or oversized evidence fails closed as INSUFFICIENT_EVIDENCE,
not customer repair. Oversized HTTP files remain retained for inspection.
Normalized attachments preserve file references and complete base64 payloads for
existing machine readers. Full test errors have separate 1600-character previews.
Provider completion is still evaluated from complete CLI events. Redacted raw
stdout JSONL/stderr files are now complete; only receipt excerpts remain bounded
to 4000 characters. Receipt file references and preview-truncation flags distinguish
display limits from machine evidence. Strict completion and retry rules are unchanged.

