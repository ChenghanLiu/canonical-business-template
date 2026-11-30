# Acceptance Architecture Reliability Review

Current Primary Failure = Adequately executed behavior is rejected by incompatible evidence contracts, then independent browser/visual execution is suppressed.

Immediate Root Cause = Positive authorization has no matching API evidence producer; nested bootstrap HTTP is invisible to the completeness checker; preservation is treated as requiring rejection evidence.

Deeper Architectural Cause = Evidence production, assertion judgment, completeness, ownership and scheduling are separate authorities with incompatible assumptions; repair ownership is incorrectly used as an execution dependency.

Is This A Local Bug Or Design Problem = MIXED

Recommended Architecture Direction = OPTION_B_BOUNDED_BEHAVIOR_FIRST_ACCEPTANCE_REDESIGN

Framework Modification Recommended = YES

Partial Redesign Recommended = YES

Major Redesign Recommended = NO

Full Framework Rewrite Recommended = NO

## Decision

Redesign the acceptance execution/judgment subsystem within the existing framework. Do not rewrite generation, requirements intake, Docker ownership, source freezing or portable delivery. Three concrete evidence defects and two broader scheduling defects justify more than another metadata patch, but the successful generated artifact, real repair, canonical lifecycle and fresh restore argue against a full framework rewrite.

The target is stable usable demo completion, not formal certification. Execute independent real behavior, retain frozen business assertions, report evidence limitations separately, and reserve execution stops for actual unavailable prerequisites or unsafe boundaries. Missing security-critical proof must still prevent an authorization PASS; it must not automatically prevent unrelated UI inspection or safe packaging.

This review is forensic only. No production edits, customer edits, binding/oracle edits, new generation, acceptance rerun, browser execution, repair or deployment occurred. Previous verdicts remain authoritative historical results. The 17 BLOCKED outcomes are diagnosed, not relabeled PASS.

## Evidence Scope

The examined run is `asset-borrowing-canonical-e2e-20260908T061017Z`. Its native result is 32/49 API PASS, zero FAIL and 17 BLOCKED; dedicated Stage 4/5 not reached; one real early customer repair; delivery produced but not fully verified; fresh restore build/runtime smoke PASS. The prior health receipt reports 631 passing regressions and one opt-in skip. Those tests were inspected, not rerun in this diagnosis.

Primary artifacts:

- [Frozen Acceptance Plan](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/stage1/black-box-acceptance-plan-v1.json)
- [Requirements resolution](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/stage1/requirements-resolution.json)
- [Raw semantic compilation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/stage1/semantic-compilation/semantic-compilation.json)
- [Frozen customer bindings](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/bindings/source/bindings.cjs)
- [Native API results with complete requests/responses](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/initial-acceptance/revalidation/stage3/backend-blackbox-acceptance-result.json)
- [Revalidation and continuation result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/initial-acceptance/revalidation/acceptance-revalidation-result.json)
- [Host binding-validation observations](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/bindings/host-freeze/host-binding-validation.json)
- [Delivery/restore receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/delivery/result.json)

## Production Architecture

| Step / exact implementation | Current authority, inputs and outputs |
| --- | --- |
| `canonical_runner.production_graph`, `CanonicalRunner`; `artifact_contract.ArtifactGraph`, `ArtifactStore` | External requirements/config/destination enter the production artifact graph. Validates producer availability and artifact identity. RealAcceptance is one coarse producer containing API, browser and visual stages. |
| `compiler.extract_source_requirements`; `requirement_resolution.resolve_requirements`, `apply_resolutions`, `resolved_requirements_artifact` | Extracts source IDs; model resolves ordinary ambiguity; deterministic validation/hashing produces resolved text and assumptions. |
| `semantic_compiler.compile_semantics`, `CodexSemanticProvider`, `validate_semantic_result`; `compiler.compile_obligations` | AI selects business facts, observation kind, actor, authorization/persistence booleans and negative-case type. Deterministic compilation creates obligations. |
| `observability.observation_evidence`; `quality.validate_acceptance_plan`; `compiler.write_outputs`; `freeze.freeze_manifest` | Maps typed observations into modality/evidence tokens, validates plan shape/coverage and freezes plan/coverage/requirements identities. No role policy is inferred here. |
| `generation.prompt_compiler.compile_generation_prompt`; `generation.provider.boundary.execute_stage2_generation` | Compiled Master Prompt drives one customer generation; independent engineering verification and existing early repair follow. |
| `canonical_services.NativeServices.interface`, `.author` | Extracts hashed customer interface/source; AI writes routes, account mappings and ordinary JS business assertion callbacks. Source supplies technical mappings, not permission to rewrite requirements. |
| `adapter_runtime.freeze_bindings`, `validate_on_host`; `NativeServices.freeze` | Structural inspect plus served-host validation precede fixed api/browser/visual/state manifests. They freeze bindings, not business acceptance PASS. |
| `acceptance_runtime.OwnedAcceptanceRuntime`; `adapter_runtime.ExecutionContext` | Owns runtime URLs, lifecycle, restart/replacement/reset, scoped receipts and Python/Node control protocol. |
| `adapter_runner.cjs main/runCase`, `transport`, `newSession`, `observe`, `action`, `check`, `equal` | Executes frozen callbacks in a restricted JS context. Real HTTP/Playwright operations produce observations; false callback assertions produce CUSTOMER_CODE FAIL. |
| `evidence_resolver.cjs EvidenceResolver.require`; `ExecutionContext._produce_evidence` | Resolves declared capabilities to host producers and checks scope/provenance. Returns observation handles, not business verdicts. |
| `backend_acceptance.required_evidence_strength`, `validate_result_for_obligation` | Applies top-level HTTP and evidence-key predicates to callback verdicts. Does not interpret business prose or independently recompute all assertions. |
| `adapter_runtime.execute_binding`, then `backend_acceptance.aggregate_results` | Calls native completeness validation, rewrites incomplete native PASS to BLOCKED, serializes, then invokes the checker again through aggregation. |
| `acceptance_findings.collect_findings`; `findings.make_finding`, `is_repairable` | Normalizes outcomes and ownership into repair findings. CUSTOMER_CODE/CUSTOMER_UI are repairable; adapter/framework owners are not. |
| `acceptance_revalidation.RealAcceptanceRevalidator.__call__` | Build/start, API, owner gate, state reset/browser, owner gate, visual, cleanup. Local evidence metadata can stop all later acceptance. |
| `repair.bounded_repair.route_findings`, `run_bounded_repair`; `NativeServices.repair` | Shared two-round ledger, protected inputs, actual customer patch and real revalidation. Mixed nonrepairable findings also block otherwise repairable findings. |
| `NativeServices.deliver`, `package_with_findings`; `delivery.portable_delivery` | Preserves source identity, separately records produced versus verified delivery, performs safe packaging and fresh restore. Can proceed with acceptance findings. |

