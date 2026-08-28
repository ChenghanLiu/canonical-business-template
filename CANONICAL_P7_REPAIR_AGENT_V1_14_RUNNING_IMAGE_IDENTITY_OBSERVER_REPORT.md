# Canonical P7 Repair Agent V1.14 Running Image Identity Observer Report

Framework source: `/Users/liuchenghan/Desktop/canonical-business-template`
Customer reference: `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.13`
Diagnosis source: `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-final-p7-v1.13-acceptance/running-image-identity-diagnosis/running-image-identity-diagnosis.json`

## Summary

P7 V1.14 fixes the V1.13 running image observer bug by moving machine parsing off the bounded `outputTail` and onto a focused structured Docker inspect projection. The deployment model, transaction model, Element Plus strategy registry, P6, orchestrator, P8, and customer functional source were not changed.

## Required Answers

P7 Version = 1.14
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
P8 V1.0 Modified = NO
Customer Functional Source Changes During Hardening = 0
Deployment Model Semantics Changed = NO
Transaction Model Semantics Changed = NO
Proven Element Plus Strategy Semantics Changed = NO
Structured Machine Parsing Depends On outputTail = NO
Human-Readable outputTail Remains Bounded = YES
Docker Running Image Observer Uses Structured Complete Output = YES
Container .Image Is Primary Immutable Running Image Identity = YES
Container .Config.Image Treated As Immutable Image ID = NO
Empty Running Image Identity Classified As Genuine Mismatch = NO
Observer Failure Can Still Fail Closed = YES
V1.13 9466-Character Inspect Regression Covered = YES
V1.13 Intended/Observed Image Fixture Matches = YES
Live Current-Container Observer Returns Non-Empty Identity = YES
Live Observer Matches Raw docker inspect .Image = YES
Repair Attempt Budget Increased = NO
Third Repair Round Executed = NO
Full Orchestrated Acceptance Performed = NO

## Root Cause

V1.13 called `docker inspect <containerId>` through `run_command()`, which intentionally retained only the final 3000 characters as `outputTail`. The full inspect payload was 9466 characters, so the tail began mid-JSON. `json.loads(outputTail)` failed, the exception was swallowed, and the observer returned empty image identity while raw Docker inspect returned the correct `.Image`.

## Fix

- Added `run_structured_command()` for complete stdout machine parsing while preserving bounded `outputTail` for human diagnostics.
- Changed `running_frontend_container_identity()` to call `docker inspect --format` with a focused JSON projection.
- Made container `.Image` the primary immutable running image identity.
- Recorded `.Config.Image` only as `runningImageConfigReference` context.
- Added SHA prefix normalization and explicit comparison status.
- Classified missing/empty/malformed observer identity as `UNVERIFIABLE`, not `RUNNING_IMAGE_MISMATCH`.

## Validation

- P7 focused tests: PASS, 67 tests.
- P6 compatibility tests: PASS, 36 tests.
- Orchestrator compatibility tests: PASS, 14 tests.
- Workflow artifact/schema tests: PASS, 12 tests.
- py_compile: PASS.
- JSON/YAML artifact validation: PASS.
- Customer functional source hash check: PASS, 1606 files unchanged.
- Live observer smoke: PASS; observed `.Image` `sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055` matches raw Docker inspect `.Image` `sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055`.

## Artifacts

- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-final-p7-v1.13-acceptance/p7-v1.14-running-image-observer-hardening/p7-v1.14-running-image-observer-hardening.json`
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-final-p7-v1.13-acceptance/p7-v1.14-running-image-observer-hardening/p7-v1.14-running-image-observer-hardening.yaml`
