# Stage 2 Bounded Evidence Collection And Asset Resilience

Status: COMPLETE. Date: 2026-09-06. Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`.

## Summary

1. **Why B14 hid evidence:** asset acquisition was a front gate. HTTP 429 assigned NOT_RUN to backend, frontend, tests and runtime before those independent checks were called. B14 was not reopened or changed.
2. **Stage 2 change:** sequential dependency-aware continuation, prerequisite receipts, first-blocker accounting, real owned HTTP probes and separate local asset serving. Invalid boundaries still fail closed.
3. **Independent checks:** backend build, frontend build and declared tests can execute after asset failure when they have no declared missing asset inputs. Expected command-launch errors no longer hide the other test branch.
4. **Dependent checks:** declared image consumers, backend tests following backend build, the current coupled Compose runtime following applicable builds, HTTP following startup, and local serving following valid bytes plus frontend HTTP. This does not introduce per-service runtime scheduling.
5. **Required assets:** acquisition, validity, provenance, packaging and local serving remain strict. Required asset failure cannot produce Stage 2 PASS.
6. **Retry eligibility:** 429/502/503/504 and transient connection reset/abort/disconnect/timeouts. TLS trust failures, ordinary 404, policy violations and invalid image/hash data are not transient retries.
7. **Retry count:** at most two retries after the initial request, three total attempts per asset across all sources; no per-provider multiplication.
8. **Retry-After:** supported as seconds or HTTP date. Maximum wait five seconds, also bounded by the remaining 60-second batch budget. A longer wait suppresses retry; it is not shortened into an early retry.
9. **Fallback:** implemented for up to two predeclared licensed mirrors on distinct hosts, in deterministic order, bound to the same expected SHA-256 bytes. No search or arbitrary image substitution.
10. **Fallback provenance:** actual successful source/credit/license and byte receipt become portable provenance; failed attempts remain in the Stage 2 evidence.
11. **Cache:** cross-lineage cache not implemented. Existing within-call URL deduplication remains and is observable as IN_CALL_REUSE.
12. **Deferral reason:** safe shared cache ownership, poisoning protection and a byte/provenance lifecycle need a separate cohesive change. Historical customer files are not a cache.
13. **Stage 3-7:** no business acceptance, oracle, routing, repair-budget or delivery-truth changes. Their production modules were not edited.
14. **History:** no historical benchmark, customer source, requirement, plan, adapter or delivery evidence was edited. The final baseline audit verifies only the expected current-task file changes.
15. **Verification:** 455 regression tests passed, one existing opt-in skip; 31 focused resilience tests passed. Maven test/package each passed 26 tests; frontend build, syntax and repository checks passed. Native Docker fixture proof passed.
16. **Next phase:** `ACCEPTANCE_ADAPTER_ARCHITECTURE_SIMPLIFICATION`. Not executed. No B15, fresh benchmark or Codex customer-generation invocation occurred.

## Dependency Audit

The [pre-implementation audit](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage2-resilience-20260906T092329Z/dependency-audit.md) records each check's inputs, outputs, side effects and prerequisites before production edits. It corroborates the authoritative retrospective rather than rerunning B14.

```text
Before:
canonical result -> asset front gate -> backend build -> frontend build
  -> customer tests -> compose up/ps/down -> aggregate

After, still sequential:
canonical identity + safe workspace/manifest
  -> bounded acquisition/validation/publication
  -> backend build unless a declared asset input is unavailable
  -> frontend build unless a declared asset input is unavailable
  -> declared test branches with explicit prerequisite accounting
  -> coupled owned Compose runtime if applicable builds passed
       -> actual backend HTTP evidence
       -> actual frontend HTTP evidence
       -> local asset serving only with valid bytes and frontend HTTP
       -> owned cleanup in finally
  -> strict aggregate + firstBlocker + complete independent receipts