Code anchors: [compiler](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/compiler.py:69), [observation mapping](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/observability.py:61), [native services](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/canonical_services.py:23), [production graph](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/canonical_runner.py:127), [binding freeze](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runtime.py:331).

## ACC-007 Full Trace

### Requirement Authority

Exact original REQ-003:

> 登录用户可按资产名称或资产编号搜索资产目录，并按分类和当前状态筛选；组合条件只返回同时匹配的资产，清空条件后恢复完整可见目录。

RES-001, AUTONOMOUS with MEDIUM confidence, clarified all three roles' visible scope. Its support references are REQ-003/002/004/005/008/021/024. The exact resolved text is:

> 员工借用人、资产管理员和系统管理员登录后均可浏览全部资产的目录及详情，目录包含可借用、已预留、已借出、维修中和已停用资产。员工和资产管理员通过资产目录访问，系统管理员通过资产维护中的资产列表获得相同的搜索、筛选和详情浏览能力，保留各角色原有导航与维护权限。搜索关键词去除首尾空白后，只要资产名称或资产编号包含该关键词即匹配，英文字母不区分大小写；空关键词表示不限制名称或编号。分类和当前状态按选定值匹配，未选择表示不限制该项；关键词、分类和状态条件同时生效，只返回全部条件均匹配的资产。初始无搜索筛选限制，清空全部条件后恢复包含所有状态的完整资产目录。

ACC-007's frozen action is `查询资产目录及详情`. Exact expected result:

> 各角色均可读取全部资产的目录及详情，资产范围包括可借用、已预留、已借出、维修中和已停用资产。

Actor: `员工借用人、资产管理员和系统管理员`. Preconditions: `已登录`, `未设置搜索筛选限制`. Criticality REQUIRED; observation kind BACKEND_API; behavior PROPERTY; persistence false; authorization true; negativeCaseType NONE; no sideEffects. Evidence requirements are exactly BACKEND_API + AUTHORIZATION. This fact requires allowed reads, not a forbidden-role response. Separate frozen obligations address logout, foreign-record access and unauthorized mutations.

### Where AUTHORIZATION Comes From

The semantic model wrote `observation.authorization: true` into raw `semantic-compilation.json`. `compiler.compile_obligations` invokes `observability.observation_evidence`, which deterministically maps that boolean to AUTHORIZATION. Schema validation requires a boolean and an actor for authorization facts; it does not assign this fact's truth value. The checker consumes the frozen token. Thus origin is **AI semantic annotation followed by deterministic mapping and freeze**, not a hard-coded domain rule, inferred role-policy engine, or checker prose inference. Required HTTP, by contrast, is hard-coded for every backend obligation.

### Binding And Real Execution

The callback at [bindings.cjs:113](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/execution/bindings/source/bindings.cjs:113) reads an administrator baseline, then loops employee1, manager and admin. It compares catalog ID sets and reads each returned asset detail, asserting the matching ID. All calls use the host-owned backend `http://127.0.0.1:52997`.

Recorded sequence: 46 POST `/api/auth/login`, four GET `/api/assets`, and 42 GET detail requests: each of IDs 1 through 14 once per role. All 92 responses are HTTP 200. There are 46 readback records. Login responses identify `employee1/EMPLOYEE`, `manager/MANAGER`, `admin/ADMIN`; no `/api/auth/me` is called in this particular obligation. The initial catalog contains 14 records across all five states. Example detail is asset 7, `高清会议投影仪`, category `投影设备`, status BORROWED; all roles return matching IDs. Complete bodies remain in the native result's ACC-007 `httpInteractions` array.

Identity chain: frozen `roles` callbacks assert returned username and role, require ASSET_SESSION, and return its value as a Bearer header. Host `newSession` allocates a fresh Playwright API request context; `observe` deliberately uses a fresh authenticated session for each read. Customer [Auth.java](/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/asset-borrowing-canonical-e2e-20260908T061017Z/customer/backend/src/main/java/cn/assetdesk/Auth.java:17) binds the cookie/Bearer token to the database user and request principal. This supports actor identity through recorded successful login bodies plus frozen host/binding control flow, not just an unverified actor string. However, each serialized HTTP record lacks an explicit actor/session ID or login-assertion receipt; the association must be reconstructed from code and order. That is a provenance design weakness, not the checker's actual reason for blocking ACC-007.

