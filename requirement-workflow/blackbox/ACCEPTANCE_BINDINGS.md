# Deterministic Acceptance Bindings V1

New adapter authoring targets one `bindings.cjs` module. Use the fixed
`adapter_runtime.freeze_bindings(module, frozen_plan, output, context)` handoff,
then existing Stage 3/4/5 executors and `RealAcceptanceRevalidator`. The host
runtime is supplied explicitly via `ExecutionContext.from_runtime(runtime)`.
Receipts live outside the module directory; the handoff refuses existing
manifests. It rejects foreign obligation IDs without editing the plan, records
missing callbacks per capability, runs host selector checks, records hashes and
writes the four stage manifests. A freeze PASS certifies the immutable handoff,
not readiness or acceptance. Readiness results retain their own status/findings.
No model invocation or generation policy is introduced by this module.

The old command manifest mode remains for retained, semantically valid fixtures
and historical evidence. It is not the authoring target. Do not generate new
HTTP/session helpers, browser launchers, serializers, native-validator bridges,
Docker-discovery scripts or browser-dependent authoring harnesses.

## Technical Mapping Authority

Frozen acceptance defines business outcomes, not invented endpoints. Use the
customer interface manifest's hashed source/document references for actual HTTP
methods, paths, request field names and response shapes. An inventory reference
is not itself a parsed OpenAPI contract. Do not infer a new route to expose a
README, asset file, database reset or other host-only evidence.

Do not invent a universal HTTP status-code whitelist. Inspect the customer's
response/error implementation, including validation handlers, before writing
status or error-shape assertions. A valid input rejection may use 400, 409 or
422 depending on that implementation; a conventional preference is not a frozen
business requirement. Record the source reference for shared response helpers
and review each helper against every response family it handles before freeze.
An explicit status requirement in the frozen plan remains authoritative.
Otherwise, map the source-defined transport while asserting the frozen business
outcome: the intended validation error, unchanged records/history, or the
specified successful result. Do not accept every 4xx: unrelated authentication,
missing-route, rate-limit or server errors cannot prove input validation.
Missing technical mapping evidence stays unavailable; it is not a customer
counterexample. Never change customer code to match an invented protocol expectation.
This source review is part of authoring, not permission to revise a frozen oracle
after observing a failure or to copy a customer business defect into its expected result.

Authorization is a separate proof kind, not any non-2xx response. Use `authorize`
for an identified principal/target/action permission decision with asserted
disclosure and, for mutating denial, correlated unchanged before/after reads.
401/403 and independently witnessed concealed 404 follow the existing contract;
400/409 input/state rejections use `action(..., {rejection:true, ...})` and
preservation, never authorization DENY. They cannot satisfy an authorization
obligation without independent permission evidence.

An actor object `{quantifier:"EACH", members:[...], display?:"..."}` requires
independent valid authorization claims for every exact member. Unauthorized-action
requirements need DENY proof for every member; one role cannot stand in for another.
Display and member order are not identities. Legacy scalar actors remain exact
opaque identities: never split them, fuzzy-match them, or rewrite a frozen plan.
If a legacy composite label cannot be represented by the frozen proof contract,
retain the proof gap and request an authorized semantic handoff, not a passing alias.

An incomplete host HTTP exchange (including login, timeout, connection loss or
body-read failure) is unavailable transport evidence, not a demonstrated customer
counterexample. The host records it as non-repairable ENVIRONMENT uncertainty;
this does not assert that the environment rather than the server caused it.
No success is inferred from response headers alone and no uncertain action is
automatically replayed. Independent cases can continue on their owned clean
baselines. Completed response assertions still govern business correctness, and
an already observed counterexample is never erased by a later transport problem.

Host validation callbacks must exercise the technical mappings and controls used
by the binding, not only login and navigation. For controls not covered by hooks,
validate the exact locator in its real served state. A visually printed label is
not necessarily the complete exact Playwright label: wrapping labels can include
descendant option text. Use an existing source-backed unique locator with an
independent control witness when needed, never silently loosen exact matching.
Hook-covered workflows must still use the unchanged frozen hook contract.

