# Stabilization Retrospective And Stage 2 Execution Order Review

Review date: 2026-09-06. Scope: diagnosis and design only, current Developer repository. No B15, generation, regression execution, runtime startup, customer edits, acceptance edits, or production changes were authorized or performed in this review.

## Decision

**Whole-app generation is relatively stable at producing buildable systems; acceptance/runtime infrastructure is the dominant recurring closure risk. Neither the rich Chinese product nor its end-to-end acceptance infrastructure is product-grade proven.** A8 is a genuine but narrower success. No inspected rich Chinese lineage reached full acceptance and portable fresh restore.

Choose one next development phase: **`STAGE_2_BOUNDED_EVIDENCE_COLLECTION_AND_ASSET_RESILIENCE`**. First remove unnecessary evidence suppression and establish truthful runtime evidence, with bounded transient-asset retry. Do not start another benchmark immediately. Adapter simplification is the next architectural priority, not an additional implementation phase authorized by this report. Provider fallback and shared caching are recommended conditionally, but deferred from this first phase.

## Evidence And Limits

The review inspected actual invocation, stage, closure, repair, delivery, and fix-verification artifacts for A8 and B through B14, including B8. Names identify records, not chronological proof. A bounded [history extract](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stabilization-retrospective-20260906T090233Z/history-extract.json) and [regression extract](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stabilization-retrospective-20260906T090233Z/regression-extract.json) retain source paths and measured fields. The machine result contains per-lineage references and classifications.

Evidence precedence: native execution receipts establish what ran; closure diagnoses establish subsequently proven ownership; root summaries are not silently preferred over conflicting run evidence. In particular, the older root B3 summary says NOT_REACHED, but B3's actual resolution invocation completed successfully with structured stdout and no canonical resolution file. Both facts remain preserved. B11's first chronological assertion failure differs from its terminal runtime blocker. Historical CUSTOMER_CODE labels are not proof of customer ownership when later controlled diagnostics establish otherwise.

The read-only baseline hashes 2,103 pre-existing framework/source and historical-run files. The final audit is recorded separately. This is not a new customer-workspace hash attestation or a rerun of historical tests. No customer workspace was changed. Missing measurements remain unknown, not zero or PASS.

## Lineage Findings

Family labels classify the first blocker; secondary defects are stated explicitly. "Generic" distinguishes reusable corrections from customer-specific logic and does not imply every correction changed production code.