The emitted evidence has `readBack` and empty `capabilityResolution`; it has no `authorization`. Login assertions are checked during authentication but removed from the case's business-assertion list. The host callback finishes successfully. Then completeness rejects it.

### Exact Authorization Contract Today

[backend_acceptance.py:203](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:203): `has_authorization` returns true for any truthy `evidence.authorization`, otherwise for any top-level HTTP interaction whose status is 401 or 403. It does not inspect actor, login identity, permission direction, target operation, or assertion linkage. Its same rule applies to both positive and negative authorization.

For Role X MAY perform Y, there is no native positive API proof path: the automatic serializer at [adapter_runner.cjs:480](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runner.cjs:480) creates authorization only from 401/403 responses. A legacy arbitrary adapter can provide a truthy field, but that is not the current fixed-host contract. `observeUI('authorization', callback)` can create UI evidence, but requires browser observation and is not a legitimate workaround for an API-only allow case.

For Role X MUST NOT perform Y, a 401/403 is counted, or a truthy authorization object. Required negative evidence also accepts an HTTP status >=400; persistence/side effects are separate presence checks. The frozen business callback, not the completeness function, must actually assert the correct role, operation, denied result and absence of forbidden effects. A failed unrelated login must not be mistaken for proof that an authenticated forbidden actor was denied the target operation.

This is not rigorous formal verification. It is simultaneously over-restrictive for valid positive behavior and under-specific for security proof. Redaction even replaces any `authorization`-named field with a truthy `[REDACTED]` string. The current presence predicate does not validate a typed, correlated authorization receipt.

### Final Decision And Ownership

`required_evidence_strength` requests HTTP and AUTHORIZATION. All HTTP exists, but `has_authorization` is false. `validate_result_for_obligation` initially returns an adapter-owned invalid PASS. [adapter_runtime.py:268](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runtime.py:268) rewrites the successful native callback to BLOCKED / ACCEPTANCE_ADAPTER / `Native evidence incomplete: missing authorization evidence`. The outer native aggregation checks the now-BLOCKED row again and retains it. The original successful assertion outcome is no longer a separate outcome field in the serialized row.

Primary classification: **EVIDENCE_PRODUCER_INCOMPLETE**. Contributing classification: **CHECKER_REQUIREMENT_WRONG** for applying a denial-oriented shape to allowed behavior. Not evidence-routing loss for ACC-007, not missing requests, not a failed login, not missing binding roles, and not genuinely absent allowed behavior. Historical owner is ACCEPTANCE_ADAPTER; corrective ownership is the generic host evidence/checker contract, not customer code.

Product value: flagging weak actor/session provenance is useful. Blocking all later acceptance because a successful allowed-role case lacks a denial-shaped marker is not useful. It withholds UI and repair information without demonstrating a security defect. Do not solve this by inserting an irrelevant forbidden request, fabricating an authorization field, or dropping actual role assertions.

## All Twelve Authorization Blockers

One common mechanical root cause, G1: missing positive/scope-read evidence production plus the same denial-oriented presence predicate. All 12 callbacks completed their assertions; all their 840 top-level HTTP responses are 200. The table distinguishes business semantics within that one mechanism.

`L` below means login username/role was asserted by the frozen login mapping and returned in actual responses. It is source/trace-supported identity, not an explicit per-request serialized session proof. `/me` counts add observations but do not change the checker outcome. Every row expected AUTHORIZATION in addition to its other listed evidence.

| Obligation / requirement | Authorization type and behavior executed | HTTP / readbacks / me | Actor evidence | Extra evidence expected | Root / native owner |
| --- | --- | --- | --- | --- | --- |
| ACC-007 / REQ-003 | Positive all-role catalog and details | 92 / 46 / 0 | L: employee1, manager, admin | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |
| ACC-023 / REQ-010 | Positive scoped read with exclusion: own records and filtered sets | 58 / 29 / 4 | L: four employees, admin baseline | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |
| ACC-025 / REQ-011 | Positive own-detail history; foreign access is ACC-026 | 32 / 16 / 0 | L: four employees | AUTHORIZATION + persistence | G1 / ACCEPTANCE_ADAPTER |
| ACC-028 / REQ-012 | Positive management-wide list/filter | 30 / 15 / 2 | L: manager/admin | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |
| ACC-029 / REQ-013 | Positive approve PENDING, read APPROVED and asset/other-record effects | 112 / 48 / 2 | L: manager/admin actions, employees for setup | AUTHORIZATION + persistence/effects | G1 / ACCEPTANCE_ADAPTER |
| ACC-034 / REQ-015 | Positive permission to perform business rejection, not HTTP denial | 114 / 50 / 4 | L: manager/admin actions, employees for setup | AUTHORIZATION + persistence/effects | G1 / ACCEPTANCE_ADAPTER |
| ACC-036 / REQ-016 | Positive issue approved loan, read BORROWED | 95 / 42 / 4 | L: manager/admin actions, employee setup | AUTHORIZATION + persistence/effects | G1 / ACCEPTANCE_ADAPTER |
| ACC-038 / REQ-017 | Positive return, read RETURNED/AVAILABLE and overdue decrement | 152 / 69 / 7 | L: manager/admin actions, employee setup | AUTHORIZATION + persistence/effects | G1 / ACCEPTANCE_ADAPTER |
| ACC-058 / REQ-023 | Positive admin state maintenance | 35 / 14 / 0 | L: admin action, employee setup | AUTHORIZATION + persistence/effects | G1 / ACCEPTANCE_ADAPTER |
| ACC-062 / REQ-025 | Own-scope counts compared with saved rows | 48 / 24 / 0 | L: four employees; admin metadata lookup | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |
| ACC-063 / REQ-025 | Own-scope recent-five ordering compared with saved rows | 48 / 24 / 0 | L: four employees; admin metadata lookup | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |
| ACC-064 / REQ-025 | Management-wide counts compared with saved rows | 24 / 12 / 0 | L: manager/admin | AUTHORIZATION; API only | G1 / ACCEPTANCE_ADAPTER |

