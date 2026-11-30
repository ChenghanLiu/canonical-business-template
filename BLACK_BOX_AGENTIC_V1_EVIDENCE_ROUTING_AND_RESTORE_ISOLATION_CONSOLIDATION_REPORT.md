# Evidence Routing and Restore Isolation Consolidation

Task: CONSOLIDATE_EVIDENCE_ROUTING_AND_PROVE_RESTORE_RUNTIME_ISOLATION
Mode: BOUNDED_ARCHITECTURAL_HARDENING
Date: 2026-09-07
Verdict: INCOMPLETE

## Outcome

Implemented one declared runtime evidence model with deterministic host resolution. Four of the five evidence-access limitations now have working generic producers. The lifecycle limitation is partially resolved: documents, initial bootstrap, restart and reset/clean-state receipts are accessible, but no repeated fresh-deployment receipt exists inside the active acceptance case. That absence is deliberately BLOCKED, not replaced with restart evidence.

Final framework gate: 609 PASS, 0 FAIL, 0 ERROR, 1 existing opt-in SKIP (610 invoked). Maven test/package each pass 26 tests. Frontend build, Python/Node syntax, git diff --check and git fsck --full pass.

Both live restore proofs remain BLOCKED_ENVIRONMENT. Docker's daemon interface is unresponsive independently of the framework. No real restore fixture containers started. No new benchmark, generation, campaign or delivery was run.

## Inventory Before Production Edits

The [inventory](/Users/liuchenghan/Developer/canonical-business-template-blackbox/EVIDENCE_ROUTING_LIMITATION_INVENTORY.md) was written before production changes. It explicitly identifies producer, consumer, evidence type, capability, current path, failure, owner, modality and issue class for all five cases.

| Historical pattern | New shared evidence path | Scope of proof / remaining limit |
| --- | --- | --- |
| ACC-028 / REQ-028, fresh initialization | Required LIFECYCLE/bootstrap receipt produced before acceptance on an initial owned runtime | Passing real API observations retained; no late backfill; no fixture creation to manufacture seed data |
| ACC-030 / REQ-030, repeat deployment and documentation | DOCUMENT plus LIFECYCLE receipts | Document/restart/reset access works. Repeated fresh deployment is still unavailable, and is not declared equivalent to restart/reset |
| ACC-031 / REQ-031, README | DOCUMENT bounded read with actual content hash | No invented README HTTP route; wrong hash/escaping path remains binding-owned |
| ACC-032 / REQ-032, responsive evidence | BROWSER_MEASUREMENT using existing real Playwright capture | Real 390px viewport and screenshots; native Stage 4 workflows and Stage 5 evaluator remain required where frozen routing requires them |
| ACC-033 / REQ-033, assets | ASSETS using existing read-only localized/served verification | Actual local and served hashes; NOT_PRESENT and FAIL retained; no asset acquisition or synthetic provenance |

The original semantic fallback and frozen historical all-API routing were not changed. Providing an observation mechanism does not retroactively produce historical Stage 4/5 receipts or grant PASS to any historical obligation.

## Common Mechanism

Implementation:
- [evidence_resolver.cjs](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/evidence_resolver.cjs): one runtime-only resolver, declarations, dependencies, alternatives, immutable handles and primary/cascade failure identity.
- [adapter_runner.cjs](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runner.cjs): deterministic host observation producers, initial-boundary bootstrap handling, stable consumer identities across viewports and native evidence serialization.
- [adapter_runtime.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/adapter_runtime.py): bounded source-document observations, existing asset verification, owned lifecycle receipt authority and frozen identity binding.
- [binding contract](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/ACCEPTANCE_BINDINGS.md): author-facing declaration and producer contract loaded by the existing authoring prompt.

A frozen module declares capabilities and consumers. A capability names a host producer, evidence semantic identity, technical parameters and any prior action dependencies. A consumer declares its required/optional need and ordered, explicitly equivalent alternatives. The author still maps technical actions and frozen business assertions; it does not implement generic evidence discovery.