| Lineage | Furthest relevant execution and first blocker | Family / diagnosed owner | Correction and genericity | Later recurrence |
| --- | --- | --- | --- | --- |
| A8 | Stage 7 and fresh restore PASS; 28/28 required acceptance, no repair | None / none | No blocker correction | No equivalent rich Chinese closure yet |
| B | Stage 1 blocked: English-centric observability rejects the Chinese requirements, 47/47 unresolved | REQUIREMENT_COMPILATION / FRAMEWORK | Multilingual semantic compilation and frozen routing; generic | Stage 1 family recurs B2/B4/B5, not proof of the same English-parser defect |
| B2 | Stage 1 clarification needed: REQ-027 undefined key controls; also seed-count ambiguity; 242 candidates not frozen | REQUIREMENT_COMPILATION / SOURCE_REQUIREMENTS; secondary ACCEPTANCE_IR | Fresh clarified requirements/AUTONOMY_FIRST assumptions plus coherent fact decomposition; assumptions are run-specific, compiler policy generic | IR contract family recurs B4/B5; 242-candidate explosion absent B6-B14 |
| B3 | Resolution model invocation PASS, canonical requirements-resolution.json absent | PROVIDER_OUTPUT / FRAMEWORK | Schema-valid single-document stdout materialization; invalid/conflicting output fails closed; generic | Exact materialization failure not observed B4-B14 |
| B4 | Stage 1 semantic validation fails on machine-key/identity contract | REQUIREMENT_COMPILATION / FRAMEWORK | Shared strict ASCII machine-key contract; Chinese prose unchanged; generic | Broader IR family recurs B5; exact key defect not observed later |
| B5 | Stage 1: 77 candidates, 20 property obligations with empty actors, first ACC-007 | ACCEPTANCE_IR / FRAMEWORK | ACTION/PROPERTY distinction; actors still mandatory for actions/auth, nullable only for legitimate properties; generic | Exact failure absent across B6-B14 |
| B6 | Stage 1 PASS; whole-app invocation PASS; Stage 2 asset TLS verification blocks all engineering checks | ENVIRONMENT / ENVIRONMENT; secondary ASSET_PIPELINE | Host CA trust configuration, not disabled TLS or a domain exception; generic environment correction | Asset/environment family returns B7/B14; B14 is not the same TLS defect |
| B7 | Stage 2 PASS; acceptance runtime encounters local image HTTP 403 | ASSET_PIPELINE / FRAMEWORK, originally CUSTOMER_CODE | Atomic public asset files were mode 0600; publish 0644, verified with non-root nginx; generic | Acquisition family returns B14; later served-image checks prove permission correction |
| B8 | Stage 3 partial: 35 PASS, 6 FAIL, 4 BLOCKED | ACCEPTANCE_ADAPTER / ACCEPTANCE_ADAPTER; secondary ENVIRONMENT | Adapter's unqualified Python resolved to 3.6 although its APIs needed newer Python; align host interpreter/dependencies/CA; generic environment contract | Host/authoring boundary returns B10; adapter family recurs repeatedly |
| B9 | Stage 3: 8 PASS/44 FAIL; Stage 4: 15 PASS/18 FAIL; Stage 5 collector BLOCKED | ACCEPTANCE_ADAPTER / ACCEPTANCE_ADAPTER | Logged-out admin observer and shared-session cascade; isolated observer/session guidance and real locator fixtures; generic, no production business rules | State/session family B11; binding/execution boundary B10; real customer clipping remains valid |
| B10 | Stage 2 PASS; adapter subprocess returns successfully but readiness BLOCKED before Stage 3 | ACCEPTANCE_ADAPTER / ACCEPTANCE_ADAPTER; secondary ENVIRONMENT | Browser-dependent synthetic check ran inside confined authoring subprocess and hit Chromium MachPort denial; move unchanged check to host before freeze; generic phase correction | Creation/readiness confusion recurs B13 |
| B11 | Stage 3: 41 PASS/1 FAIL/3 BLOCKED; first ACC-051 fixture advance replay; later restart timeout | ACCEPTANCE_ADAPTER / ACCEPTANCE_ADAPTER; secondary RUNTIME_ORCHESTRATION / FRAMEWORK | Do not reconfirm already-confirmed setup; pin distinct loopback endpoints across Docker restart instead of port 0; generic | B12 restart checks PASS; lifecycle/context family recurs B13 |
| B12 | Stage 3: 50 PASS/2 FAIL; ACC-033/045 evidence lacks required sideEffects observations | EVIDENCE_SERIALIZATION / ACCEPTANCE_ADAPTER | Generated producer must round-trip through native consumer; clearer generic invalid-PASS diagnostic; validation requirements unchanged | Same exact evidence omission not disproven by a later complete customer acceptance run |
| B13 | Stage 2 PASS; adapter creation/readiness BLOCKED, host checks not run; later controlled reset diagnosis | ACCEPTANCE_ADAPTER / ACCEPTANCE_ADAPTER; secondary CUSTOMER and RUNTIME_ORCHESTRATION | Separate creation/readiness. Customer reset wrongly restricts project prefix; generic runner wrongly made all reset failures FRAMEWORK. Preserve valid failure-envelope ownership and pass authoritative workspace/runtime identity; generic framework correction, no customer edit | Focused real repair/revalidation proof passes; B14 stops too early for customer-lineage confirmation |
| B14 | Stage 1 30/30, 77 obligations; single generation completes; Stage 2 asset HTTP 429; later checks NOT_RUN | ENVIRONMENT / ENVIRONMENT; secondary ASSET_PIPELINE | None in this closed lineage; this review recommends bounded evidence collection/resilience only | Latest inspected lineage; no successor run |

B7 invoked one real customer repair before ownership was corrected, but repair revalidation did not complete: this is not successful customer-repair convergence. B9's clipping defect must not be erased along with invalid adapter failures. B13's real reset diagnostic established a customer-owned defect without editing its 39 source files. It also exposed the generic failure-ownership path that prevented repair. Do not collapse these mixed cases into either "all customer defects" or "all framework defects."

B11 requires two owners: the first assertion used an invalid adapter fixture transition; the later native blocker was "Owned backend did not become healthy." Controlled restart evidence showed a healthy second boot on a changed host port. The runtime owner was FRAMEWORK, not a broken customer server. B12's successful restart obligations support that fix. B13's follow-up [lifecycle ownership evidence](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/rich-chinese-lifecycle-failure-ownership-20260906T082221Z) includes real fixture repair/revalidation and green regressions, not a completed rich Chinese customer benchmark.