No row is a forbidden-action test expecting HTTP denial. ACC-023's non-disclosure property is proven by allowed-response membership comparisons, not by requiring an error response. This does not prove the generated callback completely covers every business edge case: for example, some dashboard comparisons use the same role-filtered application endpoint as their baseline. Keep assertion-coverage confidence separate from the deterministic G1 failure.

## Four HTTP Blockers

The required observations are useful demo checks, not pointless API obligations: inventory content, working role accounts, linked representative workflow states, and repeatable fresh deployment directly affect presentability. They legitimately use API observations and lifecycle receipts. Requiring a new direct request in every consumer is not useful when a verified current-instance producer already captured the correct initial state.

The binding capability `initial` maps to LIFECYCLE/bootstrap. The read-only `baseline` callback performs real API checks. `initial(c)` consumes the receipt, checks PASS, then inspects its actual assets, applications, metadata and account responses and asserts the frozen content constraints. It does not accept lifecycle startup alone as seed proof.

| Obligation | Actual production and evidence | Why current checker blocks |
| --- | --- | --- |
| ACC-070 / REQ-027 | Executes replaceRuntime; receives completed fresh startup; initial handle contains 20 HTTP interactions including 10 GET observations and 10 logins | Consumer top-level httpInteractions is empty; checker ignores handle.value.httpInteractions |
| ACC-071 / REQ-028 | Consumes same current-instance baseline; six /api/auth/me responses prove account identities/roles | Same top-level-only count |
| ACC-072 / REQ-028 | Consumes same baseline; assets/applications/meta support relational seed/state assertions | Same top-level-only count |
| ACC-073 / REQ-029 | Asserts first baseline, executes another fresh replacement, asserts a new baseline; two separately scoped sets of 20 interactions | Same top-level-only count, despite both actual deployments' evidence |

Each bootstrap receipt contains GET `/api/assets` once, `/api/auth/me` six times, `/api/applications` twice and `/api/meta` once, plus ten login requests. For ACC-070/071/072 and ACC-073's first baseline: runtime `bb_acceptance_fbca083b34874aa1b805`, evidence scope `05ed43977c2143a189a1f799a13903a4`. ACC-073's second baseline: runtime `bb_acceptance_1dad783323884c1faba6`, scope `b858a0efff024946831d49320c963d2c`. The first baseline is historical evidence for the first deployment, not reused as proof for the second.

No required producer was absent and no pending action prevented these callbacks. `ExecutionContext` verifies binding/plan/runtime/scope identity; the resolver records LIFECYCLE provenance and receipt hashes. `ctx.evidence.require` adds the handle to readBack, not the consumer's top-level HTTP list. [backend_acceptance.py:193](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py:193) counts only top-level interactions. Evidence was not lost on disk; it is invisible to the final consumer contract.

Classification: **EVIDENCE_ROUTING_LOSS at the completeness-consumer boundary**, specifically failure to recognize an approved nested observation representation. Corrective owner FRAMEWORK; historical owner ACCEPTANCE_ADAPTER. The capability declaration and lifecycle producers work here. The old metric's 45 executed obligations counts top-level HTTP only: these four callbacks also ran and asserted host evidence, so that metric understates actual behavior execution. Do not change its historical value.

## ACC-074 Negative Behavior

The frozen REQ-029 property is `普通重启不重复插入种子数据，用户修改保持保留。` The model marked PROPERTY + PERSISTENCE + negativeCaseType NEGATIVE_BEHAVIOR. The compiler translated that to a required NEGATIVE token. Negation in a preservation property is not the same thing as a rejected request.

The callback creates a new asset, saves the name `重启后保留的中文修改`, verifies write/readback, snapshots all assets/applications, performs a real backend restart, checks the lifecycle receipt, then compares the post-restart snapshot with the pre-restart snapshot. Fifteen direct HTTP responses are all 200; eight readback entries include before/after data and the restart receipt. The lifecycle evidence belongs to scope `b4db4a44bb674a8db5629c38cf020b52` on project `bb_acceptance_1dad783323884c1faba6`.

The actual required proof is stable identities/cardinality/content and retained edits across an ordinary restart. Error feedback or 4xx/5xx is not expected. `has_negative` nevertheless requires a truthy evidence.negative or any status >=400. The runtime emits negative automatically only from errors, or from explicit UI observation. The preservation equality assertions therefore finish successfully and then become BLOCKED.

Classification: **CHECKER_REQUIREMENT_WRONG** for this observation kind, with **EVIDENCE_PRODUCER_INCOMPLETE** for an unchanged-state assertion. The assertion is valuable; the universal rejection-shaped extra condition is not. Conversely, a real forbidden mutation still needs a correlated denied operation and no-side-effect proof. Removing all negative checks would be incorrect.

## Who Is The Judge?

