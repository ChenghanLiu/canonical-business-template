# API Binding, Restore Isolation, and Regression Diagnosis

Task: DIAGNOSE_AND_HARDEN_ACCEPTANCE_BINDING_RESTORE_ISOLATION_AND_FINAL_REGRESSION_ENVIRONMENT
Mode: BOUNDED_DIAGNOSIS_AND_GENERIC_FIX
Date: 2026-09-07
Verdict: INCOMPLETE

## Executive Result

The 14 historical blocked API cases do not share one root. There are two primary acceptance-binding defect families affecting nine cases, plus one framework lookup-timing defect affecting five blocked cases and the historical ACC-008 FAIL. No case-to-case cascades are established.

Implemented: bounded target attachment waiting without action replay; source-authoritative binding guidance; Docker-authoritative isolated restore ports with preserved health paths; permanent generic regression fixtures; Python failure receipts in the existing assertion.

Final regression: 586 PASS, 0 FAIL, 0 ERROR, 1 existing opt-in SKIP (587 invoked). Maven test and package each pass 26 tests; frontend build, Python/Node syntax, git diff --check, and git fsck --full pass.

Incomplete gates: real occupied-8080/concurrent Docker restore could not start because docker info timed out after 15 seconds. Five frozen API obligations still require lifecycle, document, viewport, or asset evidence unavailable through that binding interface. Authoring guidance does not structurally resolve those capability/routing limitations. No successor smoke is authorized by this report.

## Evidence Authority

Historical smoke: /Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/single-system-canonical-runner-training-smoke-20260907T125510Z
Historical customer: /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/single-system-canonical-runner-training-smoke-20260907T125510Z/customer

[Per-case forensic ledger](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/blocked-case-forensics.json) contains all 14 BLOCKED cases and the additional historical FAIL. Each entry contains obligation/requirement IDs, observed roles and usernames, recorded methods and paths, original payloads, frozen expected contract, callback fixture code, actual customer source references, exact exception, ownership, and dependencies. Full actual response bodies remain addressable through JSON pointers into the immutable historical raw evidence; they were not rewritten or summarized into a substitute oracle.

The frozen business obligations generally do not specify an HTTP endpoint. Expected technical endpoints therefore mean the actual generated interface, not an invented route. The ledger distinguishes that absence from generated paths. Api.java handlers and frontend/app.js are the technical authorities. Setup requests, responses, and within-case state transitions are retained in each callback excerpt and HTTP trace.

## A. Blocked Cases

All ACC-NNN entries below trace to REQ-NNN. API prefix is /api unless specified. Roles include fixture actors as well as the browser actor. All cases have no dependency on another blocked case.

