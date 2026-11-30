# Unresolved Delivery Semantics

## Result

The framework now distinguishes delivery verdict from obligation and run
execution state without weakening the existing VERIFIED gate.

- `VERIFIED`: existing PASS delivery path only.
- `UNRESOLVED`: best-known source packaged after trustworthy canonical
  validation and exhausted bounded customer repair, with remaining findings
  all customer-owned and repairable.
- `NOT_ESTABLISHED`: non-PASS packaging evidence that is not eligible for
  unresolved delivery, including validator, framework, provider, and
  environment failures.

## Previous Root Cause

The existing `package_with_findings` helper could archive and restore a
non-accepted candidate, but reported `COMPLETED_WITH_FINDINGS` without an
explicit delivery verdict. The non-accepted branch was reachable for any
non-PASS snapshot, so it did not prove repair exhaustion or customer ownership.
The normal `PortableDelivery.acceptance_gate` correctly required PASS and could
not represent a safe unresolved package.

The read-only audit is preserved at:
`requirement-workflow/runs/unresolved-delivery-audit-20260921/UNRESOLVED_DELIVERY_AUDIT.md`.

## Implementation

Changed:

- `requirement-workflow/blackbox/canonical_runner.py`
  - validates explicit delivery verdicts;
  - keeps PASS coupled to `VERIFIED`;
  - exposes the delivery verdict in the final canonical result.
- `requirement-workflow/blackbox/canonical_services.py`
  - adds the narrow unresolved eligibility fence;
  - preserves unresolved obligations and eligibility evidence;
  - labels successful best-known package/restore as `UNRESOLVED` only when
    eligible and restore integrity passes;
  - leaves ineligible non-PASS paths `NOT_ESTABLISHED`.
- `requirement-workflow/blackbox/delivery/portable_delivery.py`
  - labels the existing successful path `VERIFIED` and all non-PASS starts
    `NOT_ESTABLISHED`.
- `requirement-workflow/blackbox/tests/test_canonical_runner.py`
  - adds deterministic repair-exhaustion, multiple-finding, restore,
    framework/provider/environment, missing-validation, and compatibility
    coverage.

The VERIFIED acceptance gate and two-round repair budget are unchanged.

## Eligibility

UNRESOLVED requires a coherent source snapshot, canonical acceptance with
source identity and immutability evidence, final remaining findings, repair
status `REPAIR_BUDGET_EXHAUSTED`, all remaining findings customer-owned and
repairable, no artifact failures, successful package/restore integrity, and no
non-customer blocker. Aborted or untrustworthy runs cannot receive this
verdict.

## Controlled Fixtures

- Repair success: existing canonical fixture remains `PASS` / `VERIFIED`.
- Repair exhaustion: deterministic `CUSTOMER_UI` failure produced an archive,
  preserved the unresolved obligation, restored the source, and returned
  `UNRESOLVED` with `deliveryFullyVerified=false`.
- Multiple customer findings: both IDs were retained.
- Framework/provider/environment findings and missing canonical validation:
  `NOT_ESTABLISHED`, never `UNRESOLVED`.
- Restore/package failure: no unresolved delivery claim.

## Verification

Focused suites:

- Canonical runner: 50 PASS
- Delivery/restore: 65 PASS, 1 intentional opt-in live-smoke skip

Authoritative full gate:

- Stage 1: PASS, 161 tests
- Stage 2: PASS, 310 tests
- Stage 3: PASS, 24 tests
- Stage 4: PASS, 33 tests
- Stage 5: PASS, 17 tests
- UI diversity: PASS, 8 tests
- Stage 6: PASS, 264 tests
- Stage 7: PASS, 65 tests, 1 intentional opt-in live-smoke skip
- Maven test/package: PASS
- Frontend build: PASS
- Python/Node syntax: PASS
- `git diff --check`: PASS
- `git fsck --full`: PASS

Full receipt:
`requirement-workflow/runs/stage2-resilience-20260906T092329Z/unresolved-delivery-semantics-full-regression-20260921/verification-result.json`

Framework hash before: `c207202074e0ccc29fd3ed5fd188beb2cded33ee6f52c38a29e092ee01391f38`

Framework hash after: `90b733480687463034de3989a7be4f893a9ffe0fb7a2dc5c3655248778ebea4d`

The hash change is limited to this authorized generic framework implementation
and its permanent regression coverage. No provider or customer generation was
invoked, and no historical customer evidence or customer source was modified.

The framework is ready for a fresh manually authorized `rq.md` run. That run
was deliberately not started here.