| Component | Purpose / authority | Inputs -> outputs | Block? / PASS? | AI or deterministic |
| --- | --- | --- | --- | --- |
| Acceptance compiler | Defines frozen facts and evidence needs | Resolved requirements -> plan/coverage | Freeze gate / compilation PASS only | AI interpretation; deterministic schema/mapping |
| Binding author | Technical binding plus business oracle implementation | Plan + generated source -> callbacks | Missing binding can block / cannot emit native verdict | AI-authored, then frozen |
| JS binding callback | Executes domain-specific comparisons and workflow setup | Observations -> check/equal assertions | Throws failures / satisfying assertions enables case PASS | AI-authored code, deterministic at execution |
| Fixed Node runtime | Owns observation and assertion execution | Callback + runtime -> receipts/verdict | Yes / yes, default PASS after guards | Deterministic |
| Evidence resolver | Capability availability and provenance | Frozen needs + producers -> scoped handle | Yes / availability is not business PASS | Deterministic |
| Native completeness checker | Evidence-shape sufficiency | Frozen tokens + result -> checked result | Yes / retains eligible PASS | Deterministic |
| Python adapter wrapper | Transport plus verdict rewriting | Node result + native checker -> persisted payload | Yes / wrapper process success is separate | Deterministic |
| Stage aggregation | Counts obligation statuses | Rows -> stage result | Yes / stage PASS | Deterministic |
| Findings/repair router | Failure ownership and budget | Non-PASS rows -> repairable/nonrepairable findings | Yes / routing PASS is not acceptance | Deterministic |
| Acceptance revalidator | Sequential stage execution | Runtime/bindings/findings -> next stage or return | Yes / aggregate result | Deterministic |
| Visual evaluator | Objective geometry, clipping, overlap, network/console findings | Real page measurements -> layout result | Yes / geometry result | Deterministic, not an AI image judge |

A. Enough evidence: native API/browser validators, plus upstream resolver/host structural checks.

B. Business passed: the frozen AI-authored JS assertions, enforced by host check/equal, then accepted only if the native completeness checker permits it. There is no independent AI judge interpreting the expectedResult during execution.

C. Business failed: false real-observation assertions and host browser/runtime checks produce customer failure; an evidence capture failure can replace that verdict in runCase, another reason to retain separate outcomes.

D. Obligation blocked: missing callbacks/capabilities/host resources or the Python wrapper's incomplete-PASS conversion.

E. Stage stops: timeout/transport/boundary errors may terminate a stage invocation; ordinary per-case faults are caught and the Node loop continues. All 49 API callbacks ran. Aggregation marks the stage BLOCKED; this is different from a prematurely terminated API loop.

F. Stage 4/5 proceed: RealAcceptanceRevalidator's owner checks, not the frozen plan's business prerequisites or the capability graph.

Checker Is AI-Driven = NO, for runtime judgment. But oracle semantics and bindings are AI-authored. Deterministic execution does not establish that an AI-authored assertion is non-tautological or complete. Authority is fragmented, and the same outcome is checked/reclassified in more than one place.

## Continuation And Dependency Audit

Actual chain: Stage 3 emits 17 ACCEPTANCE_ADAPTER findings -> collect_findings -> owner is outside REPAIRABLE_OWNERS -> [early return at acceptance_revalidation.py:166](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_revalidation.py:166) -> no state reset -> Stage 4 and Stage 5 remain NOT_REACHED. The second gate before visual behaves similarly. It already permits customer-owned FAIL, so Stage 5 does not literally require all Stage 4 success; it requires successful state isolation and no nonrepairable findings in the accumulated list.

This is inconsistent with the capability model: [completion_first.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/completion_first.py:20) makes browser/visual depend on frontend runtime and frozen acceptance, not API PASS. The production graph wraps all three inside RealAcceptance, so the outer scheduler cannot continue their independent substeps. Delivery remains independently reachable, which is why the overall policy is partially implemented even though this particular gate violates it.

### All 31 Browser Obligations

The dependency question is whether Stage 3 must have a successful acceptance verdict, not whether the browser app uses backend services. The plan has business preconditions, not explicit Stage 3-result dependencies. Frozen browser callbacks log in, inspect data and create their own fixtures; reset uses owned replacement and baseline verification. None reads Stage 3 verdicts as evidence.

| Group / all obligation IDs | Count | Actual prerequisite, independent of Stage 3 judgment |
| --- | --- | --- |
| Login/nav: 002,003,005,006 | 4 | Working frontend/auth; establish login/logout in case |
| Catalog: 008,010,011,013,014 | 5 | Logged-in actor and seeded catalog; filters/navigation in case |
| Borrow/workflow: 017,019,020,024,030,033,037,044,080 | 9 | Current assets/loans; callbacks establish fixtures or read seed. Approved/issued/overdue state is a business dependency, not an API verdict dependency |
| Asset administration: 051,054,055,061 | 4 | Admin/manager sessions and case-local asset setup |
| Dashboard: 065,066,067,068 | 4 | Role data, empty-state account or locally established changes |
| Operating instructions: 075 | 1 | Hashed README and working demo accounts; browser modality is arguably unnecessary for document content |
| Chinese/responsive/assets: 076,077,078,079 | 4 | Served UI, viewport measurements and conditional image/provenance facts |

Browser Obligations Truly Dependent On Stage 3 = 0

Browser Obligations Independent Of Stage 3 = 31

Browser Obligations Unclear = 0

