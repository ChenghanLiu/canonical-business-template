# Generic Recoverability Gate V1

## Correction

The last drone recovery completed npm preparation, continued past relational static
limitations and repaired UI Floor, but stopped on a current Surefire test error.
`LocalEngineering.compile()` required recognized compiler diagnostics or a short
assertion-exception whitelist. A different executed test exception became a plain
RuntimeError outside the existing SourceFailure/Fixer loop even with budget left.

The ordinary build path no longer requires a particular exception/compiler-error
type. A small shared evidence gate separates UNKNOWN cause from repair eligibility:

- Commands must have a matching saved receipt, normal completed nonzero execution
  and usable output. Surefire failures/errors require fresh valid XML, executed
  failing cases and consistent counters, regardless of exception type.
- The copied source must remain in its authorized run scope with starter anchors
  intact, without source symlinks/special files (existing dependency/build-cache
  exclusions are retained and not traversed). Existing Provider/integrity guards
  remain in force. Known environment/infrastructure failures override repair.
- Host-produced executed acceptance summaries, compiler/startup diagnostics and
  deterministic validator reports are usable evidence, not an agent's PASS claim.
- UNKNOWN failures with trusted evidence can enter the existing Fixer. Cause is
  not automatically relabeled CUSTOMER_CODE_DEFECT. A generic dependency-resolution
  message or registry 404 alone does not establish infrastructure unavailability.
- Missing, stale, malformed, oversized or unexecuted evidence stops safely. Timeouts
  and abnormal termination do not become ordinary customer repair or prove a cause.

## Direct Repair, Diagnostics And Budget

Direct repair receives current command/cwd/exit code, bounded diagnostics, original
receipt paths, relevant test/file stacks, invocation round and remaining-budget /
previous-attempt context. Full source/requirements/oracle constraints are unchanged.
Factory reruns dependencies, discovery/integrity, builds and required acceptance.
A provider-completed repair is not acceptance; repair and revalidation outcomes are
recorded separately. No third invocation or extra agent/repair pipeline exists.

Current CodexProvider exposes only its existing workspace-write role invocation;
it has no verified read-restricted diagnostic mode. No prompt-only read-only agent
mode was added. Incomplete evidence gets bounded deterministic inspection of owned
artifacts, then an explicit diagnostic-unavailable stop if trust cannot be established.

The deterministic reader uses kernel O_RDONLY handles, no-follow component traversal
and an authorized root. Unrelated paths, symlinks, directories/devices/FIFOs are
rejected; JSON/XML reads are bounded to 8 MiB. It executes no evidence-provided code
or installation commands and provides no mutating diagnostic operations. This is
NOT a sandboxed autonomous diagnostic agent or a new Provider capability.

The existing two-round invocation counter is the only budget. No Provider diagnostic
invocation is currently supported or silently charged; insufficient trust cannot
launch a hidden diagnostic/repair call or use a separate pool. Future Provider
diagnostics would need a proven read-only boundary and the same counter.

## Fatal Boundaries And Independent Truth

Confirmed Provider/auth/capacity failures, untrustworthy completion, source/workspace
integrity violations, missing infrastructure, OOM/I/O/filesystem/disk/permission
failures still stop. Provider code, authentication, HTTPS/model routing, timeouts and
transport retry rules are unchanged. Runtime startup/reset health safeguards remain.

No architecture threshold, persistence requirement, Functional Floor, security /
authorization assertion or customer delivery rule was relaxed. Architecture gaps
remain NOT VERIFIED; successful required functional/security checks with unresolved
non-blocking architecture evidence still yield PARTIAL, not PASS. The final full
smoke remains a non-reentrant final acceptance step under the existing lifecycle.

## Attribution

Existing findings retain first failure and final blocker. Added optional metadata:
executionTrust, repairMode, fixerRound, repairResult and revalidationResult. The
known/unknown category stays independent. Budget-exhausted final findings are not
eligible for another invocation. The result and native report use the same records.
Original raw failures are not mutated when adding Fixer history/budget context.

## Files Changed In This Task

- `factory/recoverability.py` (new compact gate and read-only evidence reader).
- `factory/runner.py`, `factory/dependencies.py`, `factory/reporting.py`.
- `factory/runtime.py` (SourceFailure docstring only).
- `CONTRACTS.md`, this report.
- `tests/test_recoverability.py` (new).
- Existing build/dependency/startup/autonomous/relational/recoverable-routing test fixtures were updated
  for complete command receipts, usable diagnostics and the intentional UNKNOWN /
  insufficient-trust semantics; acceptance success assertions were not weakened.

No Builder/Fixer prompt, generation strategy, Provider or new state machine changed.
Pre-existing development modifications were preserved, not reset.

## Validation

- Focused combined routing/architecture/dependency/security/existing-source tests:
  205 passed in 34.890 seconds.
- Final generic gate + Maven routing tests: 30 passed in 6.406 seconds, including
  14 new tests using real local subprocess receipts and descriptor/path permissions.
- Final boundary/real-Playwright/recoverable-routing tests: 31 passed in 28.450
  seconds, including 16 generic tests after packaging/cache-boundary coverage.
- Final full Factory V2 provider-free regression: 541 tests in 251.138 seconds;
  540 passed, 1 skipped, zero failures/errors. The skipped test is the opt-in
  owned real MySQL reset integration gate (`FACTORY_V2_MYSQL_TEST=1`), not a PASS.
  Final log: `validation/generic-recoverability-20261016/full-current.log`.
- Python AST: 61 files passed. `git diff --check`, `git fsck --full`: passed.
- Evidence/logs: `validation/generic-recoverability-20261016/`.

Initial focused/full failures were inspected, not hidden: the gate now refuses incomplete
receipt fixtures, and UNKNOWN dependency failures intentionally become repairable.
An older environment fixture was made explicit about repository unavailability;
generic unresolved-dependency text alone is not proof of an environment defect.
The skipped/unexecuted test fixture still cannot pass; it now stops for insufficient
trust rather than spending another unrestricted repair call. Full regression also
exposed an overly strict check of the Playwright fixture's host dependency-cache
symlink; the gate now uses the pre-existing source/cache exclusion boundary while
continuing to reject business-source escapes. A packaging failure after passing
tests is not mistaken for a missing failing-test XML report. Previous-attempt
context uses the actual Fixer invocation number, not the failure-origin round.
Scope/budget/mandatory
acceptance assertions remain in place.

## Preservation And Limits

Frozen tag remains `factory-v2-pre-benchmark-20261015`, commit
`67702d688fb981e1c15feec2c7ecf5ffd1cc7be6`; frozen export checked byte-for-byte.
Original benchmark, both drone recovery folders, requirements and reference hashes
are captured in `preservation-before.json` and `preservation-after.json` under the
validation evidence directory; exact before/after equality passed, including the
unchanged Provider file hash. Other historical customers were not edited.
Real Provider calls: 0. Customer generations: 0. No Docker reset/prune or real
customer recovery benchmark occurred. No claim of improved customer success rate.

Limits: genuinely restricted Provider diagnosis is not implemented; incomplete
evidence can still stop with budget unused. Environment detection remains bounded
and conservative, not a root-cause oracle. Trustworthy execution permits bounded
repair but does not establish customer ownership or final correctness. The optional
real MySQL integration gate is separate from provider-free regression.

Recommended next experiment, NOT executed: a fresh native existing-source recovery
from the preserved V2 copied customer, Builder=0, gpt-6.1-sol/HTTPS, maximum two
current-run Fixer invocations. Verify the real Surefire error reaches Fixer, then
rerun all mandatory acceptance. Preserve prior runs and architecture limitations.

STOP.
