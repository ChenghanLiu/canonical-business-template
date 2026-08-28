# P7 V1.12 Runtime Deployment Path Diagnosis Report

## Required Lines

Diagnostic Mode = READ_ONLY
P7 V1.12 Modified = NO
P6 V1.1 Modified = NO
Orchestrator V1.0 Modified = NO
Customer Functional Source Changes = 0
Additional Repair Rounds Executed = 0
Additional Full Acceptance Runs = 0
P6 Frontend URL = http://localhost:8094
P6 Host Port = 8094
P6 Serving Container = canonical_business_template-frontend-1
P6 Serving Compose Project = canonical_business_template
Local Dist Entry Asset = /assets/index-HIKwe_ZQ.js
Frontend Container Entry Asset = /assets/index-BOaW6a17.js
HTTP Served Entry Asset = /assets/index-BOaW6a17.js
Browser Loaded Entry Asset = /assets/index-BOaW6a17.js
Rebuilt Image Matches Running Container Image = YES
P7 Refresh Compose Project Matches P6 Serving Project = YES
P7 Refresh Working Directory Correct = YES
Docker Build Context Correct = YES
Current Dist Included In Frontend Image = NO
Frontend Container Recreated From Rebuilt Image = YES
Multiple Pet-Clinic Frontend Stacks Running = NO
P6 Targets Expected V1.12 Stack = YES
Nginx Document Root Matches Image Dist Destination = YES
Docker Build Cache Is Primary Cause = YES
V1.12 Drift Detection = CORRECT_TRUE_POSITIVE
First Deployment Divergence Stage = DIST_TO_IMAGE
Primary Root Cause = MULTIPLE_DEPLOYMENT_PATH_ERRORS
Architectural Owner = MULTIPLE
Recommended Next Action = G

## Central Finding

The current customer `frontend/dist` references `/assets/index-HIKwe_ZQ.js`, but the P6-serving frontend container filesystem and HTTP runtime serve `/assets/index-BOaW6a17.js`. The browser evidence from the frozen P6 run also loaded `/assets/index-BOaW6a17.js`.

First exact divergence: `DIST_TO_IMAGE`. Local dist stops matching at the Docker image/container filesystem boundary.

## Source To Runtime Trace

- Source rollback: succeeded; P7 rollback evidence shows restored source hashes match the baseline for EntityMediaEditor, FilterBar, and SearchInput.
- Local rollback `npm run build`: produced host dist `/assets/index-HIKwe_ZQ.js`.
- Frontend Dockerfile: builds inside Docker from `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.12/frontend`; it does not copy host `frontend/dist`.
- `.dockerignore`: excludes `dist/`, so the validated host dist cannot enter the image build context.
- P7 `docker compose build frontend`: ran from `/Users/liuchenghan/Desktop/pet-clinic-final-p7-v1.12`, same project and service that P6 uses, but BuildKit reused cached `COPY . .` and `RUN npm run build` layers.
- Container recreation: Compose recreated and started `canonical_business_template-frontend-1`, but from image `sha256:31ddd5bfb4acc64c5015528f92b12a657425503d91e9b7448a036a5e134ed2a9`, whose filesystem still contains Aug 26 assets.
- Container and HTTP: Nginx `/usr/share/nginx/html/index.html` references `/assets/index-BOaW6a17.js`; HTTP serves the same asset.

## Identity Matrix

| Layer | Index Identity | Entry Asset | Entry Hash |
| --- | --- | --- | --- |
| customer frontend/dist | `953cc4b9e7e42be637927a9b73256b0106719568847208638e08137caff7f873` | `/assets/index-HIKwe_ZQ.js` | `a7f7748d3a536cdd171b1e62acef53901d93ed2f3275a709651ba4f13df004ce` |
| frontend Docker image/container filesystem | `e64a7088b10f47ff7e63e37235c857ca2ddcd5b2429c8fbac0a5c099c42f8169` | `/assets/index-BOaW6a17.js` | `d068ac1fb9d580bc5652c607f0e079024232e4785ea6c8430f8f26fba527a147` |
| HTTP served runtime | `e64a7088b10f47ff7e63e37235c857ca2ddcd5b2429c8fbac0a5c099c42f8169` | `/assets/index-BOaW6a17.js` | `d068ac1fb9d580bc5652c607f0e079024232e4785ea6c8430f8f26fba527a147` |
| P6/browser-loaded runtime | `from P6 browser asset identity` | `/assets/index-BOaW6a17.js` | `d068ac1fb9d580bc5652c607f0e079024232e4785ea6c8430f8f26fba527a147` |

## Classification

V1.12 drift detection was `CORRECT_TRUE_POSITIVE`. The runtime P6 accessed really did not serve the restored/current dist.

Primary root cause: `MULTIPLE_DEPLOYMENT_PATH_ERRORS`. The host dist artifact used for P7 freshness comparison is not included in the frontend image, and Docker build cache reused the old Docker-internal dist. Secondary causes: `DIST_NOT_INCLUDED_IN_IMAGE`, `DOCKER_BUILD_CACHE_STALE`.

Recommended next action: `G` / `BOUNDED_MULTI_COMPONENT_RUNTIME_IDENTITY_FIX`. Scope: harden the runtime identity path across P7 deployment refresh and the customer frontend Docker template so the artifact P7 validates is the artifact P6 serves.