These are dependency-analysis counts, not a promise all 31 can pass. Applicability of ACC-078 is conditional on using images; NOT_PRESENT must be reconciled with observed asset use, not presumed PASS. Its frozen callback currently throws on NOT_PRESENT even though the requirement is conditional. That is a static risk, not a newly executed failure. Other callbacks have customer/control defects already observed during binding validation. All still remain independent of the blocked Stage 3 verdict.

Current Stage3-to-Stage4 Gate Violates Completion-First = YES. Framework-wide completion-first implementation = PARTIAL because delivery proceeds but acceptance subcapabilities do not.

Allow Stage 4 when its source identity, runtime, binding and reset/clean-state prerequisites are valid. If reset fails, block only workflows whose state cannot be established safely; do not silently run stateful checks against contaminated state. Allow Stage 5 when relevant views can be reached and captured with known state, not only after functional success. A failed business workflow can leave other views available for visual inspection.

## Structural Debt And Reliability

| Rank | Design debt | Future blocker probability / completion impact / complexity and maintenance |
| --- | --- | --- |
| 1 | One owner gate controls API-to-browser-to-visual progression; a second mixed-owner gate controls repair | High / suppresses whole useful branches / small code, disproportionate coupling |
| 2 | Producer handles and consumer completeness use incompatible evidence representations | High / real observations become unverified/blocked / each new producer risks another special bridge |
| 3 | Authorization boolean and generic negative category collapse allowed access, denied access, scoped visibility and preservation | High / legitimate cases rejected; irrelevant error may satisfy marker / brittle many-to-one semantics |
| 4 | Wrapper invokes checker, rewrites result, aggregator checks again; owner sets and verdict rules differ by mode | High / loses successful assertion outcome and obscures causal owner / duplicated policy maintenance |
| 5 | Host binding readiness overlaps full business acceptance without joining its findings into the canonical finding lifecycle | Demonstrated / three customer findings stranded before Stage 4 / duplicate expensive workflows and two result authorities |
| 6 | Binding author owns role verification, side-effect assertion scaffolding, lifecycle receipt consumption and rich workflow setup as well as domain mappings | Medium-high / repeated model integration errors and over-coupled helpers / large callbacks; source-derived oracle risks |
| 7 | Three competing orchestration views: coarse artifact graph, capability dependency policy and hand-written stage sequence | Medium-high / declared completion policy differs from actual dispatch / hard to validate end-to-end with component mocks |
| 8 | Counters measure top-level HTTP and aggregate stage status, not behavior execution plus proof completeness | Demonstrated / hides useful execution and dropped findings / misleading optimization target |

Current Acceptance Architecture Complexity = HIGH. Current Patch-Hell Risk = HIGH. This is a structural assessment, not a measured probability across all future domains.

The existing [routing limitation inventory](/Users/liuchenghan/Developer/canonical-business-template-blackbox/EVIDENCE_ROUTING_LIMITATION_INVENTORY.md) documents earlier bootstrap/document/viewport/assets producer failures. The subsequent [capability/freshness review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/FINAL_EVIDENCE_CAPABILITY_AND_RESTORE_SIMPLICITY_REVIEW.md) explains the scoped handle mechanism. Those mechanisms solved real issues and should retain their ownership/freshness protections. The current run shows that approved producer representations still do not compose with the final native checker. The evidence supports accumulated cross-layer policy debt, not deleting all runtime provenance as needless ceremony.

The 631-pass regression result is compatible with this failure: component tests exercise valid capabilities but often add direct HTTP in the consumer, masking nested-only receipt rejection. The authorization test named `test_authorization_pass_requires_allow_or_deny_evidence` actually rejects a 200 case for an unauthorized-action obligation; it does not prove a positive role action works through the full host path. More primitive coverage is not the main need; representative producer-to-consumer-to-continuation contract tests are.

### Product Evaluation

| Goal | Evidence-based assessment |
| --- | --- |
| Generate usable demo | Promising: one inspectable Chinese Java/Spring artifact with real data. One run cannot establish a success probability |
| Keep running through local defects | Mixed: API cases and delivery continue, independent browser/visual and mixed-owner repairs do not |
| Repair obvious customer bugs | Demonstrated for Compose binding with real revalidation; prevented from observing/repairing later UI defects |
| Execute API/browser checks | API and pre-freeze Playwright work; dedicated browser reach is zero in this run despite working host runtime |
| Avoid false blockers | Poor at contract boundaries: all 17 current blockers are evidence-contract mismatches, not demonstrated customer assertion failures |
| Reach delivery | Demonstrated and valuable; produced versus verified distinction should remain |
| Expose defects truthfully | Native statuses are conservative, but loss of assertion outcomes and unpromoted host findings require forensic effort |

False BLOCKED is expensive here: 31 browser obligations and dedicated Visual QA never run, and three pre-freeze customer observations do not enter ordinary repair. Missing proof is not proof of wrong behavior. Current case labels generally distinguish this, but owner-driven scheduling turns uncertain proof into broad execution impossibility. The remedy is not optimistic PASS; it is continuing safe independent execution while keeping uncertainty visible.

The product should sit nearer behavior-first demo validation than evidence-complete formal acceptance, with strict evidence for critical claims. A 95%-working demo can be useful with disclosed defects; that does not make its full acceptance 100%. Authorization denial, foreign-record confidentiality, persistence across restart and no unauthorized side effects must keep their actual frozen predicates and required causal observations. Secondary screenshots or duplicated metadata must not veto unrelated cases.

## Architecture Options