```

Source/input guards are rechecked between verification branches. A valid request that encounters 429 differs from an unsafe manifest/path or invalid canonical identity. The former permits independent checks; the latter does not authorize executing more source. All declared retained images remain mandatory to validate, including entries marked optional but still retained in the application.

Custom build scripts can import or copy image files in arbitrary ways. The framework does not claim to infer those dependencies from business source. An optional acquisition-only plan declares actual consumers using the four existing identifiers `backendBuild`, `frontendBuild`, `backendTests`, `frontendTests`. Runtime-only images normally have no build consumers. An undeclared dependency remains a source-contract limitation, not an excuse to invent a generic business/source parser.

Build/test artifacts and dependency installation are permitted customer-workspace side effects. Asset publication completes before consumers run, so no image/build write race is introduced. Maven still runs `clean package` and the existing separate test command; deduplicating JUnit was deliberately left out of this change.

## Implementation

The native result keeps its existing schema version and statuses. It adds execution policy/order, `firstBlocker`, prerequisite `blockedBy` evidence, acquisition attempts and runtime probe/serving receipts. No second status model, workflow engine, scheduler, queue or DAG library was added. The canonical generator-authored `generation-result.json` schema and canonical findings contract are unchanged.

`firstBlocker` follows invocation, canonical result, assets, backend, frontend, tests and runtime order. Its owner uses the corresponding canonical finding owner, including FRAMEWORK for unsupported build systems. Other independently observed failures remain present; a 429 plus Maven failure retains both ENVIRONMENT and CUSTOMER_CODE evidence. A dependent NOT_RUN is not another invented customer failure.

Absent test scripts remain NOT_PRESENT, not blocked merely because a build failed. A failed backend build blocks its declared test rerun and the coupled runtime, while frontend build/test and asset observations remain independently accountable. Docker absence when a Compose runtime is declared is ENVIRONMENT_BLOCKED; genuine absence of a runtime declaration remains non-applicable under the existing generic contract. Declared images additionally require successful runtime serving and cannot pass through that non-applicable path.

### Runtime Evidence

[Stage 2 runtime verification](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/stage2_runtime.py:59) reuses the unchanged `OwnedAcceptanceRuntime` preparation/ownership/cleanup mechanics. It discovers technical backend/frontend bindings from normalized Compose build contexts, with one unambiguous declared TCP port each. Ambiguous bindings fail explicitly. Generated host port choices are replaced by owned loopback endpoints; unsafe/shared runtime configuration remains rejected.

Actual GET responses replace the former `compose ps` inference. Root HTTP 2xx-4xx responses establish **HTTP transport reachability only**, not application health or functional correctness; no redirects are followed. 5xx or no response fails the bounded probe. This is explicitly labeled in receipts. Stage 3/4 still establish API behavior, authorization, browser integration and navigation. A backend probe failure does not hide a separately obtained frontend probe or serving result.

Required asset serving is a separate byte/hash check. Missing acquisition skips it with `blockedBy: ["demoAssets"]`, preserving the original environment failure. Valid acquired bytes followed by a missing/corrupt served image remain a real serving failure. Cleanup always executes for created resources and unsuccessful cleanup prevents PASS. The helper does not start only part of a failed coupled application: both applicable build prerequisites remain required for that runtime operation.

### Asset Resilience

[Acquisition code](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/demo_assets.py:117) keeps the existing public-address pinning, hostname-validating TLS, no redirects/credentials, file-path safety, license declarations, byte limits and real decoding. Each attempt remains bounded to 15 seconds, the batch to 60 seconds, and waits to five seconds. Default backoff is one then two seconds. Attempts retain source/provider, response status, Retry-After, used delay, duration, owner and outcome. Invalid content/hash data is not retried or silently substituted.

The optional `demo-asset-acquisition.json` binds the exact pending manifest hash. It contains only declared asset paths, build consumers, expected image SHA-256 and at most two alternate sources with complete existing provenance fields. Distinct hosts prevent bypassing an origin's Retry-After via another URL. Fallback can follow an unavailable source, including 404/410, but cannot bypass an integrity or license failure. Remaining mirrors receive one reserved attempt within the same three-attempt cap.

The selected mirror must produce the exact approved bytes. The framework does not judge semantic equivalence between different photos. Without a known legitimate mirror and expected hash, authors omit fallback rather than invent either. This conservatively satisfies the same-asset need without a domain-specific provider rule or image search mechanism.

After batch validation, public files and the completed manifest are atomically published and checked. Lost or changed framework-published bytes/provenance are FRAMEWORK-owned failures. Customer missing/invalid local assets remain customer-owned; transient transport failures remain environment-owned. Failed and partial-validation evidence is retained without pretending unpublished bytes are localized assets.

The **completed portable manifest field contract is unchanged**. It contains the successful external provenance and actual retrieval/hash/dimension receipt. The Stage-2-only acquisition plan is not interpreted by offline acceptance or fresh restore. The license policy still validates declared supported terms and attribution; this is not an automated copyright-ownership forensic certification. No arbitrary copyrighted fallback or AI-generated replacement exists.

The [updated asset documentation](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md) contains the acquisition-plan shape and limits. Shared cache is explicitly deferred; no prior customer path, source, frozen plan or benchmark asset is reused.

## Change Accounting

Only these production/documentation files changed in this task; the worktree's pre-existing changes were preserved:

| File | Classification | Change |
| --- | --- | --- |
| [boundary.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/provider/boundary.py:839) | Stage-2 orchestration; result/evidence fields | Independent continuation, prerequisite skips, guards, strict aggregation, deterministic first blocker |
| [demo_assets.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/demo_assets.py:56) | Asset retry; fallback; acquisition request validation | Three-attempt policy, Retry-After, exact-byte mirrors, preserved attempts and publication checks |
| [stage2_runtime.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/stage2_runtime.py) | Stage-2 orchestration/runtime evidence | Reuses owned lifecycle, performs actual HTTP and dependent asset checks |
| [DEMO_CONTENT_AND_ASSETS.md](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md) | Documentation | Contract, dependencies, limits, fallback and cache deferral |

Permanent coverage was added in [test_asset_resilience.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_asset_resilience.py) and [test_stage2_resilience.py](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/generation/tests/test_stage2_resilience.py). Existing generation and Node-policy fixtures were updated only for the new verifier arguments/evidence and valid owned-runtime setup. No Stage 1 or Stage 3-7 test oracle was edited. Diagnostic drivers and receipts live only in the dedicated new task directory.

## Verification

The first broad attempt exposed three failures. The no-test-script case revealed a production accounting regression: NOT_PRESENT must precede prerequisite blocking. Production now retains absence semantics and the old exact absent-result shape. The startup-failure test's old fake Docker command supplied no normalized Compose configuration, so it stopped before startup; its fixture now supplies valid technical config and asserts one actual `up`, one owned `down`, failed startup and successful cleanup. Expectations were not weakened to accept skipped startup or failed cleanup. A permanent absence/prerequisite regression and canonical first-owner test were added.

[Final full regression receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage2-resilience-20260906T092329Z/verification-2/verification-result.json): all 15 gates PASS in 165.519 seconds. Stage 1: 83; generation/provider/assets: 205; Stage 3: 23; Stage 4: 28; Stage 5: 14; diversity: 8; Stage 6: 50; Stage 7: 45 executed/accounted, including one pre-existing opt-in skip. Total **455 PASS + 1 skip**. The focused final suite separately passed **31/31**, not added again to the total. Maven test/package each passed 26 tests; frontend production build, Python/Node syntax, diff whitespace and full git integrity checks passed.

[Final native Docker proof](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/stage2-resilience-20260906T092329Z/native-runtime-proof-final/result.json) uses deterministic framework fixtures, not a customer benchmark or Codex generation:

| Fixture | Independent build/runtime evidence | Final gate |
| --- | --- | --- |
| Persistent controlled 429 | Backend and frontend build PASS; owned Docker PASS; backend root HTTP 404 transport response and frontend HTTP 200; dependent image check NOT_RUN; cleanup PASS | Stage 2 FAIL, asset ENVIRONMENT_BLOCKED |
| Localized valid test image | Builds and owned runtime PASS; both actual HTTP probes PASS; image HTTP 200 and exact packaged SHA-256 match; cleanup PASS | PASS_TO_BLACK_BOX_VALIDATION |

External asset responses in those Docker fixtures are controlled test transport. A separate permanent regression exercises a real local HTTP server returning 429 then image bytes through the production acquisition logic with test-only connection redirection. Neither is claimed as a real-web licensing audit or customer functional acceptance. Native probes are not synthetic PASS, and these fixtures do not run a new business benchmark.

The final preservation audit compares 2,105 baseline files and permits only the five expected modified existing files above/tests. New production/test files are explicitly allowlisted. Historical run files, including A8 and B through B14, remain unchanged. No historical customer workspace was edited or rerun; this task does not claim a new hash audit of those external customer workspaces. Docker container/network/volume absence is checked by the exact new fixture project labels, with no global prune or unrelated cleanup.

## Required Final Lines

```text
Stage 2 Execution Policy = BOUNDED_DEPENDENCY_AWARE_EVIDENCE_COLLECTION
Fail-Fast On First Independent Failure = NO
Required Asset Failure Can Still Produce Stage 2 PASS = NO
Independent Backend Evidence Collected After Asset Failure = YES
Independent Frontend Evidence Collected After Asset Failure = YES
Dependent Checks Skip When Prerequisites Fail = YES
First Blocker Still Recorded = YES
Bounded Asset Retry = YES
Maximum Acquisition Attempts = 3
HTTP 429 Retry = YES
HTTP 5xx Transient Retry = YES
Retry-After Support = YES
Infinite Retry = NO
Alternate Legitimate Provider Fallback = YES
Arbitrary Copyrighted Search Fallback = NO
Failed Provider Attempts Preserved = YES
Successful Provider Provenance Preserved = YES
Cross-Lineage Asset Cache = DEFERRED
Customer Source Reuse Through Cache = NO
Acceptance Artifact Reuse Through Cache = NO
Cache Hit Observable = NOT_APPLICABLE
Original External Provenance Preserved On Cache Hit = NOT_APPLICABLE
B14 Historical Evidence Changed = NO
Historical Customer Source Changed = NO
Acceptance Criteria Changed = NO
Stage 3 Semantics Changed = NO
Stage 4 Semantics Changed = NO
Stage 5 Semantics Changed = NO
Stage 6 Repair Budget Changed = NO
Stage 7 Delivery Contract Changed = NO
HTTP 429 Independent Evidence Test = PASS
Transient Retry Recovery Test = PASS
Retry Exhaustion Test = PASS
Retry-After Test = PASS
Permanent 404 Test = PASS
Invalid Image Payload Test = PASS
Provider Fallback Test = PASS
All Providers Fail Test = PASS
Multiple Independent Failures Test = PASS
Runtime Prerequisite Test = PASS
Local Asset Serving Dependency Test = PASS
Stage 2 Aggregation Test = PASS
Full Regression = PASS
Regression Tests Passed = 455
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

Recommended next phase: `ACCEPTANCE_ADAPTER_ARCHITECTURE_SIMPLIFICATION`. Not executed. Stop after this report and the machine result.

STAGE 2 BOUNDED EVIDENCE COLLECTION AND ASSET RESILIENCE COMPLETE
