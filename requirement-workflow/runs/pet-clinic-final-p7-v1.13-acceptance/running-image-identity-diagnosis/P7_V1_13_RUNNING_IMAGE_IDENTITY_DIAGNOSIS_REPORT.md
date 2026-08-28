# P7 V1.13 Running Image Identity Diagnosis Report

## Verdict

Primary failure class: `RUNNING_IMAGE_LOOKUP_PARSER_BUG` with HIGH confidence. V1.13 failed closed correctly, but its running-image observer was buggy.

The exact cause is that `run_command()` retains only `outputTail = stdout[-3000:]`. `running_frontend_container_identity()` calls `docker inspect <containerId>` and then attempts `json.loads(inspect.outputTail)`. Current `docker inspect` output is 9466 characters, so the retained tail starts in the middle of JSON and cannot be decoded. The JSONDecodeError is swallowed, leaving `image = ""`, `composeImageId = ""`, and `labels = {}`.

Raw Docker inspection of the current frontend container returns non-empty immutable identity:

- `.Image`: `sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055`
- `.Config.Image`: `canonical_business_template-frontend`
- `com.docker.compose.image`: `sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055`
- final intended image: `39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055`

V1.13 normalization would have matched `.Image` after removing `sha256:`. The value was never reached because the inspect JSON parse failed.

## Transaction Comparison

| Transaction | Intended Image | Container Used | Observed Running Image | Inspect Status | Failure |
| --- | --- | --- | --- | --- | --- |
| `P6-RG-001-attempt-1` | `c15ef99794326fb631bee096ba41057d92af47ddb7581e7b394220a90041b693` | `8e589f40f09cb2216e5a4c5cdf3926305f65ba012def87652ab76eef33d87a61` | `EMPTY` | `PASS` | `RUNNING_IMAGE_MISMATCH` |
| `P6-RG-002-attempt-1` | `266e3a18912db07f37711ec88a0ae01873a5226540519e3c8ba066a868ce5f06` | `a89029e293e4d95ab5b6ca7532a3579ca828c3af6aa59917ea3c19c1d97e7735` | `EMPTY` | `PASS` | `RUNNING_IMAGE_MISMATCH` |
| `P6-RG-003-attempt-1` | `39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055` | `f9a1ef03a08eb81cb3cc031506869f2abdacdc4fc6f99bca16a1738e6dcf47db` | `EMPTY` | `PASS` | `RUNNING_IMAGE_MISMATCH` |

All three failures share the same observer mechanism: container ID was found, helper status was `PASS`, but parsed image fields were empty.

## Required Exact Lines

`Diagnostic Mode = READ_ONLY`
`P7 V1.13 Modified = NO`
`P6 V1.1 Modified = NO`
`Orchestrator V1.0 Modified = NO`
`Customer Functional Source Changes = 0`
`Additional Repair Rounds Executed = 0`
`Additional Full Acceptance Runs = 0`
`V1.13 Transaction Failure Reason = RUNNING_IMAGE_MISMATCH`
`Recorded runningImageId During Acceptance = EMPTY`
`Post-Run Running Image Identity Available = YES`
`Post-Run Running Image Matches Intended Image = YES`
`Container Reference During Verification Valid = YES`
`Docker Inspect .Image Returns Non-Empty = YES`
`Docker Inspect .Config.Image Returns Non-Empty = YES`
`P7 Exact Lookup Helper Returns Non-Empty = NO`
`Stale Container Reference Detected = NO`
`Post-Recreate Observation Race Detected = NO`
`Image Identity Parsing Bug Detected = YES`
`Image ID Normalization Bug Detected = NO`
`Compose PS Parser Incompatibility Detected = NO`
`Running Image Observation = BUGGY`
`Fail-Closed Behavior = CORRECT`
`Primary Failure Class = RUNNING_IMAGE_LOOKUP_PARSER_BUG`
`Architectural Owner = P7_DOCKER_COMMAND_HELPER`
`Recommended Next Action = A`

## Hard Gate Answers

- 1_exactIntendedImageIdP7Built: final transaction intendedImageId=39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055
- 2_exactContainerP7Inspected: final transaction containerId=f9a1ef03a08eb81cb3cc031506869f2abdacdc4fc6f99bca16a1738e6dcf47db
- 3_containerReferenceValidAtInspectionTime: YES by non-empty compose ps result, PASS container status, and docker exec artifact collection; current final container still exists
- 4_dockerInspectFieldP7Read: top-level .Image and Config.Labels.com.docker.compose.image from docker inspect JSON
- 5_rawDotImageReturns: sha256:39c65dff2540745c226a9bdd5deff11a8ed2d46210d90bc8b57750c75bedd055
- 6_rawConfigImageReturns: canonical_business_template-frontend
- 7_didP7ParseRawCorrectly: NO
- 8_didNormalizationEraseOrCorrupt: NO
- 9_didP7InspectOldContainerAfterRecreate: NO evidence
- 10_recreateTimingRaceWindow: NO evidence from current stable/timing checks; no retry exists but parser bug is sufficient
- 11_composeOutputFormatDiffers: NO for compose ps -q; JSON mode also exposes image label
- 12_exactP7HelperReproducesEmptyNow: YES
- 13_allThreeFailuresSameObserver: YES
- 14_actualRunningContainerUsedIntendedImage: YES for final transaction/current container
- 15_failClosedCorrectEvenIfObservationBuggy: YES
- 16_boundedCodeAreaOwner: P7_DOCKER_COMMAND_HELPER / P7_IMAGE_IDENTITY_OBSERVER

## Recommended Scope

HARDEN_P7_RUNNING_IMAGE_IDENTITY_OBSERVER by making Docker inspect identity extraction use non-truncated stdout or docker inspect --format for .Image and com.docker.compose.image, with ID normalization tests; do not change repair strategy, P6 semantics, Docker cache, or host dist authority.