### Repeated Contracts

| Cluster | Evidence | Shared contract rather than unrelated bugs |
| --- | --- | --- |
| Adapter authoring | B8-B13 | Generated programs repeatedly reimplement session setup, accessible-name binding, transition setup, serializers, and readiness reporting |
| Host vs sandbox | B8, B10, B13 | Authoring success, pure checks, host browser provisioning, and executable readiness are different states |
| Endpoint/lifecycle ownership | B11, B13 | Runtime identity, stable ports, validation source location, and command failure owner must be authoritative framework inputs |
| Reset-state semantics | B9/B11 fixtures; B13 reset command | Customer state preconditions differ from deterministic command execution/ownership; conflating them produces cascades or unreachable repair |
| Evidence serialization | B12, related B3 boundary | Valid model/scenario work is insufficient without canonical producer/consumer agreement; semantic claims cannot substitute for required observations |
| Asset acquisition/serving | B6/B7/B14 | Trust, retrieval, public file permissions, local byte identity, and runtime serving are distinct checks with different owners |
| Stage 1 IR | B/B2/B4/B5 | Language, coherent decomposition, stable machine identity, and actor-bearing actions need one versioned semantic contract |

## Stability Assessment

Across **B6-B14**, Stage 1 passed **9/9**, with 30 required sources each and 70-85 obligations, not 242. All nine whole-app invocations completed and produced schema/identity-valid canonical generation results. This does not mean all nine self-reported generation PASS or independently passed engineering verification.

**B7-B13 independently passed seven Java/Maven backend builds, seven NPM frontend builds, and seven declared customer-test sets.** Spring Boot generation is documented in the run receipts/reports. Their seven Stage 2 Docker startups returned PASS. However, Stage 2 sets both reachability flags from `docker compose ps` success, so these are **not seven HTTP proofs**. B6/B14 independent engineering checks are NOT_RUN. `customerTests.count = 2` means two executed test commands, not two JUnit test cases.

Later acceptance-runtime receipts for **B8/B9/B11/B12** contain actual backend/frontend probes and two localized asset HTTP 200/hash observations each. B7 reached HTTP probes but local images failed. B9 independently exercised bootstrap with four accounts, three venues, three equipment records, and twelve bookings across five states. This supports real rich-demo capability, not comprehensive correctness of every later generated seed or workflow. No-manual-edit and immutable-source claims are supported by retained snapshots/closure receipts, not inferred from CLI success.

**A8** genuinely completed 28/28 required acceptance, delivery, and fresh restore with zero repair. It had 23 raw requirements, two roles, three seed users, no preloaded business records, and no web assets. It is a useful control, not equivalent coverage of the rich Chinese, three-role, multi-state, external-asset track. B9's customer clipping and B13's customer reset defect further prevent claiming customer functional stability.

Acceptance infrastructure remains less stable than generation: host provisioning, generated adapters, restart endpoints, evidence serialization, and reset owner propagation stopped otherwise buildable systems. Current fixed code plus green fixtures is promising but not longitudinal closure proof. The latest captured full gate was 424 passing tests plus one existing opt-in skip, across 15 checks including framework/build/syntax/repository checks; this review did not rerun it.

## Time And Cost

Measured receipts, seconds rounded to three decimals. These are scoped phase durations, not reconstructed total human elapsed time.

| Bucket | Observations | Total | Median | Interpretation |
| --- | --- | --- | --- | --- |
| Stage 1, B6-B14 | 9 | 1,558.069 s / 25.97 min | 141.351 s | Resolution/compilation stage receipts |
| Whole-app generation, B6-B14 | 9 | 5,193.809 s / 86.56 min | 558.266 s | Range 483.858-701.163 s |
| Adapter generation, B7-B13 | 7 | 5,580.663 s / 93.01 min | 789.603 s | Range 550.849-1,114.961 s; CLI completion is not adapter readiness |
| Stage 2 excluding generation, B6-B14 | 9 | 324.154 s / 5.40 min | Not used | Assets, builds/tests, runtime and cleanup combined; two asset-blocked runs truncate this bucket |
| Initial acceptance revalidation | 5 | 588.450 s / 9.81 min | 116.075 s | Includes repeated builds/runtime/reset/cleanup, not just business assertions |
| Captured full green post-fix gates | 9 | 1,333.697 s / 22.23 min | 136.393 s | Recorded subset, not every historical regression run |
| Captured partial failed gate | 1 | 69.016 s | Not applicable | Additional to the nine passing receipts |