The seven producer identities are DOCUMENT, ASSETS, LIFECYCLE, ACTION_RESPONSE, HTTP_OBSERVATION, BROWSER_MEASUREMENT and DOM_VALUE. They are mechanism types, not a domain/case exception table. Request fields, JSON pointers and stable selectors are existing technical binding concepts, not a business/workflow DSL.

The resolver checks completed dependencies before producer invocation, returns an immutable handle with runtime identity and provenance, and retries no business action. A missing response field can select a declared Location-header follow-up GET on the same owned backend. Arbitrary undeclared alternatives and semantic mismatches are rejected.

Optional or unused initial capabilities do not force bootstrap. Initial bootstrap cannot depend on later business actions, mutate business fixtures, navigate a browser or restart its producer. Role authentication uses the existing frozen role mapping. Runtime state is shared by contexts wrapping that runtime, so a second wrapper cannot reset its initial-boundary status.

Lifecycle receipts include runtime identity, binding SHA-256 and Acceptance Plan hash. An old receipt is not accepted under a different frozen binding/plan. Named visual/validation consumers retain their declared identity rather than requiring one metadata alias per viewport.

DOCUMENT reads are bounded, customer-local and hash-bearing. DOM_VALUE uses existing hooks or technical input/select/textarea selectors; wrong control type remains binding-owned. Asset collection calls existing read-only validators; absent assets are an observed NOT_PRESENT, not fabricated images or proof of a required image.

## Ownership and Truth

No new global status enum was added. Unavailable required evidence uses existing non-repairable adapter ownership with structured BLOCKED_EVIDENCE_CAPABILITY detail. Shared absence records one primary failure and dependent/cascade records in native raw evidence.

Valid observed business assertion failure remains CUSTOMER_CODE / FAIL. Invalid technical binding remains adapter-owned. A host producer exception or malformed host envelope is FRAMEWORK. Optional absence yields null, not proof.

Capability handles supplement native evidence requirements; they do not replace HTTP observations, required side effects, real browser workflows, or the existing objective visual evaluator. Frozen acceptance business semantics remain authoritative. No semantic fallback, ambiguity policy, stable-hook contract or repair routing was redesigned.

The remaining repeated-fresh-deployment gap is generically solvable in principle but not implemented here. It would require an actual fresh-owned-deployment observation or legitimate later-stage evidence routing. This report does not claim it is impossible, domain-specific, or satisfied by a restart. The negative fixture is a passing test of truthful absence, not proof of fresh deployment.

## Simplicity

See [simplicity review](/Users/liuchenghan/Developer/canonical-business-template-blackbox/EVIDENCE_ROUTING_SIMPLICITY_REVIEW.md).

Five independently authored unsupported-evidence decisions can now use one shared resolver policy. New capability consumers require zero generic discovery algorithms. Historical callbacks remain unchanged.

Literal central-resolver branches increased from zero (component absent) to 18: 17 IfStatement nodes and one ConditionalExpression, measured using the existing Babel parser. This is added capability and validation, not literal branch-count reduction. The required decision-path reduction line therefore conservatively reports NO. The separate 5-to-1 policy metric must not be confused with AST counts.

No case-ID table, route-name exception list, label alias list, language rule or fixed-port fallback was added. New domains/languages using these observation mechanisms need different frozen bindings, not domain-specific framework code. A genuinely new observation mechanism may still need a generic producer.

## Restore and Docker

The existing OwnedAcceptanceRuntime remains the sole runtime authority: workspace, owned project identity, service configuration, resolved URLs, probes and cleanup. Restore port allocation continues to use Docker-assigned host ports and docker compose port. No production restore-port code or packaging semantics changed in this task. Container ports may remain fixed; mandatory fixed host bindings found in the restore production path: zero.

