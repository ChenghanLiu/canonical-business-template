# Live Restore Isolation Proof

Task: `RERUN_LIVE_RESTORE_ISOLATION_PROOFS_AFTER_DOCKER_RECOVERY`

Mode: `LIVE_ENVIRONMENT_VERIFICATION_ONLY`

Result: **INCOMPLETE**. Three isolation proofs PASS. The deliberately proof-owned port-8080 setup is BLOCKED_ENVIRONMENT because an unrelated running container already owns that port. Both actual production restores nevertheless PASS while that existing collision remains in place. This supporting observation is not substituted for the requested controlled setup.

## Scope and Environment

- Repository: `/Users/liuchenghan/Developer/canonical-business-template-blackbox`; exact working directory verified.
- Proof run: `live-restore-isolation-20260908T055322Z`.
- Live execution: `2026-09-08T05:55:20.287502Z` to `2026-09-08T05:55:28.063048Z`, 7.776 seconds.
- Docker Engine `28.3.3`: bounded `docker info` and `docker ps` PASS.
- Compose `v2.39.2-desktop.1`: PASS.
- Simple container create/start/remove: PASS; output `restore-proof-smoke-ok`, container exit code 0. Smoke container removed.
- Preflight free space: 23,848,939,520 bytes. Final measured free space: 22,796,472,320 bytes, 21.23 GiB (22.80 GB). Conservative 10 GiB execution headroom passed.
- No framework production code, acceptance truth, customer benchmark, or whole-app generation was changed or started.

## Four Proofs

IDs below are prefixed by `live-restore-isolation-20260908T055322Z/`.

| Proof ID | Measurement | Result |
| --- | --- | --- |
| P1 | Deliberately occupy 8080 with a proof-owned listener, then restore | BLOCKED_ENVIRONMENT at controlled listener setup |
| P2 | Two simultaneous independent production restores | PASS |
| P3 | Restore without an original fixture runtime or its mutable state | PASS |
| P4 | Cleanup removes only owned runtime resources | PASS |

### P1: Controlled Port Setup

The exact attempted operation was `listener.bind(('127.0.0.1', 8080))`. It failed with `[Errno 48] Address already in use`.

Actual owner: `pet_system_backend`, container `83ef6e5b103c3198e7b46a00ce24617192032741d8afe27b2476350bc1c44957`, Docker project `pet-care-system`, publishing `0.0.0.0:8080->8080/tcp` and `[::]:8080->8080/tcp`. This pre-existing resource was neither stopped nor reconfigured.

TCP connections confirm 8080 occupied before restore, during each running restore, after each cleanup, and immediately before completion. Both real restores started and passed on different authoritative ports. The blocker is therefore a controlled-fixture admission conflict, **not** an unavailable Docker daemon or an observed restore-port defect.

Supporting observation: `restoreUnderPreExisting8080OccupancyPassed = true`. Required controlled proof: `occupied8080RestorePassed = false`. No permission to interrupt the unrelated owner was inferred, and no second attempt was made.

### P2: Concurrent Isolation

| Restore | Owned Docker project | Backend port | Frontend port | Validation |
| --- | --- | --- | --- | --- |
| A | `bb_acceptance_0a2a9c5b39cc47c9bc55` | 55002 | 55000 | PASS |
| B | `bb_acceptance_1ef55c8ced2546aba5d8` | 55001 | 55003 | PASS |

Recorded URLs were `http://127.0.0.1:55002` and `http://127.0.0.1:55000` for A, and `http://127.0.0.1:55001` and `http://127.0.0.1:55003` for B. They are evidence of the completed run, not currently running services.

Both calls deliberately used the same caller run ID, `same-caller-run-id`. Production generated distinct project identities, evidence scopes, host ports, networks, volumes, and runtime contexts anyway. A's evidence scope was `34b6dc539b5042a19a5a1cf95a44329e`; B's was `76d92c3ecbc5447884badb9c18e1e0d6`.

Each backend/frontend returned HTTP 200 with its unique `restore-isolation-A-*` or `restore-isolation-B-*` content. Each named volume independently retained its own A/B marker. Docker inspection ties each service endpoint to the expected project's container. Thus the observed requests did not cross-query the other fixture; this is routing/ownership isolation, not a claim of network security isolation between local HTTP clients.

### P3: Original Runtime Independence

The existing production `build_deterministic_zip` and `safe_extract` functions packaged and restored two small test fixtures into separate fresh directories. No original fixture runtime was ever started. Production built from `restored-a/backend`, `restored-a/frontend`, `restored-b/backend`, and `restored-b/frontend`, with independent fresh named volumes.

Historical URL arguments `http://localhost:8080` and `http://localhost:8081` were supplied deliberately. Production retained only their health-path component and returned `originalRuntimeUrlsUsed = false`. Actual requests used the four independently resolved URLs and returned the correct fixture-specific content. No original customer workspace was read for the fixture runtime.

Source and restored hashes match before and after execution:

- A: `80d8dc5bc0812ef51fab05e53a9a3a06bd381db658fb9273c493c3398138c9cf`.
- B: `35876591383970530e363fee65548f9b2562d5dba07672525f83c647aa2c5b20`.

### P4: Cleanup Ownership

Production cleanup of A completed before B's cleanup. Both B URLs still returned HTTP 200 and B-specific content after A had been removed. A separate sentinel container, network, and volume remained usable after each production cleanup; its volume still returned `unrelated-canary`. The sentinel was then explicitly removed by its exact proof-owned name.

| Resource | Pre-existing before | Pre-existing after | Removed/added/changed |
| --- | --- | --- | --- |
| Containers | 45 | 45 | 0 / 0 / 0 |
| Networks | 23 | 23 | 0 / 0 / 0 |
| Volumes | 44 | 44 | 0 / 0 / 0 |