| Case | Observed roles | Actual interface / state | First blocker and classification |
| --- | --- | --- | --- |
| ACC-004 | admin | GET courses/me; POST login; admin navigation | Correct navigation target queried before asynchronous render; FRAMEWORK_RUNTIME_FAILURE |
| ACC-005 | admin, employee | GET courses?q=...; POST login/setup courses; employee catalog | Correct catalog control queried before attachment; FRAMEWORK_RUNTIME_FAILURE |
| ACC-006 | employee | GET courses?category=...&q=; POST login | Exact category label excludes nested option text; PRIMARY_BINDING_DEFECT |
| ACC-009 | admin, employee, instructor | Course 12, session 15, enrollment 14; GET/POST setup and enroll | Correct enrollment control queried before detail render; FRAMEWORK_RUNTIME_FAILURE |
| ACC-014 | admin, instructor | GET sessions?status=upcoming; POST login | Exact time-status select label does not match computed label; PRIMARY_BINDING_DEFECT |
| ACC-016 | admin, employee, instructor | Session 21/enrollment 23; GET/POST setup, PUT participants/23 | Exact attendance select label mismatches nested label content; PRIMARY_BINDING_DEFECT |
| ACC-020 | admin, employee, instructor | Course 23/session 25/enrollment 27; GET/POST/PUT setup/readback | Correct admin control queried during asynchronous render; FRAMEWORK_RUNTIME_FAILURE |
| ACC-022 | admin, employee, instructor | Course 25/session 28/enrollments 31,32; GET/POST/PUT fixture operations | Edit-session control queried before attachment; FRAMEWORK_RUNTIME_FAILURE |
| ACC-024 | admin | GET courses?q=...; POST login; name input succeeds | Subsequent exact category select label is wrong; PRIMARY_BINDING_DEFECT |
| ACC-028 | admin, employee, instructor | GET seeded entity collections and participants; POST login | Needs observation at fresh initialization completion; no exposed bootstrap/reset capability; PRIMARY_BINDING_DEFECT |
| ACC-030 | admin, employee | GET courses/sessions/enrollments; POST login; PUT course 30 | Requires repeated fresh deployment and README evidence, unavailable to callback; PRIMARY_BINDING_DEFECT |
| ACC-031 | admin, employee, instructor | GET health/me; POST login | README not exposed by HTTP or host document read; PRIMARY_BINDING_DEFECT |
| ACC-032 | employee | GET me; POST login; desktop navigation | Frozen BACKEND_API case cannot control mobile viewport or read Stage 5 result; PRIMARY_BINDING_DEFECT |
| ACC-033 | admin, employee, instructor | GET app.js and API entities; POST setup/enroll | Served fallback icons do not prove asset provenance/hash or absence of AI assets; host evidence unavailable; PRIMARY_BINDING_DEFECT |

Primary binding defects = 2 root families, not nine independent root causes:
1. Exact nested-select label authoring: ACC-006/014/016/024.
2. Evidence-capability mismatch under API-only routing: ACC-028/030/031/032/033.

Framework runtime family: premature target lookup, five BLOCKED plus ACC-008 FAIL. Native historical counts remain 18/1/14. Forensic ownership does not grant PASS to any unexecuted assertion.

### Runtime Reproduction and Fix

The host called locator.count() immediately. Unlike a Playwright action wait, this returns zero while SPA navigation awaits /me and page-specific data. It then emitted an adapter block, or a customer failure when an independent witness was also not attached.

The preserved ACC-008 screenshot (execution/initial-acceptance/revalidation/stage3/ACC-008-7.png) shows the enrollment control after the host had already reported it absent. The correct source selector and eligible fixture state corroborate the timing issue. This is not proof that every later enrollment assertion passes.

Generic fixtures delay control attachment by 400 ms. The host now polls observations within min(input.timeout, 5000 ms). It retains exact identity, rejects ambiguity, does not replay clicks or business transitions, and retains the existing independent-witness ownership rules. A closed host page is framework-owned. Hook lookup is unchanged.

No wrong HTTP prefix, method, payload field, extracted entity ID, or auth-role context was proven as the first blocker of these 14 cases. The label failures are browser-control mapping defects inside hybrid API callbacks, not fabricated missing business endpoints.

### Binding Readiness and Remaining Gap

The interface manifest contains hashed source/document references and runtime coordinates; it is not a parsed deterministic API schema. It can authoritatively identify source to inspect, but cannot honestly be treated as already containing every route/method/response schema.

Existing host validation ran author-provided sample callbacks. Login/navigation and selected filters passing did not establish validity of every later locator or evidence capability. Binding guidance now explicitly requires validating the actual technical mappings and distinguishes acceptance semantics from source-defined exposure. The guidance is loaded by adapter_runtime.binding_authoring_prompt.

The semantic compilation invocation records degradation: "Provider omitted required observations in REQ-016; assumption notes cannot replace acceptance." Fallback routed all 33 obligations to BACKEND_API, with zero dedicated browser obligations/hooks. Thus the five lifecycle/document/visual/asset obligations lack their required evidence authority. This is an upstream generic routing/capability limitation, not evidence that the customer owes invented README/reset HTTP routes. It remains unresolved. This task does not rewrite the historical plan, add a DSL, or substitute a weaker assertion.

