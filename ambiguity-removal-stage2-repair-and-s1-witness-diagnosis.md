# Diagnosis and bounded design

Recorded before production implementation. Scope: current blackbox framework only;
historical V1/V2, B-series, source and generated acceptance remain read-only.

## A: ambiguity authority

`requirement_resolution.py` permits HUMAN_REQUIRED, instructs it for incomplete
rules/contradictions, and derives a HUMAN_REQUIRED artifact status. `compiler.py`
skips semantic compilation on that status and marks required semantic ambiguities
blocking. `quality.py` translates both into NEEDS_REQUIREMENT_CLARIFICATION.
The plan schema documents the same policy. Frozen-plan consumers correctly demand
PASS; historical campaign runners use that result and are not editable production
entry points. Current resolution already hashes decisions and resolved text into
the plan; preserve that identity and downstream frozen-input protection.

Change: implementation-authorized intake policy; model selects explicit assumptions,
including low-confidence choices, with no HUMAN_REQUIRED output mode. Preserve
legacy mode as non-blocking metadata when reading compatible records. Semantic
ambiguity notes describe chosen interpretations, never replace required obligations.
Keep source coverage/schema/identity validation: missing or malformed provider output
is a technical failure, not a requirement-quality verdict. Freeze assumption notes
with the plan and supply them to generation/repair through existing protected plans.

## B: early repair gap

`boundary.stage2_findings` already emits canonical customer findings.
`bounded_repair.route_findings` is owner-based, but real repair initialization
unconditionally requires all Stage 3/4/5 manifests. There is no early verification
context and no persistent system-level round ledger across separate entries.
Historical S1 thus never entered repair. Reuse run_bounded_repair with a real Stage 2
revalidator that independently rebuilds, tests, validates assets and starts/cleans
owned Compose runtime before any later acceptance continuation. Add one durable,
workspace-bound two-round ledger consumed before every provider invocation.
Preserve later acceptance semantics. Add explicit repairability to canonical findings.

Stage 2 currently labels HTTP >=500 customer-owned from status alone and retries
GET / every 100ms for the whole timeout. Collect request/body fingerprints and owned
backend logs; end early only after repeated consistent 500 responses, retain bounded
waiting for connection/startup/503 conditions, and require customer stack evidence
before declaring the 500 repairable. Invalid authoritative URLs remain FRAMEWORK.

## C: original S1 forensic trace

Original: V2 s1-community-rooms-zh adapter-generation/host-harness-checks/
harness-check-results.json; case 12-real-browser-distinct-storage-and-no-body-mutation-wait.
Obligation: SYNTHETIC-HARNESS-ONLY; no frozen business ACC obligation was executed.
Modality: synthetic Chromium readiness. Producer: generated harness_checks.js line 24.
Consumer: generated browser-runtime.js target() line 5, called by UI.click/mutation.
Selector: role=button, exact name=保存. Endpoint: intercepted synthetic.invalid/save,
POST returns 204. Expected: click the synthetic save button, observe 204 and output.
Actual: Selector absent without independent control witness.

Root cause experimentally reproduced using real Chromium: route.fulfill supplies
contentType=text/html and a UTF-8 body with no charset/meta. document.characterSet
is windows-1252, rendered button text is mojibake, and exact selector count is zero.
The identical body with text/html; charset=utf-8 yields UTF-8 and selector count one.
Owner: ACCEPTANCE_BINDING (generated harness fixture), independent of HTTP 500.
The control exists in markup, but the served accessible name does not match binding.
The exact selector correctly refuses to guess. No generic witness fix is justified.
The original V2 run used generated executable harnesses despite the framework's
documented FROZEN_BINDINGS + DETERMINISTIC_HOST_RUNTIME authoring contract. That is
historical orchestration nonconformance, not proof that the deterministic host SDK
failed. Do not regenerate or edit that historical harness.

S1 primary customer failure: backend root GET / returns 500; retained runtime logs
show NoResourceFoundException through cn.neighborhood.Errors. The synthetic witness
failure is a separate adapter defect, not a dependent symptom. Earlier missing
Playwright NODE_PATH was a separate host invocation setup failure.

## Verification

Add policy/assumption freeze tests, real early verification repair fixtures, explicit
noncustomer exclusions, cross-entry round accounting, stable-500 ownership tests and
isolated browser charset reproduction. Run focused and full regression plus Maven,
frontend, syntax and repository gates. No new campaign or customer generation.
