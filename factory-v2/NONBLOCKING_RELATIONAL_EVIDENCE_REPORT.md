# Nonblocking Relational Evidence V1

## Previous Behavior And Correction

After successful dependency recovery, the Runner stopped on
`relational.domain-storage` and `relational.relationships` NOT VERIFIED. Its
continuation policy allowed only `unsupported-or-ambiguous-assertion`, treating
all other gaps as mandatory blocking evidence failures before build/runtime.

Only those two named relational static checks are now additionally eligible for
non-blocking continuation. They remain NOT VERIFIED / INSUFFICIENT_EVIDENCE and
consume no Fixer budget. Observations retain source evidence, check details and
executionContinued=true, blocking=false, fixerEligible=false.

The static architecture verifier is unchanged. The Runner still blocks other
mandatory gaps, explicit report/check blocking flags and reports with ok=false.
Concrete FAIL remains FAIL and uses the existing mandatory customer failure/repair
handling. This is not permission for arbitrary NOT VERIFIED results to continue.

Safe builds, owned runtime/reset, API/browser, Functional Floor and security
acceptance continue in their normal order. Actual persistence, endpoint execution,
ownership, constraints, transaction/state/duplicate/concurrency evidence requirements
are not removed or replaced with frontend mocks or static guesses. No acceptance
oracle, safety check, runtime persistence mechanism or Provider contract changed.

## Status And Repair Semantics

If required functional/security acceptance succeeds with unresolved architecture
evidence, execution can be COMPLETED, functional PASS, architecture NOT VERIFIED,
and overall PARTIAL according to the existing finalizer. Architecture does not
become PASS merely because functional checks pass. Security status remains independent.

Later recoverable customer build/API/browser failures still reach the existing
Functional Fixer. The shared maximum remains two rounds. Provider, source integrity,
environment/OOM/I/O and critical security evidence failures retain fail-closed
handling. Non-blocking notes do not replace the first actual failure or final blocker.

## Files Changed In This Task

- `factory/runner.py`: localized continuation allowlist and attribution reason/category.
- `tests/test_relational_continuation.py`: new executable static-check/control-flow tests.
- `CONTRACTS.md`: narrow policy documentation.
- This report.

Previous uncommitted dependency-routing changes were preserved, not reverted or
reimplemented. No Fixer prompt, Provider, static architecture engine, timeout, agent,
repair stage or customer-specific rule was added or changed.

## Validation

- 13 new tests cover each relational gap and both together, real static verifier
  results, concrete generic-storage FAIL, explicit/unknown mandatory blockers,
  existing-source execution, subsequent build repair and budget exhaustion,
  persistent-operation failures, critical security gaps, integrity/environment
  failures, machine verdict propagation and first/final failure attribution.
- Focused architecture/dependency/build/repair/attribution/Runner/Functional Floor/
  authorization suites: 183 tests passed in 28.171 seconds.
- Full Factory V2 provider-free regression: 525 tests in 252.821 seconds;
  524 passed, one optional real MySQL integration test skipped, zero failures.
  Includes Provider/receipt, architecture, dependency recovery, functional/safety
  HTTP, real Playwright and native lifecycle regressions.
- Python AST syntax: 59 files passed.
- `git diff --check` and `git fsck --full`: passed.
- Logs: `validation/relational-evidence-20261016/{focused,full}.log`.

## Preservation And Limits

`validation/relational-evidence-20261016/preservation.json` records successful checks
against the previous recovery inventories: original source/evidence, recovered
source, requirements, reference images, all frozen export files and frozen tag.
`post-regression-preservation.json` also rechecks original source/evidence and
the recovered source after the full gate; all three identities still match.
All prior inventoried framework files other than the authorized Runner/contracts
edits remain unchanged. Tag commit remains
`67702d688fb981e1c15feec2c7ecf5ffd1cc7be6`.

Historical customers, Factory V1/root template, Codex settings and Docker resources
were not modified. Real Provider calls: 0. Customer generations: 0.
No real customer recovery benchmark was run. Static relational compliance can
remain unresolved; this task does not establish actual drone persistence or
end-to-end customer correctness. Optional real MySQL integration is not silently
claimed from provider-free control-flow tests.

Recommended next validation, NOT executed: use the preserved previous drone recovery
source (with its validated npm lock) as explicit existing-source input to a fresh
isolated native run, Builder=0, Codex/HTTPS and the unchanged maximum two Fixer
rounds. Run actual builds/runtime/API/browser/Floor/security gates and retain PARTIAL
if architecture evidence remains unresolved. Never overwrite the blocked run.

STOP.
