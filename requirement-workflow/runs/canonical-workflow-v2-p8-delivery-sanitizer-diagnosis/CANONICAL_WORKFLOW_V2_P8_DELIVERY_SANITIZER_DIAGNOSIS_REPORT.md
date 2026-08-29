# Canonical Workflow V2 P8 Delivery Sanitizer Diagnosis Report

## Summary
P8 reached delivery after Blueprint, Adapter, P4, P5, and P6 had passed. The archive was not created because the delivery safety gate found a remaining internal generation term in an intended delivered Flyway migration. The archive writer did not run and did not fail.

## Required Exact Lines
Diagnostic Mode = READ_ONLY
Stage 4 Final P5 Status = PASS
Stage 4 Final P6 Status = PASS
P7 Invoked In Final Rerun = NO
P8 Invoked = YES
P8 Overall Status = FAIL
P8 Backend Tests = PASS
P8 Backend Package = PASS
P8 Frontend Build = PASS
P8 zh-CN Build = PASS
P8 Docker Runtime = PASS
P8 Customer Smoke = PASS
Delivery Archive Created = NO
First P8 Failure Stage = DELIVERY_SANITIZER_SOURCE_SCAN
Secret Scan Failed = NO
Absolute Path Scan Failed = NO
Sanitizer Blocked Archive = YES
Archive Creator Failed After Sanitizer Pass = NO
P8 Scan Scope = TOO_NARROW
Real Secret Risk Present = NO
Real Developer Path Leak Present In Intended Delivery = YES
Internal Workflow Artifact Leak Present = YES
Customer Safely Deliverable After Correct Generic Sanitization = YES
P8 Behavior Classification = MULTIPLE
Failure Genericity = SYSTEMIC_P8_DELIVERY_BUG
Stage 4 Customer Changed Since P5/P6 PASS = NO
Post-Fix Full Stage 4 Rerun Required = NO
Recommended Next Action = F
Confidence = HIGH
Framework Changes During Diagnosis = 0
Customer Functional Source Changes During Diagnosis = 0
Additional Full Pipeline Runs Executed = 0

## Failure Chain
- Chronological first raw failure: `DELIVERY_SANITIZER_SOURCE_SCAN`, first finding `.env` in the source customer tree. This raw sanitizer status was fail-closed but later effectively filtered because `.env` was excluded from delivery.
- First effective archive-blocking failure: `POST_COPY_INTERNAL_TERMINOLOGY_SCAN`, file `backend/src/main/resources/db/migration/V93__customer_role_identity.sql`, matched term `Canonical Conversion` on line 1.
- Archive creation was skipped by `delivery_agent.py` precondition checks; `create_archive()` was not called.

## Scan Scope
- `prepare_customer_delivery.py` scans the original source customer and copies included files into the delivery tree.
- P8 then scans the sanitized delivery tree for prohibited files, internal terms, absolute paths, and secret patterns.
- Absolute-path scan currently skips `delivery-manifest.*`; diagnostic grep found developer paths there, so the current path scan is too narrow even though `absolutePathFindings` is empty.

## Env Analysis
- Source customer contains `.env` and `.env.example`; `.env` is blocked by filename and excluded.
- Delivery tree contains `.env.example` only; `.env` is absent.
- No post-copy secret-pattern findings remained, and P8 reported `secretFindings=[]`.

## Pet-Clinic Comparison
- Pet-clinic P8 had raw sanitizer findings too, but `sanitizerEffectiveStatus=PASS`, no post-copy internal strings, and archive creation succeeded.
- The Stage 4 customer differs because it has a newer `V93__customer_role_identity.sql` comment containing `Canonical Conversion Executor V1.9`; P8 only replaces older role identity materializer strings.

## Minimum Generic Fix Surface
- Recommended next action: `F` / `BOUNDED_MULTI_COMPONENT_P8_DELIVERY_FIX`.
- Do not weaken sanitizer rules. Keep `.env`, real secrets, executable absolute paths, internal workflow artifacts, and true internal terms fail-closed.
- Fix should cover delivery-tree generation/sanitization and absolute-path scanning of generated delivery manifests.

## Required Regression Proof Later
- real .env remains blocked
- safe .env.example allowed
- internal workflow directory excluded from source copy
- new and old generated role identity migration comments sanitized or generated customer-safe
- delivery-manifest does not contain developer absolute paths or is excluded from archive
- absolute path in executable source still blocks
- safe delivery tree archives successfully
- real secret prevents archive

CANONICAL WORKFLOW V2 P8 DELIVERY SANITIZER FAILURE DIAGNOSIS COMPLETE