Independent callbacks do not read prior case results. Shared database use is recorded; fresh-initialization evidence cannot be inferred from a mutated database. That within-case lifecycle limitation is not a cascade from an earlier blocked case.

## Stage 6 Trace

Historical repair round 1 addressed finding stage2:runtimeStartup:
"Invalid runtime configuration: Cannot bind one source-built backend Compose service."
Native owner: CUSTOMER_CODE. No binding finding was in its repair input.

Changed files: Dockerfile, backend/Dockerfile, docker-compose.yml.
The unchanged backend image recipe moved into backend/, and Compose's Dockerfile reference was updated. Root context remained intact. Real independent engineering revalidation rebuilt and started the source, resolving stage2:runtimeStartup. New required findings: 0; recorded regressions: 0. A prior business acceptance baseline was unavailable, so this is not a claim of proven full business regression freedom.

The later binding blockers did not consume customer repair budget. The focused zero-round test for ENVIRONMENT, FRAMEWORK, and ACCEPTANCE_ADAPTER findings passes. Maximum repair rounds remains 2.

## B. Restore Isolation

portable_delivery.verify_restored_runtime now reuses OwnedAcceptanceRuntime. It inspects delivered Compose, identifies source-built backend/frontend services, creates an isolated owned configuration outside customer source, binds loopback published ports to 0 for Docker allocation, verifies ownership labels, queries docker compose port, then passes those resolved URLs to readiness and asset checks.

Original URL authorities and host ports are not used. Declared health-check path/query are retained on the new owned authority. Cleanup uses the owned identity only. A cleanup failure cannot return PASS. The supplied run ID need not be globally unique because owned runtime identity is independently unique.

Audit found no mandatory host-8080 literal in the restore production path. Remaining 8080 references in delivery tests are fixture/container-port inputs. No global prune, unrelated container stop, source Compose rewrite, or historical restore rerun occurred.

Six restore/environment contract tests pass. These use mocked Docker commands and must not be represented as live concurrency proof. The separate live fixture occupies 8080, launches two owned restores concurrently, checks four distinct resolved URLs and successful cleanup. Its actual execution stopped at Docker preflight:

Command: docker info --format '{{.ServerVersion}}'
Result: timeout after 15 seconds; ENVIRONMENT; runtimeStarted=false.

Both requested live gates are FAIL-to-prove / execution BLOCKED, not observed port-allocation failures. No fixture container started, so none required cleanup. The earlier attempt also failed to write its receipt because the disk was full. The terminal preflight result is recorded here without inventing a runtime receipt.

## C. Python Failure Forensics

Historical failing test: test_portable_delivery.PortableDeliveryTests.test_isolated_python_backend_build_executes.
Historical assertion at line 248: expected PASS, received ENVIRONMENT_BLOCKED. The old assertion discarded the build receipt, so the original child stderr, exact ephemeral cwd, and environment cannot be recovered from that historical log. It would be inaccurate to claim the old log itself proves ENOSPC.

[Reproduction receipt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/python-reproduction.json) records both executable paths, versions, inherited PATH/PYTHONHOME/PYTHONPATH/VIRTUAL_ENV, exact temporary backend cwd, nested ensurepip command, exit status, and boundary classification.

Observed PATH-selected child: /usr/local/bin/python3, Python 3.6.8.
Intended managed test driver: /Users/liuchenghan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3, Python 3.12.14.

Both interpreters reproduced venv failure. Direct unwrapped ensurepip runs emitted:
- Python 3.6: "Could not install packages due to an EnvironmentError: [Errno 28] No space left on device"
- Python 3.12: "ERROR: Could not install packages due to an OSError: [Errno 28] No space left on device"

The failing build phase is python -m venv, whose child runs ensurepip --upgrade --default-pip. Dependency install and syntax phases did not run. Expected tooling is an isolated venv plus pip and Python validation, not Maven for this Python fixture.