Comparison uses IDs/names, labels, image, mounts, networks, ports, state, driver, and scope where present. Ordering in Docker's comma-separated labels/mount lists is normalized; elapsed uptime/display text is not treated as a resource mutation.

After each production cleanup: owned containers = 0, owned networks = 0, owned temporary volumes = 0. Final inventories also confirm sentinel and smoke resources absent. Production build images/cache were retained; no global prune, global removal, or unrelated volume removal was used.

## Production Path and URL Authority

The proof exercised [verify_restored_runtime](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/delivery/portable_delivery.py:296), including its existing restore-specific `prepare`, and [OwnedAcceptanceRuntime](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/blackbox/acceptance_runtime.py:18).

The fixture Compose files intentionally declare host ports 8080/8081. Only the existing production restore implementation converts published bindings to `0`. Docker allocates actual host ports; production obtains them via `docker compose port`, verifies container ownership via `docker inspect`, stores them in the owned runtime's `urls`, and uses them for readiness and asset verification. Captured owned Compose files and source hashes show no manual Compose rewrite.

All four URL checks match both Compose's reported address and Docker inspection's actual binding. All four readiness probes use the same resolved runtime URLs. No restore consumer in this exercised path reconstructs `localhost:8080`.

`RUN_OWNED_RUNTIME_CONTEXT` describes the authority. The production receipt's literal `urlAuthority` value is `OWNED_DOCKER_COMPOSE_PORT`; the observation context records the actual runtime object's identity, evidence scope, configuration, workspace, and URLs without changing production fields.

The measurement wrapper delegates every production start/cleanup call unchanged. Its observers capture evidence and use a barrier to measure both simultaneous runtimes and staggered cleanup. It supplies no simulated Docker output, readiness response, or port resolver. This is a bounded restore-runtime fixture proof, not customer business acceptance or new customer generation.

Exact live command, executed once from the repository:

```sh
/Users/liuchenghan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 -B requirement-workflow/runs/live-restore-isolation-20260908T055322Z/live_proofs.py
```

## Regression and Integrity

The existing full verifier was run exactly once, with receipts redirected to this new proof directory and its existing opt-in smoke policy unchanged.

| Suite | Passed | Skipped |
| --- | --- | --- |
| Stage 1 | 131 | 0 |
| Stage 2 | 220 | 0 |
| Stage 3 | 23 | 0 |
| Stage 4 | 28 | 0 |
| Stage 5 | 14 | 0 |
| UI diversity | 8 | 0 |
| Stage 6 | 151 | 0 |
| Stage 7 | 50 | 1 |
| Total | 625 | 1 |

The existing skipped test is `test_live_fresh_restore_runtime_and_reachability`, marked `bounded live delivery smoke is opt-in`. The live measurements above ran separately and are not represented as that skipped test.

`mvn test`: PASS, 26 tests, zero failures/errors/skips. `mvn package`: PASS. `npm run build`: PASS. Framework Python AST checks, Node CJS/MJS syntax checks, and proof-harness syntax checks: PASS. `git diff --check` and `git fsck --full`: PASS.

All 12,504 protected baseline files retain their hashes, including 11,705 historical-run files. No protected additions or removals were detected. Pre-existing dirty working-tree changes were preserved. HEAD remained `61ba1e70dbcee90dd9b10970f645a7dbd814f721`. Additions from this task are confined to this report, its machine result, and the new measurement directory.

## Evidence

[Machine result](/Users/liuchenghan/Developer/canonical-business-template-blackbox/live-restore-isolation-proof-result.json)

[Evidence directory](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/live-restore-isolation-20260908T055322Z)

The directory preserves `preflight.json`, `container-smoke.json`, `proof-start.json`, `live-evidence.json`, `observation-A.json`, `observation-B.json`, both captured owned Compose files, packaged/restored fixtures, source-integrity receipts, before/final Docker inventories, protected-file manifests, `integrity.json`, and all regression/build logs. Runtime observations include commands, stdout/stderr, timestamps, resource inspection, ports, contexts, readiness, validation, and cleanup results. `assessment.json` contains derived verdicts and four URL-authority cross-checks.

## Bounded Next Action

Have the owner of `pet_system_backend` make host port 8080 available without disrupting unrelated work; then rerun only the controlled occupied-8080 restore proof. No framework defect was exposed, so no code fix is recommended. The next customer E2E action is not recommended or executed because the requested four-proof gate is not fully satisfied.

## Required Results

```text
Docker Daemon Responsive = YES
docker info = PASS
Basic Container Smoke = PASS
Docker Compose = PASS
Free Disk Space = 21.23 GiB (22,796,472,320 bytes)
Restore Runtime Authority = RUN_OWNED_RUNTIME_CONTEXT
Fresh Restore Requires Host Port 8080 = NO
Fixed Host Port Dependency Observed = NO
Port 8080 Confirmed Occupied During Proof = YES
Port 8080 Occupied Live Restore = BLOCKED_ENVIRONMENT
Concurrent Restore Isolation Live Proof = PASS
Original Runtime Independence = PASS
Restore Cleanup Ownership Isolation = PASS
Framework Functional Changes During Proof = 0
Historical Evidence Changed = NO
New Customer Benchmark Started = NO
Global Docker Prune Used = NO
Full Regression = PASS
Regression Tests Passed = 625
Regression Tests Skipped = 1
Maven Tests/Package = PASS
Frontend Build = PASS
Syntax Checks = PASS
git diff --check = PASS
git fsck --full = PASS
```

LIVE RESTORE ISOLATION PROOF INCOMPLETE