| Dimension | A: minimum correction | B: bounded subsystem redesign (chosen) | C: larger unified validation rearchitecture |
| --- | --- | --- | --- |
| Mechanism | Add positive-auth and unchanged-state receipts; recognize scoped nested HTTP; remove blanket owner returns | Normalize observation/assertion receipts once; one judgment policy; decouple execution prerequisites, findings and repair eligibility | Replace stage-centric acceptance with one general scenario/workflow engine and graph |
| Modules | adapter_runner, adapter_runtime, backend checker, acceptance_revalidation, repair router, focused tests | Same acceptance modules plus browser/visual consumers, findings aggregation and canonical graph integration; preserve runtime ownership/providers | Rewrite acceptance compiler/binding interfaces, scheduling and result contracts across the framework |
| Remove | Three incorrect checks/gates; little duplication | Double completeness judgment, automatic status-to-evidence shortcuts, blanket owner gates, duplicate pre-freeze business pass/fail authority | Stage-specific runners/manifest distinctions and much existing pipeline structure |
| Retain | Almost all current architecture | Frozen requirements/assertions, ordinary JS technical bindings, real HTTP/Playwright, hooks, scoped lifecycle producers, two-round budget, delivery/restore | Core product invariants but substantial interface replacement |
| Conceptual complexity | Low patch size; high residual coupling | Medium transition, lower steady state; two consolidated concepts, no navigation DSL | High transition; possible lower eventual structure, but unproven |
| Expected improvement | Likely unblocks these patterns; next evidence type still risks mismatch | Highest supported reliability benefit: independent execution plus reusable evidence contracts | Potentially broad, but no evidence a full workflow engine is necessary |
| Regression risk | Medium: small changes can loosen security or accept stale nested evidence | Medium-high, bounded by compatibility fixtures and versioned launch boundary | High across generation, authoring, acceptance and delivery |
| Migration difficulty | Low-medium | Medium; introduce for new lineages, retain immutable legacy reader | High; substantial rewiring and retraining of binding/prompt assumptions |
| Historical truth | Keep files/verdicts unchanged | Preserve original hashes/verdicts; new versioned engine only for future runs | Possible but requires extensive legacy support |
| Patch-hell reduction | Limited | Material; expected HIGH -> MEDIUM, subject to live measurement | Uncertain; risks a new custom execution DSL and larger maintenance surface |

Choose B. A is a useful implementation slice but insufficient as the architectural direction; adding fields while retaining multiple judging/scheduling authorities recreates the failure mode. C is not justified by evidence from a functioning generator/runtime/delivery stack. B addresses the recurring integration problem without expanding the system into a generic workflow interpreter.

## Target Architecture

Frozen requirement and business predicate -> source-backed technical callback -> real behavior execution -> one normalized, scoped case receipt -> deterministic assertion/evidence judgment -> independent continuation and bounded customer repair -> delivery with truthful findings.

Keep API/browser/visual as execution capabilities and reporting views, not mandatory success phases. Preserve the existing artifact graph as the scheduling authority; make actual acceptance prerequisites visible there or in one subordinate capability dispatcher, not both plus ad hoc owner gates. Do not build another route/selector/login DSL.

### Remove And Consolidate

Components/Concepts Proposed For Removal = blanket stage-level nonrepairable-owner returns; mixed-owner repair veto; repeated completeness verdict rewriting; error-status-only authorization/negative proof shortcuts; separate broad pre-freeze business acceptance authority.

Components/Concepts Proposed For Consolidation = direct and producer-derived observations; native API/browser evidence judgments; owner classification and finding aggregation; host readiness/acceptance finding lifecycle; acceptance dependency scheduling.

New Core Concepts Required = one normalized case receipt; orthogonal execution and judgment state. These replace existing overlapping representations and overloaded statuses rather than adding a parallel framework.

A receipt should retain source/plan/binding/runtime/scope identities, observation IDs and provenance, actor/session association without credentials, target action, observed response/state, and assertion outcomes linked to those observations. Existing capability handles can reference normalized observations; do not recursively trust any arbitrary nested JSON. Each embedded receipt must come from a declared trusted producer with matching identities and correct observation-time scope. Before/after deployment evidence keeps separate scoped identities; never flatten it into a fictitious current deployment.

The host should own transport/session receipts, identity association, correlation of readbacks and changes, lifecycle provenance, and recording of assertions. Customer-specific callbacks still own which login maps to which role, which operation is allowed, what fields/states mean, and which side effects must or must not occur. These business truths cannot safely be inferred from the generated implementation. This reduces generic glue in AI output without turning the host into a business rules engine.

Positive authorization requires an authenticated intended principal and the allowed target behavior. Negative authorization requires that principal's forbidden target operation to be denied without prohibited disclosures/effects. Scoped reads use response-set exclusion. Preservation uses before/after equality across a verified lifecycle operation. A generic error response alone is not sufficient; a 500 is not proof of a correct business rejection. No synthetic flags, irrelevant denial calls or post-outcome oracle edits.

### Status And Repair Policy

Do not create six unrelated status machines. Store two dimensions: execution (EXECUTED, BLOCKED_DEPENDENCY, FRAMEWORK_ERROR) and judgment (PASS, FAIL, UNVERIFIED). DEGRADED describes overall useful delivery/confidence, not a replacement business verdict. Existing PASS/FAIL/BLOCKED export can remain a documented compatibility projection.

PASS requires the frozen predicate's essential proof. FAIL preserves an observed violated assertion even if secondary capture later fails. UNVERIFIED means execution occurred but an essential claim cannot be established. Missing optional diagnostic evidence becomes a confidence finding, not a fabricated PASS for a missing critical claim. Failed capture is a separate diagnostic outcome, not permission to overwrite the customer's actual assertion failure.