Keep `validate` limited to navigation, authenticated context and technical control
witnesses. Do not replay the full business acceptance suite before freeze. A
customer or adapter defect observed here is a canonical HOST_READINESS finding, not a second
acceptance score. It is carried with the frozen manifest and can be resolved only
by re-executing that same readiness callback on the current source.

Use the declared evidence contract below for host observations. A successful
technical witness does not prove business acceptance, and unavailable evidence
must not become PASS or a customer source repair request. Do not move requirements
between modalities or replace their assertions while authoring bindings.

## Declared Runtime Evidence

Export optional `evidence: {capabilities, consumers}` metadata in the frozen module.
Each capability has a stable key, `producer`, `semantic`, technical parameters,
and `after` action keys where applicable. Consumers map obligation IDs to named
needs: `{semantic, anyOf: [capabilityKeys], required: true}`. Named visual/validation
callbacks use their declared callback name, without viewport suffixes. Alternatives must
declare the same evidence semantics and be genuinely equivalent under the frozen
obligation. They are not discovered by trying routes or guessing labels.

Call `await ctx.evidence.require(needName)` only when the observation is needed.
The immutable handle contains runtime identity, capability, value and provenance.
The host selects an available declared alternative; missing action dependencies
prevent producer execution. A completed action is never replayed. Required
absence stays BLOCKED with `BLOCKED_EVIDENCE_CAPABILITY` detail and primary/cascade
identity, using existing non-repairable adapter ownership. Optional absence returns
null, not evidence or a passing assertion. Assert business truth against the value.

Host producers:

| Producer | Technical declaration | Availability and validation |
| --- | --- | --- |
| DOCUMENT | customer-local `path`, optional source `sha256` | Bounded documentation read, no symlink/escape/hidden file; observed hash is provenance |
| ASSETS | none | Existing read-only localized/served-asset validator and current owned frontend URL; pending acquisition is unavailable with ENVIRONMENT ownership, while NOT_PRESENT and actual integrity failures are preserved |
| LIFECYCLE | `operation`: bootstrap, restart, replaceRuntime, resetCommand, or reset | Completed receipt from the same runtime instance, frozen binding and plan; reset includes clean-state verification only after that boundary passes |
| ACTION_RESPONSE | `action`, `after: [action]`, JSON `pointer` | Reads only a completed action response; absent field permits a declared equivalent alternative |
| HTTP_OBSERVATION | existing `request` mapping; optional `locationFromAction` and matching `after` | Real independent HTTP observation; Location follow-up must remain on the owned backend |
| BROWSER_MEASUREMENT | `viewport`: desktop, medium, or mobile | Requires prior real served navigation; changes real viewport and collects existing measurements/screenshots, not a substitute Stage 5 verdict |
| DOM_VALUE | existing stable input/select/textarea `binding` (hook, testId, or unique technical CSS) | Existing target lookup and hook guard; visible label aliases are not evidence identity |

When initial bootstrap evidence is required by a selected consumer, the host runs the frozen `bootstrap`
callback at the initial owned acceptance boundary, before business cases. Unused or
optional declarations do not force this producer. Initial evidence cannot declare
a dependency on later business actions. The callback must
perform real read-only API observations and assertions; authentication uses the
existing role mappings. It cannot create business fixtures, navigate a browser,
or restart the runtime to manufacture a baseline. It is never run late to backfill a
missing baseline. A new context wrapping an already-used runtime cannot reset this
boundary. Missing bootstrap callback or receipt remains unavailable. Ordinary
restart, reset, initial bootstrap, and fresh redeployment are distinct observations;
do not declare them equivalent unless the frozen requirement actually permits it.