B6-B14's recorded Stage 1, Stage 2, adapters, and initial revalidation sum to **13,245.145 s (220.75 min)**. Generation plus adapter invocations alone consumed **179.57 min** without a rich-track full PASS. Adapter generation is the largest measured individual bucket, despite only seven observations versus nine whole-app generations. Fix diagnosis, user pauses, some repair work, and earlier pre-generation failures are not uniformly timed; do not add nested Stage 3/4/5 durations again or call this total campaign elapsed time.

A8 took 1,111.412 s through acceptance and 1,144.065 s through delivery. Its recorded delivery operation was 23.845 s; the difference between cumulative timestamps also includes other work. There is no rich-Chinese delivery duration to estimate. B14 reached its blocker in 748.373 s (12m28.373s), or 956.296 s including reporting/cleanup. Token and dollar cost are not consistently available; no cost figures are invented.

The main avoidable cost is repeating generation and expensive adapter authoring to expose one more infrastructure contract defect, not the few minutes of each green regression gate. Preserve fresh-lineage rigor while moving contract tests earlier; do not economize by reusing frozen customer oracles after a framework fix.

## Exact Current Stage 2 Graph

Authoritative code: [execute_stage2_generation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:813), [build helpers](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:599), [runtime helper](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:742), and [asset acquisition](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/demo_assets.py:231).

```text
Approved workspace + compiled prompt + protected-input snapshot
  -> one provider invocation
  -> verify framework/input immutability
  -> exact canonical result capture + schema/workspace/prompt identity validation
  -> check_assets (acquisition permitted only when invocation returned PASS)
       invalid canonical result OR asset status outside PASS/NOT_PRESENT:
         backend/frontend/tests/runtime = NOT_RUN
       otherwise, sequential calls:
         backend build (Java: mvn clean package, includes JUnit)
         frontend build (NPM install when needed, then build; static branch exists)
         customer tests (backend mvn test again; frontend npm test when declared)
         Docker compose up -d --build -> compose ps
           both reachable flags = compose ps command PASS
         compose down -v
  -> aggregate stage status + findings + source identity
```

This is **an early asset gate followed by serial partial collect-all**, not a uniform fail-fast chain. A returned backend-build FAIL does not itself skip frontend/tests/runtime. Unexpected exceptions can still abort execution. Runtime NOT_RUN can satisfy the generic aggregate; cleanup success is not explicitly included in its PASS predicate. Those generic behaviors are weaker than a required live Java benchmark gate and must not be mistaken for verified HTTP or cleanup.

There is **no actual HTTP reachability node in this Stage 2 helper**, and no local asset serving node. Actual HTTP probes and served-image verification exist later in [OwnedAcceptanceRuntime](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_runtime.py:101). Its start operation also fails as a whole when served assets fail, so copying that call unchanged would not fully solve separate evidence accounting. Its guarded runtime configuration presently comes from acceptance context, which is not yet available at the early Stage 2 point: technical endpoint discovery/binding is an explicit integration dependency, not something this review assumes away.

### B14 Consequence

The [B14 final report](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b14-rich-demo-chinese-20260906T083258Z/BLACK_BOX_AGENTIC_V1_RICH_CHINESE_JAVA_SPRING_BOOT_B14_FINAL_REPORT.md) correctly preserves native Stage 2 FAIL, terminal BLOCKED_ENVIRONMENT, and no independent build/runtime execution. Its wording that all later checks were required to stop describes current implementation, not a necessary dependency of Maven on a photograph.

The result was schema/identity valid. Generator-local logs reported passing Java tests and frontend checks, but those are not independent evidence. B14's missing independent evidence must stay NOT_RUN; this review neither supplies retrospective PASS nor estimates what those builds would have done. Both intended images came from Wikimedia Commons. The failure receipt omits the exact failing URL and response headers, so the precise server, asset, rate-limit scope, and Retry-After value are unknown. A generic non-200 message is not proof of why that service returned 429.

## Dependency Review

All execution first depends on safe, validated source/workspace identity and immutable inputs. Acquisition never logically needs Maven/JUnit or a running customer server; it needs a valid public asset declaration and network access.

