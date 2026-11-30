# Final Evidence Capability and Restore Proof

Task: CLOSE_LAST_EVIDENCE_CAPABILITY_GAP_AND_PROVE_RESTORE_ISOLATION

Verdict: INCOMPLETE. The remaining capability gap is implemented and tested;
actual Docker restore isolation is still blocked by an unresponsive daemon.
No customer benchmark or whole-app generation was started.

## Diagnosis

The historical inventory identifies ACC-030 / REQ-030 as requiring repeated
fresh bootstrap, restart persistence and reset documentation. Those are distinct
observations. Its exact remaining producer was an owned new deployment followed
by the frozen bootstrap callback's real API observations. Its consumer is the
repeatable-bootstrap assertion. The required capabilities are a completed owned
replacement receipt and a bootstrap observation of that current deployment.

Root cause: MISSING_PRODUCER_LIFECYCLE. The previous runtime offered start,
restart and cleanup, but no executing-binding replacement boundary. Declared
routing could not invent the missing producer. Project identity also survives
restart and was insufficient to invalidate instance-derived observations.

Evidence becomes available only after owned cleanup, new deployment startup,
readiness, and passing read-only bootstrap observations. New deployment changes
resource ownership and the initialization boundary; restart preserves business
state and cannot substitute. Bootstrap failures remain failures, not forced seeds.

Pre-edit diagnosis: requirement-workflow/runs/final-evidence-restore-proof-20260908/lifecycle-diagnosis.md.
Historical inventory and all historical acceptance evidence remain unchanged.

## Bounded Implementation

One lifecycle dimension, `evidenceScopeId`, now binds observations to the owner.
The scope rotates before start, restart, cleanup and replacement, including failed
operations. An already-created deployment cannot call start again and claim a
new initialization boundary over existing volumes.

`ctx.replaceRuntime()` uses the existing owned runtime to clean up its own
project, allocate a new project identity, and start the same source with new owned
volumes and resolved URLs. Cleanup failure prevents successor startup. Successful
cleanup evidence survives failed successor startup. This is explicit lifecycle
execution, not a hidden action retry by the evidence resolver.

`LIFECYCLE/replaceRuntime` exposes the actual receipt. `LIFECYCLE/bootstrap`
re-observes the current deployment through the existing frozen callback before
business mutation. An ordinary restart does not reopen that boundary. Existing
bootstrap receipts may be reused only in their matching scope, binding and plan.
The callback cannot create seeds, navigate a browser, restart, replace or recurse
into itself. It remains an API producer even when its consumer is a browser case;
the outer browser case still must navigate and satisfy native browser acceptance.

Resolver-produced handles and retained nested objects reject stale access.
Current-scope envelopes are mandatory on the production path. Mismatched evidence
or a scope change during production remains BLOCKED. There is no fallback to an
old deployment. Immutable serialized audit snapshots preserve historical facts;
they are not importable current producer receipts. Sessions, browser contexts,
action responses and dependency state are cleared at scope transitions. Failure
correlation includes scope and retains primary/cascade accounting.

Changed production files in this task: acceptance_runtime.py, adapter_runtime.py,
adapter_runner.cjs and evidence_resolver.cjs. Documentation and permanent generic
fixtures accompany them. No delivery-policy or port-allocation change was made.

## Evidence Proof

Sixteen permanent lifecycle regressions cover stale nested handles, current
re-materialization, same-instance reuse, envelope mismatch, unavailable producers,
primary/cascade separation, transition during production, real A-to-B HTTP
observations, binding receipt mismatch, failed restart, context replacement,
failed replacement, cleanup failure, repeat-start rejection, lost action-response
dependencies, and browser consumers of the read-only bootstrap producer.

The saved real-HTTP fixture observes initial A, mutates A, replaces it with B,
rejects A's retained handle, and observes B's actual initial state. A remains at
count 1; B is count 0. B's repeated bootstrap request reuses its current receipt:
only one bootstrap GET and one independent final GET occur on B.

Receipt: requirement-workflow/runs/final-evidence-restore-proof-20260908/repeated-deployment-http-proof.json.
This is real HTTP lifecycle proof, explicitly NOT Docker deployment/restore proof.

## Docker and Restore

Repeated bounded checks did not restore daemon responsiveness:

| Check | Observed result |
| --- | --- |
| docker version | TIMEOUT, 15 seconds |
| docker compose version | PASS, v2.39.2-desktop.1 |
| desktop-linux context inspection | PASS; unix:///Users/liuchenghan/.docker/run/docker.sock |
| Direct socket HTTP /_ping | curl exit 28; 5.011 seconds; zero bytes |
| Explicit restore fixture docker info preflight | TIMEOUT, 15 seconds |
| Basic container start/stop | BLOCKED by daemon prerequisite; not issued |

The initial probes were repeated after a bounded readiness interval while the
independent lifecycle work proceeded. No owned test daemon/session was available
to restart. Restarting shared Docker Desktop could disturb unrelated resources;
no shared daemon restart, global prune, or unrelated resource deletion occurred.
The volume reported 100% capacity with about 341 MiB available. That is an
environment observation, not a proven cause of the daemon hang.

First blocking owner: ENVIRONMENT. Proven blocker: DOCKER_DAEMON_UNRESPONSIVE.
Its internal engine cause is not established. No framework change was made to
work around it. The fixture stopped before creating any containers or listeners.
Consequently there are no live project names, resolved ports/URLs, readiness or
cleanup-success receipts to report; inventing those would misrepresent execution.