`ctx.replaceRuntime()` is a destructive, run-owned lifecycle boundary. It cleans
up only the current owned project and starts the same source with a new project,
new owned volumes, and authoritative resolved URLs. Request the declared
`LIFECYCLE/replaceRuntime` receipt, then `LIFECYCLE/bootstrap` to observe the new
deployment using the same frozen read-only bootstrap callback. A failed startup
or missing callback is not initial-state proof. Request bootstrap before later
business actions or browser navigation; it is never repaired by backfilling.

Every handle carries `evidenceScopeId`. The owner rotates this scope before
start/restart/cleanup/replacement, even if the operation fails. Access to retained
old handles (including nested objects) is rejected; require the capability again
to obtain current-instance evidence. Completed receipts may be reused only in
the same scope and binding/plan identity. Restart does not reopen the initial
bootstrap boundary. Sessions, page contexts, action responses and dependencies
are invalidated at scope changes; new observations use the owner's current URLs.
Serialized receipts are historical observations, not reusable current handles.
There is no auto-retry of deployment or business actions during resolution.

Capability handles supplement native Stage 3/4/5 evidence requirements, not replace
them. Browser functional acceptance still needs real workflows/readbacks, and
Visual QA still runs its existing objective evaluator. Source-document observation
does not invent an HTTP endpoint. Missing asset declarations do not prove that a
required image exists or that every undeclared file is licensed.

Require the declared ASSETS capability before assertions about localized image
bytes, provenance or browser decoding. Pending acquisition is a producer dependency,
not a failed customer assertion. The host keeps that unavailable owner in primary
and cascade receipts. Required images remain unverified, never PASS. Native Visual QA
correlates image/console failures only to exact URLs of validated pending manifest
entries; unrelated image paths, application errors and geometry defects keep their
own customer findings. A blocked visual callback does not discard other captured
pages or executed assertion failures.

Navigation is not application readiness. `goto` completes browser navigation;
an application may still be fetching its initial state or rendering a transition.
`text` and BROWSER_MEASUREMENT are current observations, not implicit waits for
the intended business state. Before checking settled content, negative absence,
or image decoding, establish the intended state using its actual declared hook
or explicit control and `expectText` (bounded exact-text wait). For a compound
predicate, bounded read-only polling of that same observation is valid. Never
repeat a click, submission or business mutation to wait for its result. Do not
use a global network-idle requirement: pending background traffic or an intentional
loading-state observation must remain observable. Do not treat initial loading
content as proof that a settled feature, disclosure, or image is absent.
Source copy may identify the intended screen; it does not create a new required
disclaimer or exact wording absent from the frozen plan. Preserve the distinction
between a binding precondition and the requirement's business predicate.

For data-backed compound text use `expectText(binding, expectedSubstring,
{match:'contains', timeoutMs:5000})` before dependent immediate observations.
Default match remains exact. The host polls only the same declared target within
its bounded timeout, records the settled observation, and fails if it never
matches. Never change an intentionally observed loading state into a wait.

Use `precondition(async ctx => { ... })` for collector/context prerequisites, not
product assertions. Preconditions require new observations and assertions, and
cannot establish business, persistence, negative, or authorization acceptance.
A failed precondition is non-repairable adapter uncertainty, never product PASS.
Do not wrap a required product assertion to downgrade its failure. An earlier
product counterexample remains FAIL even if a later precondition is unavailable.
The context-verification callback of `hookContext` is a precondition by definition.
Authenticate and correlate the view through the existing same-session API/UI
authorization capabilities or source-backed visible identity evidence. A visible
role label at every viewport is not a collection prerequisite unless frozen truth
actually requires it. Keep real frozen visual requirements as product assertions.

## Customer Bindings

New generations receive the framework's `acceptanceHooks` contract in their
generation prompt/manifest. `freeze_bindings` imports customer-root
`acceptance-hooks.json` and validates its contract hash, derived IDs, primary
coverage, actor identity and unique implementation declarations. It copies this
metadata into the existing stage manifests and binds it to the host-validation
receipt. Do not independently name hooks or infer selectors from the DOM.
Use `adapter_runtime.binding_authoring_prompt(frozen_plan, customer_workspace)`
as the binding author's input; it includes this SDK contract, the frozen plan and
the validated generation declarations. Stage 2 checks malformed/missing generation
declarations through its existing customer finding/repair handoff before authoring.