The [live fixture](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/tests/restore_isolation_live.py) now requires:
1. A controlled listener occupying host 8080. An unrelated existing owner is preserved rather than stopped.
2. Two concurrently running owned restore projects with four distinct resolved URLs.
3. Real readiness on those URLs.
4. One restore cleaned up while the other's backend/frontend remain reachable.
5. Cleanup scoped to each owned project.

The actual attempt stopped before creating the listener or containers because Docker preflight timed out. Static/mocked tests are not substituted for those live claims.

[Docker diagnosis](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/docker-preflight-diagnosis.json):
- docker context show/inspect: PASS; active endpoint is the Docker Desktop Unix socket.
- docker compose version: PASS, v2.39.2-desktop.1.
- docker version and docker info: time out after 15 seconds.
- Direct curl to /_ping on the same Unix socket: timeout after 5001 ms, zero bytes.
- Read-only Docker log tail ends with unfinished HEAD /_ping requests at 2026-09-07T13:52:45Z.
- Filesystem was at 100% reported capacity with roughly 338 MiB available; that is an environmental risk, not proof of Docker's internal cause.

Classification: unresponsive Docker Desktop daemon/socket path, ENVIRONMENT. No framework timeout, Compose invocation or ownership-cleanup defect was established. No timeout increase, Docker restart, global prune or unrelated cleanup was performed. The prior Python ENOSPC diagnosis was not reopened.

[Live result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/restore-live-result.json): BLOCKED, ENVIRONMENT, runtimeStarted=false.

## Focused and Full Verification

[Capability regressions](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/repair/tests/test_evidence_capabilities.py): 23 PASS. Coverage includes all five historical patterns, with the repeated-fresh-deployment portion correctly remaining unavailable.

Additional focused coverage: six restore/context contracts PASS; the existing environment/framework/adapter zero-repair-round test PASS. Existing binding runtime coverage is included in the passing full Stage 6 suite.

One focused regression initially failed in test_missing_host_library_is_environment_and_pure_check_needs_no_browser: JSONDecodeError: Extra data. The fixture assumed one output frame and did not acknowledge the new lifecycle-state control frame. Only its protocol harness was corrected, with explicit control/result sequence assertions. Browser-free inspection and ENVIRONMENT ownership for missing Playwright remain required.

The initial full run passed 605 tests with one existing skip. Subsequent optional/dependency/consumer-identity/type guards were covered by four additional tests, followed by a separate complete rerun. Earlier receipts were retained.

| Final suite | Invoked | Result |
| --- | ---: | --- |
| Stage 1 | 131 | PASS |
| Generation / Stage 2 | 220 | PASS |
| Stage 3 | 23 | PASS |
| Stage 4 | 28 | PASS |
| Stage 5 | 14 | PASS |
| Diversity | 8 | PASS |
| Stage 6 | 135 | PASS |
| Stage 7 | 51 | 50 PASS, 1 existing opt-in SKIP |
| Total | 610 | 609 PASS, 1 SKIP |

Maven test and Maven package: PASS, 26 tests each.
Frontend build: PASS.
Python AST and Node .cjs/.mjs syntax: PASS.
git diff --check and git fsck --full: PASS.
Final verification command duration total: 331.934 seconds.

[Final receipts and commands](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/final/verification-result.json); [prior full run](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/verification-result.json). No new skip was added. The separate mandatory live Docker gates remain blocked despite the green unit/regression gate.

## Historical Preservation

[Before](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/historical-before.json) and [after](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/evidence-consolidation-20260907/historical-after.json) snapshots match for:
- Historical smoke: 681 files.
- V4 evidence: 120 files.
- V3 evidence: 79 files.
- Historical customer source: 38 files.
- Historical restore source: 34 files.

Snapshots exclude .git, node_modules, target, dist and __pycache__. Smoke/customer/restore hashes also match the prior hardening task's snapshots. No historical bindings, frozen acceptance or result artifacts were rewritten.

