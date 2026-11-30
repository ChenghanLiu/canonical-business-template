# Restore Port-Unavailability Invariant Proof

Invariant = Fresh restore succeeds while configured host port is unavailable

Assessment = PASS

8080 Occupied = YES

Occupant Is Unrelated = YES

Restore Used Occupant Port = NO

Restore Used Run-Owned Ports = YES

Restore Passed = YES

Unrelated Occupant Survived = YES

## Evidence Authority

This new assessment applies the authorized product invariant to the unchanged real evidence from `live-restore-isolation-20260908T055322Z`. It does not rewrite the historical report or convert a failed restore into a success. Both recorded production restores actually passed; only the former proof-owned-listener admission criterion was unsatisfied.

The unrelated occupant was container `83ef6e5b103c3198e7b46a00ce24617192032741d8afe27b2476350bc1c44957`, named `pet_system_backend`, publishing host 8080. Its identity, running state, image, labels, mounts, network and port mapping match before and after the restore/cleanup. TCP checks recorded occupied 8080 before, during both restores, and after cleanup. The occupant was never stopped or modified by the proof.

| Restore | Docker project | Backend port | Frontend port | Result |
| --- | --- | --- | --- | --- |
| A | bb_acceptance_0a2a9c5b39cc47c9bc55 | 55002 | 55000 | PASS |
| B | bb_acceptance_1ef55c8ced2546aba5d8 | 55001 | 55003 | PASS |

Actual `docker compose port`, container inspection, and HTTP readiness evidence agree on all four authoritative URLs. Each URL returned its fixture-specific content. The production `verify_restored_runtime` path was used. Concurrent restore isolation, original-runtime independence and ownership cleanup remain PASS from the same valid evidence. All 45 pre-existing containers, 23 networks and 44 volumes were preserved; no historical artifact is mutated by this assessment.

[New machine assessment and hashed historical references](/Users/liuchenghan/Developer/canonical-business-template-blackbox/requirement-workflow/runs/asset-borrowing-canonical-e2e-20260908T061017Z/normalized-port-invariant.json)

## Generic Proof Coverage

Changes are confined to `delivery/tests`: the live harness accepts an identified unrelated listener, or creates a proof-owned listener if the port is free. It requires actual listener evidence, independent successful restores, resolved runtime URLs, and unchanged occupancy through cleanup. The configured collision port belongs to test semantics, not product runtime policy.

Six deterministic tests exercise real loopback listeners: proof-owned occupancy, unrelated pre-existing occupancy, no actual listener, killed/modified occupant, failed restore despite occupancy, and restore-owned/colliding coordinates. Focused tests PASS. Full pre-E2E health must pass before the launcher can execute; its actual result is recorded in the new measurement directory.

Pet-System-Specific Production Rules Added = 0

Port-8080-Specific Production Logic Added = 0

Container-Name Compatibility Table Added = NO

Pre-E2E full health: PASS, 631 regression tests passed and one existing opt-in skip. Maven test/package, frontend build, Python/Node syntax, git diff --check and git fsck --full all PASS. The six additional tests account for the change from the 625-pass baseline. Receipts are in `asset-borrowing-canonical-e2e-20260908T061017Z/pre-e2e-health/verification-result.json`.

All four invariant/isolation gates and the full regression/build gate are satisfied. The canonical launcher will now freeze the framework and external inputs before its single authorized E2E execution.