For hook-covered workflows use `ctx.hook(obligationId, kind='action', key='primary',
recordKey?)`, then the existing click/fill/text/expectText/validateControl methods.
Supporting keys come from the generation declaration, not model guesses. Repeated
rows take a real runtime business key obtained by ordinary API/UI readback. Do not
use list indices. Different hooks can express ordered form/modal workflows; portal
placement and responsive component hierarchy do not affect their identity.

First call `ctx.hookContext(id, async ctx => { ... })`: navigate/login using the
customer binding and assert fresh observed actor identity through a hooked UI
observable or ordinary API readback. The host requires navigation, fresh readback
and an assertion; customer-specific identity meaning remains in the frozen callback.
The hook declaration also constrains the actual served pathname. Do not use a
constant assertion in place of observed authentication/authorization. Context
verification does not replace any frozen authorization acceptance obligation.

Within `hookContext` only, login/setup controls without any declared business hook
may use source-backed locators with an independent `control` witness that resolves
to the same unique DOM element. This is not permission to exercise a business hook
through CSS/text: hooked elements and their ancestors/descendants remain protected
even during setup. Outside setup, covered interactive actions still require hooks.
Host validation must witness these setup mappings as well as the business hooks.

Host validation must attempt every declared hook on the real served UI; a genuine
customer failure may interrupt a workflow and is retained for Stage 4/repair, never
converted to an assertion PASS. Without such a failure, omitted witnesses block.
Missing, duplicate, hidden or inaccessible interactive hooks are CUSTOMER findings;
wrong/undeclared binding hooks or bypass selectors are ACCEPTANCE_BINDING blockers.
Pre-freeze `validateControl` on a declared observable witnesses its unique DOM
identity; a present conditional message need not be visible before its trigger.
An observable absent in the current readiness state is an incomplete binding
witness, not a demonstrated customer failure. Trigger that state to witness it.
This never proves the message's business outcome: real Stage 4 text/assertion
operations still require the triggered observable to be visible and correct.
Transient detachment during rerender consumes the same bounded exact-hook wait;
duplicates are rejected immediately and actions are never replayed. Persistent
exact DOM identity versus locator disagreement is FRAMEWORK. There is no text/CSS
fallback when a hook is required. No generated synthetic HTML selector-discovery
witness is needed or permitted for covered identity; preserve host readiness tests.
Stage 4 still executes ordered business workflows, assertions and evidence capture.

Non-hook-covered observations retain role/name, explicit label, then deterministic
customer-specific selection where suitable. No nth-child, volatile CSS/deep paths
or component-generated IDs as primary selection. Visible copy and accessible names
remain important for users, but are not hook identity. Pure visual geometry stays
with Stage 5; hook assignment does not change obligations or their denominator.
Read-only screen context, such as an unhooked heading or surrounding explanatory
text, remains observable inside a hook-covered action case. It is not a substitute
for a declared observable hook. Covered actions/fields still require exact hooks;
reading or witnessing the primary hook does not execute the required action.
Automatic roots cover positive typed browser ACTION obligations. Negative absence,
aggregate/PROPERTY, API-only and VISUAL facts are not forced into action selectors.
Their existing deterministic observations remain available. Exact primary roots and
the child/row derivation are assigned before generation; concrete supporting field
keys and page coordinates are declared once by generation, then imported verbatim.