Individual source hashes match the historical framework baseline for canonical_runner.py, canonical_services.py, artifact_contract.py, completion_first.py, hook_lookup.cjs, semantic_compiler.py, generation/demo_assets.py and repair/bounded_repair.py. Pre-existing dirty worktree changes were preserved. This pass did not change canonical architecture, persistent artifact contract, completion-first policy, stable hooks, semantic fallback, asset policy, delivery packaging semantics or the maximum two customer repair rounds.

## Completion Gate and Next Action

INCOMPLETE for two reasons:
1. The repeated-fresh-deployment portion of one evidence limitation still lacks its real producer/receipt.
2. Occupied-8080 and concurrent restore isolation lack real Docker proof.

Do not run customer E2E yet. Complete the remaining generic fresh-deployment evidence producer and, after Docker recovery, rerun only the restore isolation proofs. No new customer system or multi-domain campaign was started.

## Required Final Lines

The consumer/identity claims below describe the new declared-capability contract. Legacy historical callbacks are untouched. The five-pattern regression PASS includes a correct BLOCKED result for unavailable fresh-deployment evidence; it does not mean all five limitations are resolved.

```text
Evidence Routing Model = DECLARED_CAPABILITIES + DETERMINISTIC_RESOLUTION
Evidence Consumers Implement Generic Lookup Algorithms = NO
Evidence Producers Have Explicit Capability Identity = YES
Premature Evidence Lookup Structurally Prevented = YES
Exact Visible Label Is Primary Evidence Identity = NO
Declared Equivalent Evidence Routes Supported = YES
Synthetic Evidence Used To Force PASS = NO
Primary/Cascade Evidence Failure Separation = YES
Historical Evidence-Routing Limitations Before = 5
Historical Evidence-Routing Limitations Resolved = 4
Historical Evidence-Routing Limitations Remaining = 1
Remaining Limitations Require Domain-Specific Rules = NO
Patch-Case Table Added = NO
Domain-Specific Evidence Rules Added = 0
Language-Specific Evidence Rules Added = 0
Training-System-Specific Rules Added = 0
Generic Evidence Routing Decision Paths Reduced = NO
New Domain Requires Framework Evidence-Routing Code = NO
Restore Runtime Authority = RUN_OWNED_RUNTIME_CONTEXT
Fresh Restore Requires Host Port 8080 = NO
Fixed Host Port Assumptions Remaining = 0
Port 8080 Occupied Live Restore = BLOCKED_ENVIRONMENT
Concurrent Restore Isolation Live Proof = BLOCKED_ENVIRONMENT
Restore URL Consumers Use Shared Runtime Context = YES
Restore Cleanup Is Ownership-Scoped = YES
Previous Docker Preflight Timeout Root Cause = Unresponsive Docker Desktop daemon/socket; internal cause unproven
Docker Preflight Framework Fix Required = NO
Docker Preflight Framework Fix Implemented = NO
Live Restore Claims Proven = NO
Canonical Orchestrator Changed = NO
Artifact Contract Changed = NO
Stable Hook Architecture Changed = NO
Completion-First Policy Changed = NO
Stage 6 Maximum Repair Rounds = 2
Acceptance Truth Changed = NO
Historical Customer/Binding Evidence Changed = NO
New Customer Benchmark Started = NO
Five Historical Evidence Limitation Regressions = PASS
Premature Lookup Regression = PASS
Declared Evidence Alternative Regression = PASS
No-Evidence Truthful Block Regression = PASS
Primary/Cascade Classification Regression = PASS
Binding Does Not Consume Repair Budget Regression = PASS
Occupied 8080 Live Restore Regression = BLOCKED_ENVIRONMENT
Concurrent Restore Live Regression = BLOCKED_ENVIRONMENT
Full Regression = PASS
Regression Tests Passed = 609
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

EVIDENCE ROUTING + RESTORE ISOLATION CONSOLIDATION INCOMPLETE