Schedule by required resource/state availability. A local UNVERIFIED or adapter error does not globally stop unrelated views. Immutable-boundary violations, unsafe mutations, absent runtime and genuinely unavailable state are valid scoped stops. Stage 4 starts from verified clean state. Stage 5 captures reachable views independent of functional verdicts; inaccessible views retain explicit blocked accounting.

Select CUSTOMER + repairable findings individually, even when unrelated evidence/framework findings coexist, provided source, oracle and validation integrity remain trustworthy. Do not spend customer budget fixing host evidence. If the framework fault corrupts validation trust for a specific finding, defer that repair, not all repairs. Retain the shared maximum of two real rounds and real rebuild/reset/revalidation after each.

Narrow host readiness to technical availability and hook/binding compatibility. Prefer moving its substantial business workflows into ordinary acceptance. Until removed, publish its observed failures once into a unified finding lifecycle with source/runtime identity; revalidate them on the clean acceptance runtime rather than treating old observations as current proof. The three hidden-hook/approval-feedback observations must not disappear merely because binding structure was PASS.

### Protected Invariants

Requirements traceability, pre-generation assumptions freeze, one generation plus bounded repair, real HTTP and browser observation, zero synthetic PASS, stable hooks, immutable oracle truth after output, scoped cleanup, safe delivery with findings, and fresh restore all remain. No domain/language/container special cases. No model is authorized to infer expected behavior from what the app happens to do.

## Engineering And Measurement

Recommended Next Engineering Phase = IMPLEMENT_BOUNDED_BEHAVIOR_FIRST_ACCEPTANCE_REDESIGN

Implement B in bounded slices with a versioned new-lineage entry point: define the one receipt/judgment contract and full-path fixtures first; normalize host producers/consumers; replace coarse owner gates with capability prerequisites; consolidate readiness findings and mixed-owner repair routing. Remove old policy paths as each slice replaces them, not a permanent parallel mode matrix. Preserve historical results byte-for-byte; do not rerun this customer to improve its benchmark record.

Required regression scenarios: positive role action with real login and zero errors; authenticated forbidden mutation with unchanged state; successful scoped read excluding other users; wrong-role login; unrelated 401/500 not counting as target proof; current scoped bootstrap-only HTTP; stale/cross-binding forged handles rejected; before/after two deployments; restart no-duplication/retained edits; failed assertion plus capture failure; Stage 3 local adapter failure with independent browser/visual execution; reset failure blocking only dependent cases; mixed customer/adapter findings spending budget only on verified customer defects; host-validation findings not dropped; delivery/restore preserving identity with incomplete acceptance. Use generic fixtures, not ACC IDs or this domain in production rules.

The test gap is composition, so require actual producer -> fixed host -> final native judgment -> continuation tests, not only a resolver PASS or mocked all-green canonical service. Then full regression/build/repository gates precede one fresh live measurement.

Recommended Next Live Measurement After Engineering = RUN_SINGLE_SYSTEM_CANONICAL_RELIABILITY_E2E

Use one new approved-requirements system, same product constraints, frozen new framework version, at most two repairs, real independent API/browser/visual reach, safe delivery and fresh restore. Do not start a multi-domain campaign until this narrower reach/repair behavior is observed. Neither engineering nor that measurement is executed in this task.

### Primary Metrics

Primary north star: presentable runnable artifact delivered and freshly restored per approved attempt, with explicit core-workflow execution reach and findings. Delivery alone is insufficient if only a login smoke works; require the declared core demo workflows to have been exercised and show exactly which remain defective or unverified.

Track generation success/attempts; independently runnable artifact rate; API and browser obligations executed/applicable; visual view reach; verified customer repair recovery/findings attempted; delivery produced/attempts; fresh restore passed/deliveries attempted; and independently reviewed false-block rate. Distinguish actual top-level transport, reused valid observations and genuinely not executed. Report full acceptance as a secondary quality metric, with denominators including all required applicable obligations and no dropped blockers. Also track framework-caused unreached branches, severe authorization defects, unresolved core-workflow defects, repair budget use and wall-clock time.

A false-block label requires adjudication against actual evidence, not merely a model declaring its own test unnecessary. Do not turn the observed 17/49 contract mismatches into an estimated failure probability for future domains. This review establishes mechanisms and one run's impact, not a statistically measured completion improvement.

## Preservation And Close

Only this report and the requested machine result are created. A read-only repository fingerprint covers 12,510 tracked/untracked files, excluding the two new outputs. Baseline SHA-256 is `a559db566dc55410f13652d88900e6826cdae7f2f9a206f7fb65161c7c8ad8ff`; the final comparison is recorded in the machine result. Existing dirty worktree changes are not attributed to this task. Customer source identity is checked against the preserved native delivery source hash. No acceptance executable is invoked by this review.

Framework Functional Changes = 0

Acceptance Truth Changes = 0

Historical Customer/Binding Changes = 0

New Benchmark Started = NO

Recommended Optimization Target = STABLE_USABLE_DEMO_COMPLETION

Perfect Acceptance Required For Useful Demo = NO

Failures Must Remain Truthfully Reported = YES

Real Behavior Execution Preferred Over Formal NOT_REACHED When Safe = YES

The engineering recommendation follows the rule: a real executed behavior with imperfect secondary evidence is usually more useful than formal NOT_REACHED, provided uncertainty is explicit. It does not relax security-critical negative behavior or claim this historical customer fully passed.

ACCEPTANCE ARCHITECTURE RELIABILITY REVIEW COMPLETE