The module exports ordinary JavaScript callbacks: `backend` and `browser` map
existing frozen obligation IDs to functions. `roles` maps actor names to login
functions; these receive an HTTP request capability and return optional auth
headers. Endpoint/payload/response mapping and login meaning stay here.
`reset` and `cleanState` describe the customer's reset and its observable
baseline. Optional `bootstrap` uses the same HTTP/readback runtime. `visual`
and `validate` map customer-chosen page names to navigation/check callbacks.
These are ordinary source functions, not a route, selector, navigation or login
workflow DSL, and do not create a second business acceptance IR.

Each callback gets the framework SDK:

- `http(request)` performs a real request with case-local actor authentication.
- `logout(actor, request)` removes the active session; `afterLogout` deliberately
  tests the revoked credential only for negative logout assertions. Authorized
  requests reacquire authentication; `observe` always uses a fresh observer.
- `observe(request, assertion)` executes and records readback, including empty
  values. The assertion must actually execute. No native envelope is authored.
  For a typed negative PROPERTY, assert the absent fields or excluded capability
  against the actual successful read response. A correlated authorized ALLOW read
  can establish the same predicate while retaining principal/target proof. Do not
  invent a rejected action or mutation to prove a read-only property. Error pages,
  identity-only assertions and unasserted reads never prove absence. This does not
  prove UNAUTHORIZED_ACTION or other rejected-action obligations.
- `action(key, request, {expect, readback, sideEffects})` executes once per key,
  then declared readback and side effects in order. Each observation supplies
  `request` and `expect`. Duplicate keys block before replay. No business
  transition graph is inferred; setup and the next action remain ordinary code.
  Assert declared transaction effects through `sideEffects`; unrelated successful
  readbacks alone do not establish their business meaning.
- For a non-authorization rejection, set `rejection: true` on `action` and assert
  the target response in `expect`. An unrelated error, a server 500, or a mere
  negative marker never proves rejection. Authorization denials use the explicit
  principal/target path below, not this option.
- `preserve(readers, operation)` observes each reader before and after one real
  operation and asserts equality. A reader is a request or `{request, project}`;
  `project(response)` selects the frozen invariant fields, not a new expectation.
  Use it around `restart`/`replaceRuntime` or an action for unchanged-state and
  restart/no-duplication predicates. No rejection-shaped response is required.
- `check` / `equal` assert against observed customer behavior. Violations FAIL.
- `goto`, `reload`, `click`, `fill`, `select`, `text`, `expectText` and `capture`
  use the host Playwright context. No raw browser/page/session handles escape.
- `observeUI(kind, callback)` associates new UI observations and assertions with
  readback or negative evidence. The legacy `authorization` label may still be
  recorded, but is not principal/target proof and cannot satisfy AUTHORIZATION.
- `restart('backend'|'frontend')` delegates to the actual runtime owner and
  refreshes authoritative URLs. `runtime` is a read-only snapshot, not discovery.
- `resetCommand(argv)` is available only during reset. The framework runs the
  application-specific native command in the validation workspace and supplies
  identity, URLs and owned Compose file. It invalidates prior lifecycle evidence,
  then verifies owned containers, refreshes URLs and waits for technical readiness
  before returning. The native command executes once; readiness does not replay it
  or replace the separate business clean-state assertion. A nonzero native command
  preserves customer failure ownership; unavailable post-reset transport alone
  does not prove a customer defect.

Selectors use one explicit Playwright strategy: `text`, `label`, `role` plus
`name`, `testId`, or `css`. Names are exact, no fuzzy matching. Only explicitly
declared `fallback` selectors may be used to execute a control. An independent
exact `control` witness classifies a missing primary selector: visible witness
means wrong binding/ADAPTER BLOCKED; absent required witness means CUSTOMER FAIL.
Without a witness, a missing selector is conservatively ADAPTER BLOCKED. A
witness is implementation evidence to inspect, never a replacement requirement.

## Boundaries And Truth