| Check | Needs acquired image bytes? | Can acquisition proceed without it? | Correct continuation after asset failure |
| --- | --- | --- | --- |
| Maven package | No for this track's backend; conditional if another customer's build embeds assets | Yes | Collect independent compile/package evidence; do not assume every possible backend has no asset input |
| JUnit | Ordinary backend unit/integration tests do not; asset-specific tests might | Yes | Execute independent tests; preserve dependency cause for asset-dependent ones |
| Frontend build | Conditional: imported/generated/copied required files may be build inputs | Yes | Build if inputs permit; missing-asset cascades are dependency evidence, not automatically a new customer defect |
| Frontend tests | Conditional on test scope | Yes | Independent unit tests may run; image assertions remain blocked/failed |
| Docker startup | Needs deployable images/configuration; some Docker COPY/build steps require assets | Yes | Start only safe available deployables; do not pretend a coupled Compose service is separable |
| Backend HTTP | Needs running backend and its dependencies, usually not frontend photos | Yes | Probe independently when runtime exists |
| Frontend HTTP | Needs a running frontend; HTML availability is distinct from image availability | Yes | Probe HTML separately; a 200 page does not satisfy asset/rendering acceptance |
| Asset acquisition | Needs source declaration, public HTTPS and deadlines | Not applicable | Own independent result; no customer runtime prerequisite |
| Hash/provenance | License/source policy can be checked before download; byte hash/decode needs bytes | Yes for metadata; bytes require acquisition or validated cache | Never invent receipts/hashes for unavailable bytes |
| Local asset serving | Needs validated local bytes, correct permissions/build inclusion, and frontend runtime | No for this serving check; acquisition itself is independent | Skip with dependency cause or record an actual serving failure; final required-asset gate remains unsatisfied |

## Bounded Collection Design

Adopt: **Independent verification checks should collect all safely obtainable evidence before final aggregation, unless continuing is unsafe, invalid, or mutates protected state.** This fits the existing individual verification helpers and partially collecting implementation. It does not justify executing untrusted paths after a boundary violation or continuing business acceptance with unmet engineering prerequisites.

```text
Safe source + canonical identity + protected inputs
  -> asset metadata checks -> bounded acquisition -> byte/hash/provenance validation
  -> backend package/JUnit --------------------------> backend deployable
  -> frontend build/tests (asset edge only if needed) -> frontend deployable
Validated owned runtime configuration + available deployables
  -> owned startup -> backend HTTP / frontend HTTP (separate results)
  -> validated local bytes + frontend HTTP -> local asset serving/hash check
All attempted checks -> guaranteed owned cleanup -> aggregate strict final gate
```

Use a small explicit dependency table for existing checks, not a configurable workflow language or new general DAG engine. Start with sequential bounded continuation; parallelism is optional and must not race asset publication against frontend builds. Run acquisition to a bounded conclusion before consumers that might read its outputs. Preserve source identity after authorized localization and before acceptance. Reuse existing validated runtime/ownership helpers and technical generation/Compose bindings; missing safe service/port/health coordinates must be explicit BLOCKED, not guessed business routes.

Keep immediate safety stops for workspace escape, source/input mutation, invalid canonical identity, unsafe runtime configuration, and other violations that invalidate execution. A validated source plus a remote 429 is different. Each node needs status, actual start/end, prerequisite reasons, owner, bounded logs and evidence; retain the first chronological failure and all later independent findings. Aggregate must require applicable builds/tests, actual required HTTP, required assets/serving, and successful owned cleanup. Unmet required assets can never promote to Stage 3, delivery, or final PASS.

| Policy | Speed/cost | Evidence and diagnosis | Risk/complexity |
| --- | --- | --- | --- |
| Fail-fast everywhere | Cheapest failed attempt and shortest time to first error | Hides unrelated failures and promotes repeated expensive lineages | Simple, but false dependency/ownership assumptions and high campaign cost |
| Bounded collect-all | More work per failed attempt; fixed per-check and stage deadlines | More useful evidence per generation; first failure still retained | Requires dependency-aware skips, safe cleanup, and no cascade-as-customer misclassification |

For Maven, `clean package` already runs tests; consider reusing its exact test receipt rather than running the same JUnit suite again via `mvn test`. Preserve all distinct declared test commands and prove equivalent coverage/source identity before deduplicating. This is not permission to remove test coverage. Profile before parallelizing: the measured cost is dominated by model/adapter repetition, not Maven.

## Asset Resilience

### Current Capability

