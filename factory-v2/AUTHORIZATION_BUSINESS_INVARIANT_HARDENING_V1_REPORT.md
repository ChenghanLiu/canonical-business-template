# Authorization And Business Invariant Hardening V1

Implementation: COMPLETE within the bounded, customer-declared scope below.
Real provider calls: 0. Customer generations: 0. Historical customer edits: 0.

## Existing Mechanisms And Gaps

Existing checklist IDs, endpoint inventory, ordinary Playwright API/browser tests,
roleNavigation, roleDenied, workflow happy/rejected receipts and two-round Fixer
already work. Their semantics were not replaced. Previously an authenticated-header
boolean plus HTTP 403 did not establish the real server-reported role, and rejected
HTTP status did not mechanically establish unchanged observable business state.
Neither declaration tags nor successful endpoints prove cross-workflow eligibility.

## Changes

The concise high-priority Builder authorization contract precedes architecture/UI
guidance: ADMIN IS NOT AUTOMATICALLY A SUPERSET OF USER. Explicit inheritance remains
permitted when required. Builder derives docs/AUTHORIZATION.md from original source
IDs: allow/deny/unspecified, ownership, prerequisites and sensitive least-privilege
assumptions. Missing role mentions are not universal prohibitions. Backend services
must use trusted identity, resource/ownership checks, state/transition preconditions
and suitable transactional concurrency control; UI hiding is not authorization.

Optional safety-checks.json declares at most 12 representative checks, not a full
permission graph. Existing api() receipts gain request/completion ordering and a
redacted-credential fingerprint; safetyCheck() links actual identity GET, mutation
and before/after GET responses in the SAME test/session. DTO wrappers are supported
through bounded ordinary JSON keys. Real server role membership, compatible method,
owned inventoried endpoint, exact expected status and selected durable readbacks
are checked. Generic client validation errors are not role-denial proof.

INVARIANT cases also link an initial read and a successful state-changing trigger;
the same resource's selected state must observably change before the affected
operation, and remain unchanged after denial. Exact business preconditions and
ownership differences remain asserted in ordinary customer test code, not inferred
by a new semantic engine. Ordinary contention tests can verify concrete outcomes;
the generic receipt comparator does not certify database isolation/locking.

Independent safety attachments do NOT enter the old functional-event parser.
PlaywrightSmoke.complete retains original missing sets and conjoins required safety
results. PASS/FAIL/NOT VERIFIED/NOT APPLICABLE remain distinct. Missing required proof
blocks; missing/empty legacy declarations stay visibly NOT VERIFIED without new
verified-coverage claims. Existing declarations cannot be removed/weakened during
repair. API failures retain actual request/status/before/after evidence even when
assertions fail. Existing Fixer receives these findings; no additional agent/call,
stage or repair round is introduced. Details/examples: CONTRACTS.md.

## Historical Evidence

Original source inspected read-only:
`runs/charging-builder-quality-20261010T033157Z-final-verification/source`.
Its personal reservation/start/finish routes lack the later independent role guards;
the shared ownership helper exempts administrative identities. This establishes a
source-level gap, NOT a newly executed historical acceptance FAIL.

Intermediate reservation source has row locks, time intervals/conflict enforcement
and microsecond handling, but not the final personal-role/operating-hours enforcement.
Accepted source inspected read-only:
`/Users/liuchenghan/Developer/ui-reference-experiment/charging-operational-enforcement-20261012T025302Z/source`.
It adds controller/service personal-role guards, operation-specific ownership,
StationHours eligibility and ordered station/resource locks. Presence of these
controls is confirmed; full historical runtime behavior was NOT rerun this task.

Faithful generic localhost fixtures provide real executable comparison: blanket
management-to-personal inheritance yields actual HTTP 200/state mutation and FAIL;
HTTP 403 with a committed side effect also yields FAIL. Correct enforcement PASSes
all ten ordinary API tests: real login tokens, independent roles, other owner,
anonymous/restricted identities, explicit allow, disabled-resource dependency,
repeated transition, conflict and simultaneous contenders. Nine declared checks
are verified; the additional contention assertion observes one successful allocation
and one rejection. No domain endpoints/role names are production assumptions.

## Verification

- Focused final: 30/30 PASS (`focused-final.log`), including three real HTTP/Playwright
  fixture executions with wrapped ApiResponse-style DTOs and intentional defects.
- Architecture regressions: 33/33 PASS (`architecture-regression.log`).
- Final full Factory V2 provider-free suite: 424 total, 423 PASS, 1 SKIP,
  387.503 seconds (`full-regression-final.log`). Skip is the existing opt-in owned
  MySQL integration gate; no Docker/customer runtime was started.
- Frontend vue-tsc/Vite build PASS; pre-existing large-chunk warning remains advisory.
- Relevant existing API/browser and Screenshot-Guided fixtures PASS in full suite.
- Python AST, JSON schemas, JS syntax, whitespace, git diff --check and git fsck --full PASS.
- Initial full regression failure retained: the original quality-contract length
  guard caught the added text (66 lines versus <45). Production prompt was split
  into a concise priority authorization block; the original guard was NOT relaxed.
- Root Canonical/V1, visual references and UI-experiment content hashes match baseline.
  Architecture/Functional/UI Floor, UI profiles, Screenshot-Guided source/prompt,
  provider/runner, result schema, Finisher and media safety modules match baseline.
  Historical customers/requirements/evidence were not written. See preservation.json.

Evidence directory: `validation/authorization-invariant-hardening-20261012T075404Z/`.

## Exact Files Changed

Factory root: `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2`.

- factory/safety.py
- factory/smoke.py
- starter/frontend/smoke/support.mjs
- starter/frontend/smoke/safety.mjs
- prompts/builder.md
- prompts/fixer.md
- CONTRACTS.md
- tests/test_safety.py
- tests/test_safety_http.py
- tests/fixtures/safety.api.spec.mjs
- AUTHORIZATION_BUSINESS_INVARIANT_HARDENING_V1_REPORT.md

Only run-local verification logs/receipts are additionally created.

## Limits And Next Benchmark

No natural-language permission-completeness oracle, exhaustive mutation coverage,
security attestation, live historical customer proof or universal concurrency proof
is claimed. Selection/meaning of representative checks remains Builder responsibility
plus human review. Helpers/customer assertions are trusted local code. Current
identity proof expects a server role array and explicit Authorization credentials;
cookie-only/other identity DTOs and non-JSON/oversized readbacks are unsupported by
this helper contract, not permission PASS. HTTP body receipts retain the existing
3000-character limit; selected keys do not prove unobserved database state unchanged.
Unsupported scopes must remain unverified; NOT APPLICABLE requires genuine scope
absence. No domain-specific production rules or new policy executor was added.

Recommend, DO NOT RUN: one fresh non-charging customer benchmark with explicit
independent roles, owner-restricted mutation and a requirement-backed eligibility
transition; require its real negative cases/readbacks through unchanged native
acceptance and the existing maximum two functional repair rounds.

STOP. No next task/real generation/visual stage was started.