The Node runner loads fresh callback state per case. It supplies no `require`,
`process`, filesystem, Docker or native result constructors. This removes
ordinary accidental access; Node VM is not advertised as a malicious-code
security sandbox. Existing source/protected-path guards remain necessary.
Independent callback cases and visual viewports use fresh owned business-state
baselines, not just fresh JavaScript/authentication state. Each callback must
establish all of its own business preconditions and perform a complete workflow;
never depend on a preceding callback's mutations or created identifiers. The host
uses the existing owned replacement lifecycle between cases, reuses build inputs,
and records the new runtime identity. A failed baseline blocks affected callbacks
without executing them or fabricating customer assertions. A caller-supplied
unowned runtime cannot promise a second independent case after runtime access.
Missing callbacks or unavailable source-document evidence do not touch business
state and do not force replacement. HTTP, browser, asset and lifecycle access is
marked before the attempt, including requests that fail without a response. A
mapping or host-browser failure before that attempt does not close the initial
bootstrap observation boundary. Runtime access and bootstrap eligibility are
updated together by the fixed host, never by a customer callback. A
successful reset-and-clean-state observation supplies the next case's baseline.
Bootstrap receipts remain runtime-scope-bound.
All cases and lifecycle requests are sequential. Each finite callback has its own
configured timeout; owned lifecycle commands retain their separate time limits.

Host validation happens after authoring, outside the authoring sandbox. Pure
structural validation does not launch Chromium. A missing host browser is an
ENVIRONMENT blocker; an authoring process lacking Chromium is not an invalid
binding. A genuine missing customer control may be frozen with its customer
finding, then exercised by independent Stage 4 for bounded repair. A wrong locator
or missing callback blocks the affected case, not unrelated API/browser/visual
execution. Invalid shared module identity, foreign IDs or unsafe shared contracts
still block freeze. Live acceptance never edits frozen bindings. Every browser
case verifies its own live controls and hook context; readiness is not proof.

The fixed host emits `behavior-first-case-v1` receipts containing source/plan/
binding identity, runtime/scope, observations, assertion correlations and claims.
The shared `case_receipt.judge` is the sole native functional judgment authority.
Stage 3/4 only verify its sealed handoff and aggregate; Stage 5 retains its separate
objective visual evaluator. Command-version-1 readers remain for historical
compatibility; no native receipt falls back to their heuristics.

Execution (`EXECUTED`, `BLOCKED_DEPENDENCY`, `FRAMEWORK_ERROR`) is separate from
judgment (`PASS`, `FAIL`, `UNVERIFIED`). The old exported BLOCKED status represents
UNVERIFIED, not an invented customer failure. A real assertion counterexample
survives missing secondary capture; invalid evidence identity never becomes a
repair oracle. Declared, current bootstrap receipts import real HTTP once, through
the same receipt path. Arbitrary nested JSON is not imported as evidence.

Missing required evidence cannot PASS. Read-only obligations do
not gain artificial side-effect requirements. Real violated assertions are
CUSTOMER FAIL; invalid bindings are ADAPTER BLOCKED; invalid authoritative
context is FRAMEWORK BLOCKED. Stage 6 uses the exact same implementation and
still allows at most two real repairs/revalidations. Stage 7 is unchanged.

API adapter findings do not prevent independently runnable browser acceptance.
Browser workflows still require real reset/clean-state proof. If that fails,
visual inspection may use a fresh owned deployment; it does not claim that the
blocked workflow passed. Mixed nonrepairable findings remain in reporting while
independently trustworthy customer findings can use the same two-round budget.

## Correlated Authorization

Role keys identify technical login mappings. In each role callback,
authenticate with `request`, then call
`await identify(response, {subjectPointer, rolePointer, subject, role})` on an
actual successful identity response from that session. When the technical role
key differs from the frozen participant label, include `actor` with that exact
label in the identity specification. This is explicit binding data, never a
framework alias table or language-dependent parser. Pointers address the
response object (`/body/...`); expected subject/role come from the frozen binding.
No endpoint or role names are interpreted by the framework. Credentials are
redacted; the receipt retains only the principal and random session association.

Use `await ctx.authorize(request, {decision, expect, noDisclosure, unchanged, ui})`:

- `decision: 'ALLOW'` requires the intended authenticated principal, a successful
  target request, and the frozen target assertion in `expect(response)`. Scoped
  reads must assert the permitted result set/exclusion, not just HTTP 200.
- `decision: 'DENY'` requires target 401/403 or a witnessed privacy-preserving 404, a target assertion, and
  `noDisclosure(response)` asserting the allowed denial shape/no forbidden data.
  Mutations also require `unchanged` readers for the relevant protected state,
  independently observed before and after. Wrong-role login and unrelated errors
  cannot supply this proof.
- Other target 4xx responses do not establish permission denial or prove an access
  grant. The host checks supplied before/after state readers, then leaves this
  permission mapping adapter-blocked unless a forbidden state change is observed.
  It never converts such a response to authorization PASS or demands a customer
  status-code change. Use asserted `action` rejection for input/state rules;
  mixed role/state requirements still need separate source-mapped permission proof.
  Do not borrow an unrelated 401/403 to satisfy the intended target obligation.
- For a concealed 404, provide `targetWitness: {request, expect}`. The request is
  a read-only authenticated observation of the intended existing resource.
  `expect(witnessResponse, denialResponse)` must assert the source-mapped target
  identity/correlation, not merely any successful route. The host records both
  observations and asserted correspondence in the same runtime scope. A missing,
  unsuccessful, unauthenticated, or mutating witness is adapter-blocked; an
  arbitrary 404 is never authorization proof. Existing no-disclosure and
  before/after preservation requirements still apply.
- `unauthenticated: true` is available only for DENY with no request actor,
  credentials/headers, or `afterLogout`. It uses a new empty host-owned session,
  explicitly records credential-free transport, and binds the frozen participant
  label without pretending an anonymous request has an authenticated identity.
  Use this for genuinely unauthenticated access. Disabled-account sign-in tests
  must additionally assert the intended disabled account and supplied credential
  scenario from source-backed fixtures/readback; unrelated failed credentials
  are not proof. Ordinary authenticated ALLOW/DENY still require `identify`.
- `afterLogout: true` tests only the explicitly revoked session after `logout`;
  it never silently reacquires a new authenticated session for that denial.
- For BROWSER authorization, `ui` executes frozen UI observations/assertions on
  a fresh browser context sharing that authenticated session's cookies and owned-
  origin request headers. Headers are never sent to external origins. The UI must
  actually render the required actor context/outcome; API-only proof is insufficient.
  Assertions must be correlated to new UI observations in this same context.

Browser, receipt judgment and Visual QA share one diagnostic policy. Host network
evidence records Playwright's resource type. Exact browser-generated messages for
same-URL/status HTTP 4xx fetch, XHR and document responses remain transport evidence,
not independent JavaScript exceptions. Frozen assertions judge whether the rendered
response is the correct validation, conflict, permission or other business outcome.
Legacy untyped 401/403 evidence retains its existing permission-response treatment;
other untyped or ambiguous responses remain conservative. This grants no business
or authorization PASS and cannot replace workflow assertions. Unmatched console
errors, page exceptions, failed transports, HTTP 5xx and broken image/script/style/
font resources remain critical. If one URL/status also identifies a broken
subresource, its diagnostic is not waived by an unrelated fetch to the same URL.

These are bounded ordinary JS capability functions, not a navigation, selector,
login or workflow DSL. Business predicates and technical paths remain solely in
the frozen customer binding. No callback may synthesize a receipt or verdict.

Shared unavailable-producer causes produce one canonical finding with all
affected obligation IDs; obligation-level PASS/FAIL/BLOCKED accounting is retained.
Secondary capture diagnostics never replace an observed customer counterexample.

Reference: `repair/tests/fixtures/counter-bindings.cjs`, migrated equivalent to
the retained counter API/browser/reset fixture. Subsequent compatibility corrections
use isolated regressions and preserved run evidence, never edits to frozen oracles.