[demo_assets.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/demo_assets.py:166) is not hard-coded to Wikimedia: it accepts public HTTPS providers under generic URL, TLS, license, size and decoding rules. Nevertheless, each declaration has one exact source URL, with **no alternate-provider selection or persistent cross-lineage cache**. The local dictionary only deduplicates identical URLs inside one acquisition call. B14 therefore has a one-provider availability concentration despite generic URL support.

Current bounds include 20 images, 3 MiB each, 30 MiB total, a 60-second batch deadline and at most 15 seconds per unique download. DNS/address validation, hostname-verifying TLS, no redirects, and image/hash validation are valuable controls. All retained declared assets are enforced; `required=false` is not a runtime exemption. Files are published after batch validation, and the failure path discards partial receipt detail. B14 consequently cannot identify which request failed from the final receipt alone. Declared license metadata is validated structurally; it is not independent forensic proof of copyright ownership.

### Retry Recommendation

**YES, bounded and observable.** HTTP 429 denotes rate limiting and may supply Retry-After; that response must not be cached. Retry-After can be a delay in seconds or an HTTP date. These are protocol facts, not a guarantee of eventual availability. [RFC 6585 section 4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4), [RFC 9110 section 10.2.3](https://www.rfc-editor.org/rfc/rfc9110.html#name-retry-after).

Proposed policy: at most three total requests for an asset, at most two retries, within the existing per-attempt and overall batch budgets. Retry eligible transient network errors, 429, and selected transient service errors such as 503. Honor valid Retry-After; if the wait will exhaust the remaining budget, stop/defer rather than shortening the delay and retrying early. Without a usable header, use bounded exponential backoff with jitter, initially about one then two seconds, plus per-origin cooldown. A long server-requested wait is a truthful environment blocker, not a reason for unbounded sleeping.

Do not retry policy-invalid sources, malformed images, unsupported licenses, TLS trust failures, 401/403, or ordinary 404 as though all were rate limits. Retain URL, HTTP status, safe response headers, attempt/duration, and partial-success facts without publishing a fake complete manifest. Preserve ENVIRONMENT on exhaustion. No TLS bypass, silent placeholder, hotlink, historical asset copy, or AI-generated replacement.

### Provider Fallback

**YES conditionally, not arbitrary scraping.** Allow an opt-in, preapproved list of exact public mirrors or semantically permitted alternatives, frozen before acquisition. A byte-pinned asset may use only an identical-byte authorized mirror. A replaceable illustration may use a different legitimate photo only when the frozen asset intent already permits that choice. Exact-product/place imagery or acceptance truth must not silently change. Revalidate source policy, license/credit, bytes and hashes and record the actual chosen source plus failed attempts. No such fallback is implemented now, and B14 is not reopened.

### Shared Public Cache

**YES conditionally, outside customer/history trees.** A bounded content-addressed cache of validated public licensed bytes can reduce repeated requests while every customer workspace and acceptance plan remains fresh. Cache identity should include SHA-256 plus a provenance record keyed by source URL, license metadata and policy version. Only a trusted acquisition writer may populate it; consumers copy and revalidate bytes, never hard-link mutable customer files. Preserve original retrieval time, record cache hit/materialization time and the new run's receipt, and never represent cached retrieval as a new successful network call.

Use explicit frozen cache policy, atomic writes, capacity/LRU limits, provenance review expiry and license/cache-control compliance. Exclude credentials, session responses, private/customer uploads, failed downloads and 429 bodies. Prevent poisoning and cross-customer leakage; support cache-cold verification. A cache does not prove provider availability and must not become hidden acceptance state. No prior benchmark asset tree is the cache. This optimization primarily reduces acquisition/repetition risk; current receipts do not support a quantified generation-speed benefit.

## Adapter And Layer Review

The smallest target is a **versioned deterministic transport/evidence library around thin generated customer adapters**, not a route/selector/navigation/login DSL. Generated code still has to express application-specific bindings and business assertions. The [B9 review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/rich-chinese-adapter-fixture-isolation-20260906T060416Z/architecture-review.md) and [B10 review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/rich-chinese-host-harness-boundary-20260906T063104Z/architecture-review.md) show why adding more independently worded instructions alone is not a stable transport contract.

| Responsibility | Current state | Smallest target |
| --- | --- | --- |
| Requirements, assumptions, customer implementation/repair | Model-assisted semantics/code; deterministic freeze, boundaries and budget | Retain split; never infer business truth from whatever customer code happens to do |
| Acceptance intent | Frozen plan/routing, generated executable adapters | Keep frozen intent and thin app-specific assertions/bindings |
| Sessions/HTTP/readback | Generic runner launches commands; generated programs implement most clients, auth observers and readback serialization | Fixed session/transport/trace/serializer mechanics; generated login and readback meaning remain app-specific |
| Browser execution/screenshots | Real Playwright is inside generated programs; generic framework validates outputs/routing | Fixed context lifecycle, screenshot/network/console evidence capture; generated selectors/actions/assertions remain outside framework |
| Reset/restart/ports | Owned runtime already allocates/stabilizes endpoints; generated reset workflow and harness consume identity | Framework executes bounded commands with authoritative identity; customer adapter supplies legal business reset procedure, not generic domain assumptions |
| Evidence validity | Native consumers already enforce persistence, authorization, side-effect and browser evidence | One shared producer library tested against those actual consumers before freezing; no reduced obligations |
| Delivery/restore | Deterministic gating, source hashes, archive/restore and real verification | Retain; reuse the same verified build/runtime/evidence contracts |

The suggested deterministic split is right for mechanics, but **not fully for semantic login, legal transitions, reset content or readback assertions**. Moving those into generic framework rules would encode domains. Host synthetic fixtures and producer/consumer checks should run before adapter freeze, while live business acceptance remains separately accountable. Never edit frozen oracles to make an observed customer failure disappear.

| Layers from ingestion through restore | Assessment |
| --- | --- |
| Raw requirements, AUTONOMY_FIRST resolution, assumptions, acceptance IR/routing/freeze | Essential; semantically complex but justified. Consolidate machine-key/actor/decomposition contracts |
| Prompt compilation, provider execution, canonical artifact materialization, identity boundary | Essential; remove duplicate/conflicting output authority, retain strict schema and freeze |
| Engineering builds/tests, asset localization, runtime ownership | Essential; duplicate build receipts and false serial dependencies are simplification candidates |
| Adapter authoring, pure/host harness checks, frozen adapter execution | Justified but too much repeated generated transport/serializer/readiness logic |
| Stage 3 API, Stage 4 isolated browser, Stage 5 visual/diversity | Essential independent evidence; do not substitute Visual QA for functional tests or impose fixed page composition |
| Findings/ownership, Stage 6 bounded repair and real revalidation | Essential; split customer failures from infrastructure blockers at the producing boundary |
| Stage 7 portable delivery, accepted source chain and fresh restore | Essential; narrower A8 proof and fixture proof do not replace rich-track delivery proof |
| Per-lineage orchestration/reporting and environment provisioning | Necessary, but inferred workspace, drifting status vocabulary, huge nested logs and repeated ad hoc instructions are accidental complexity |

### Engineering Decision Errors

Too much generated test plumbing amplified B9/B11/B12; fixture regressions should exercise one shared executable contract instead of perpetually expanding prompts. IR evolution during live development amplified B/B2/B4/B5; the ACTION/PROPERTY correction was justified, but A8 did not cover multilingual property obligations. Non-hermetic host versions/trust and sandbox phase confusion amplified B6/B8/B10. B11/B13 demonstrate that lifecycle ownership and validation-workspace identity were not authoritative everywhere.

The asset front-gate hid independent evidence in B6/B14. Producer schema, generated serializers, authoring readiness metadata, native validators and root reports were too independently editable. Orchestration was over-strict in the wrong places (photos gating Maven; nonzero customer reset classified as framework), while Stage 2's `ps`-based reachability was under-strict. Immutable truth, ownership, bounded repair and restore are not the excessive parts.

Adding multilingual semantics, rich seeds, real assets, browser checks, visual diversity, repair and delivery together widened the number of unproven boundaries. This is an evidence-based explanation of defect exposure, not a claim that any one feature should be dropped. Stabilize reusable contracts in development mode before another no-change customer campaign.

## Top Five Bottlenecks

| Rank / priority | Symptom and root cause | Expected benefit | Architectural risk |
| --- | --- | --- | --- |
| 1 / P0 | Early Stage 2 asset failure erases build/runtime opportunity; `ps` mislabeled HTTP | More truthful, complete evidence from every generated system; fewer diagnostic lineages | Unsafe continuation or wrong dependency assumptions; bound checks, require safe identity and real probes |
| 2 / P0 | Adapter authoring costs 93 measured minutes and repeatedly fails on mechanics | Shared execution/serialization reduces model work and fixture/session cascades | Over-generalizing business semantics into a DSL; keep app-specific assertions outside framework |
| 3 / P1 | Host/sandbox/interpreter, restart/reset/workspace ownership drift | Predictable lifecycle, fewer false CUSTOMER/FRAMEWORK labels, repair reachable when appropriate | New parallel runtime abstractions; consolidate existing ownership and explicit context |
| 4 / P1 | Repeated public-asset retrieval with one-provider concentration, no retry/cache | Fewer transient blockers and retained per-request diagnostics | Stale provenance, hidden state, substitution and cache poisoning; explicit bounded policy |
| 5 / P1 | Evolving IR/output/readiness contracts and inconsistent historical summaries force repeated gates/lineages | Earlier contract failures, smaller evidence and reproducible timing/accounting | Another metadata layer; derive summaries from canonical receipts and consolidate, not multiply contracts |

## Bounded Next Phase

`STAGE_2_BOUNDED_EVIDENCE_COLLECTION_AND_ASSET_RESILIENCE` is the sole selected next phase. Implement only under separate authorization. Scope: explicit existing-check dependencies, independent evidence after transient acquisition failure, honest separate HTTP/asset-serving results, bounded 429/Retry-After handling, immutable per-check receipts, guaranteed owned cleanup. Reuse existing security/runtime contracts. Defer persistent cache, alternate-provider selection, a general runner redesign and another customer benchmark.

Completion criteria for that future phase: controlled 429 still yields independent Maven/JUnit evidence without final PASS; persistent failure remains ENVIRONMENT; asset-dependent builds retain dependency causality; available assets cannot hide a build failure; `compose ps` alone cannot pass HTTP; unsafe identity/configuration stops execution; cleanup failures prevent success; Retry-After cannot exceed budgets or be shortened into an early retry; image/hash/license/TLS controls remain strict. Focused fixtures plus full existing regressions must pass before a separate no-change campaign. These are proposed tests, not tests added or executed here.

## Product Stability Gate

Before calling this normal-customer-demo ready, require **five consecutive fresh full systems across at least three domains**, including at least two rich Chinese systems and one state/capacity/concurrency-heavy workflow. Freeze one framework revision, runtime/dependency versions and adapter contracts for the entire campaign. Require zero framework patches, manual customer edits, oracle changes or operator intervention; ordinary customer findings may use only Stage 6 with at most two real repair/revalidation rounds per system.

Every system must reach 100% required acceptance, separate Stage 3/4/5 PASS, owned cleanup, portable delivery and fresh restore of accepted source identity, demo bootstrap and local asset hashes. Include at least one cache-cold real acquisition; disclose cache mode and bounded automatic retries. A terminal adapter/framework/environment blocker resets the streak; successful predefined automatic environment retry need not. This is a defensible engineering release gate, not a statistical reliability/SLA claim. Collect latency/repair distributions before promising demo completion times.

**Framework development/torture mode:** fault injection, maximum bounded evidence, fresh preserved lineages, generic fixes only between lineages, focused/full regressions. **Customer demo mode:** frozen revision and provisioned runtime, same acceptance/safety gates, explicit environment budgets, only bounded customer repair, no in-run framework patching. A framework blocker ends the demo attempt honestly and becomes a separate development task. The mode boundary changes permitted engineering intervention, never acceptance truth or what PASS means.

## Required Conclusions

```text
Customer Whole-App Generation Is Primary Bottleneck = NO
Acceptance/Runtime Infrastructure Is Primary Bottleneck = YES
B14 Environment Blocker = HTTP 429 WEB ASSET ACQUISITION
B14 Independent Engineering Evidence Hidden By Early Asset Failure = YES
Stage 2 Should Remain Strict On Required Assets = YES
Stage 2 Should Collect Independent Engineering Evidence After Asset Failure = YES
Bounded Asset Retry Recommended = YES
Alternate Legitimate Asset Provider Fallback Recommended = YES
Cross-Lineage Asset Cache Recommended = YES
Acceptance Adapter Simplification Recommended = YES
Immutable Acceptance Should Be Removed = NO
Independent Validation Should Be Removed = NO
Bounded Repair Should Be Removed = NO
Portable Delivery/Fresh Restore Should Be Removed = NO
```

STABILIZATION RETROSPECTIVE COMPLETE — READY FOR BOUNDED NEXT PHASE