Occupied-8080 restoration, concurrent restoration, original-runtime independence
and peer survival after cleanup all remain BLOCKED_ENVIRONMENT. Existing unit
contracts still pass and preserve `RUN_OWNED_RUNTIME_CONTEXT` as sole URL authority;
they do not establish the missing live claims. Restore logic has no requirement
for host 8080 and no fallback to guessed or historical host ports.

Exact receipts: requirement-workflow/runs/final-evidence-restore-proof-20260908/docker-preflight.json
and requirement-workflow/runs/final-evidence-restore-proof-20260908/restore-live-result.json.

## Regression Gate

Final frozen-source run: 626 invoked, 625 PASS, 1 existing opt-in SKIP,
zero failures or errors. No new skip was introduced. The explicit Docker fixture
is separately BLOCKED, not counted as a skipped or passed unit regression.

| Suite | PASS | SKIP |
| --- | --- | --- |
| Stage 1 | 131 | 0 |
| Generation / Stage 2 | 220 | 0 |
| Stage 3 | 23 | 0 |
| Stage 4 | 28 | 0 |
| Stage 5 | 14 | 0 |
| UI diversity | 8 | 0 |
| Stage 6 / shared bindings | 151 | 0 |
| Stage 7 | 50 | 1 |

Maven test and package PASS, each with 26 tests and zero failures/errors/skips.
Frontend build, Python/Node syntax, git diff --check and git fsck --full PASS.
Existing JVM notices and frontend chunk-size warning are non-fatal.
Final gate command durations total 335.073 seconds.

The initial broad run passed 624 tests plus the existing skip. It had loaded the
Stage 6 suite just before the final browser-consumer test was added. A second
complete frozen-source run includes all 16 new lifecycle tests; its result above
is the authoritative final aggregate. No production changes followed that run.

Final logs and command receipts:
requirement-workflow/runs/final-evidence-restore-proof-20260908/final/verification-result.json

## Preservation and Simplicity

Historical before/after manifests are identical for the smoke, V3 and V4 evidence,
historical customer source and historical restore source. The eight protected
production files checked against the historical framework manifest match: canonical
runner/services, artifact contract, completion-first, hook lookup, semantic
compiler, demo-assets policy and bounded repair. Pre-existing dirty worktree edits
were preserved, not reverted or attributed to this task.

No customer source, frozen acceptance truth, domain/language rules, labels,
endpoint exceptions, hook architecture, semantic fallback, repair budget or
delivery policy was changed. No patch-case table or fixed-port fallback was added.
The same declared producer/consumer routing loop remains; one lifecycle scope and
its freshness checks add bounded complexity. Literal branch reduction is not
claimed. See FINAL_EVIDENCE_CAPABILITY_AND_RESTORE_SIMPLICITY_REVIEW.md.

## Completion Gate

The capability-side gap is closed structurally and covered by real HTTP fixtures.
Docker restore proof remains unverified, so the overall task is INCOMPLETE.

Only recommended next action:

`RESTORE_DOCKER_ENVIRONMENT_AND_RERUN_LIVE_RESTORE_PROOFS`

Do not run customer E2E as part of this task.

## Required Final Metrics

```text
Historical Evidence-Routing Limitations Before = 1
Historical Evidence-Routing Limitations Resolved = 1
Historical Evidence-Routing Limitations Remaining = 0
Repeated Fresh-Deployment Evidence Root Cause = MISSING_PRODUCER_LIFECYCLE
Runtime/Deployment-Scoped Evidence Identity = YES
Stale Runtime Evidence Reuse Allowed = NO
Fresh Runtime Evidence Re-Materialization = PASS
Previous-Deployment Evidence Can Satisfy Current Runtime = NO
Patch-Case Table Added = NO
Domain-Specific Evidence Rules Added = 0
Language-Specific Evidence Rules Added = 0
Route-Specific Exceptions Added = 0
Label Alias Compatibility Table Added = NO
Generic Evidence Lifecycle Complexity Increased Minimally = YES
Restore Runtime Authority = RUN_OWNED_RUNTIME_CONTEXT
Fresh Restore Requires Host Port 8080 = NO
Fixed Host Port Assumptions Remaining = 0
Port 8080 Occupied Live Restore = BLOCKED_ENVIRONMENT
Concurrent Restore Isolation Live Proof = BLOCKED_ENVIRONMENT
Original Runtime Port Independence = BLOCKED_ENVIRONMENT
Restore Cleanup Ownership Isolation = BLOCKED_ENVIRONMENT
Live Restore Claims Proven = NO
Docker Daemon Responsive = NO
Docker Environment Blocker Remaining = YES
Framework Change Required For Docker Environment = NO
Canonical Orchestrator Changed = NO
Artifact Contract Changed = NO
Stable Hook Architecture Changed = NO
Completion-First Policy Changed = NO
Stage 6 Maximum Repair Rounds = 2
Acceptance Truth Changed = NO
Historical Evidence Changed = NO
New Customer Benchmark Started = NO
Repeated Deployment Evidence Regression = PASS
Stale Evidence Invalidation Regression = PASS
Fresh Evidence Re-Materialization Regression = PASS
Same-Runtime Reuse Regression = PASS
Instance Mismatch Regression = PASS
Occupied 8080 Live Restore Regression = BLOCKED_ENVIRONMENT
Concurrent Restore Live Regression = BLOCKED_ENVIRONMENT
Original Runtime Independence Regression = BLOCKED_ENVIRONMENT
Full Regression = PASS
Regression Tests Passed = 625
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

FINAL EVIDENCE CAPABILITY + RESTORE ISOLATION PROOF INCOMPLETE