Classification: ENVIRONMENT_TOOLCHAIN. Proven current reproduction root: ENOSPC during ensurepip. This is the best-supported explanation of the historical symptom, but the exact historical child diagnostic was not retained. No evidence attributes disk filling to customer side effects. It is not proven to be the earlier V3 Python-version incompatibility family: managed Python failed too.

No Python-selection production change or new skip was justified. The existing failing-test assertion now includes the full result receipt. A generic fixture proves ENVIRONMENT_BLOCKED retains stderr and does not attempt dependency install after venv failure.

The first broader run also produced direct ENOSPC failures creating temporary directories and Maven compiler status files. After the bounded health-path correction, the final rerun passed, including the Python build test, without changing interpreter-selection semantics or skipping the failure. Filesystem remained at 100% reported capacity with roughly 237 MiB available; writable headroom fluctuated. No global cleanup or unrelated deletion was performed.

## Verification

[Final receipts](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/final/verification-result.json); [earlier failed attempt](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/verification-result.json).

| Suite | Invoked | Final result |
| --- | ---: | --- |
| Stage 1 | 131 | PASS |
| Generation / Stage 2 | 220 | PASS |
| Stage 3 | 23 | PASS |
| Stage 4 | 28 | PASS |
| Stage 5 | 14 | PASS |
| UI diversity | 8 | PASS |
| Stage 6 | 112 | PASS |
| Stage 7 | 51 | 50 PASS, 1 existing opt-in SKIP |
| Total | 587 | 586 PASS, 1 SKIP |

Focused binding runtime: 37 PASS. Restore/environment contracts: 6 PASS. Existing repair-owner zero-budget fixture: 1 PASS. New tests added: 12; new skips: 0.

Maven test: PASS, 26 tests. Maven package: PASS, 26 tests.
Frontend build: PASS. Python AST syntax: PASS. Node .cjs syntax: PASS; no .mjs files present.
git diff --check: PASS. git fsck --full: PASS.

The earlier run invoked 586 tests, reporting 2 failures and 425 error events, plus the existing skip. Error events include multiple subtest/setup errors and must not be subtracted from testsRun to manufacture a unique passed-case count. Its missing full logs reflect recorded ENOSPC write failures. Final successful receipts and logs are retained separately.

## Preservation

[Before snapshot](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/historical-before.json) and [after snapshot](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/binding-restore-hardening-20260907/historical-after.json) match:
- Smoke evidence: 681 files, 7683e92e3b06b006b4913d5c8d0e4c5bfc3752f9fe1eedb8bb2bc0a382fe8bf7
- Customer source: 38 files, 3e18aa8b575aafb4d3a9430f21dd698fe6136e6dfdf5e2088011c70e67ac727b
- Historical restore source: 34 files, 84d002a3254abedaa4c5f9b117270c13f77db21785f615be17a3e20808ee9dc6

Snapshot exclusion: .git, node_modules, target, dist, __pycache__. No historical evidence/source/binding edits were made.

artifact_contract.py, canonical_runner.py, canonical_services.py, completion_first.py, hook_lookup.cjs, and bounded_repair.py match the historical framework-before individual hashes. Pre-existing dirty changes elsewhere were preserved. Acceptance truth, frozen assumptions/routing, stable hooks, orchestration architecture, delivery eligibility, and repair budget are unchanged.

## Next Action and Verdict

First restore Docker responsiveness and adequate free disk space, then complete the existing occupied-port/concurrent-restore fixture. Separately resolve the already-identified generic evidence-routing/capability gap without changing frozen historical acceptance. Do not start a customer benchmark from this report.

RERUN_SINGLE_SYSTEM_CANONICAL_E2E_WITH_ACCEPTANCE_AND_RESTORE is NOT recommended yet: live restore proof is absent and all binding blocker families are not structurally resolved.

API BINDING + RESTORE ISOLATION + FINAL REGRESSION HARDENING INCOMPLETE
