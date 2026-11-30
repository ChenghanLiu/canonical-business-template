# Recoverable Dependency Failure Routing V1

## Scope

Implemented only in the active development Factory V2. No provider inference,
customer generation, historical customer edits, Docker reset or prune performed.
The frozen tag remains `factory-v2-pre-benchmark-20261015`, commit
`67702d688fb981e1c15feec2c7ecf5ffd1cc7be6`.

## Correction

The drone customer lacked a lockfile. Dependency preparation formerly called
`checked(npm ci)` before test discovery and the SourceFailure repair loop. All
nonzero results became fatal environment findings, so Fixer was never reached.

The npm path now retains the exact command receipt and combines local manifest/lock
inspection with a non-timeout exit 1 and recognized npm diagnostics. Missing or
invalid locks and direct dependency mismatches can become CUSTOMER_CODE_DEFECT /
SourceFailure. Environment evidence overrides customer diagnostics. Unknown failures
stop as UNKNOWN. Missing tooling, network, permissions, disk, OOM/I/O, Provider and
integrity failures are not converted into customer repair attempts.

Dependency failures use the existing Functional Fixer and shared maximum two rounds.
Dependency preparation runs after repairs, before discovery/re-discovery, builds,
runtime and mandatory acceptance. Before any successful discovery, the copied smoke
sources/reset inputs are hash-protected against dependency-repair oracle changes.
A repaired lock alone cannot produce PASS. First failure and final blocker remain
separate, including a later environment failure following an initial customer defect.

## Controlled Lock Preparation

Only after a dependency Fixer round, a still-defective lock may be resolved by the
host in a disposable temporary directory. Only registry-style package declarations
are passed; customer npmrc, scripts, workspaces, overrides and local/git/URL specs
are excluded/refused. The resolver uses empty user/global npmrc files, the official
npm registry, `--package-lock-only --ignore-scripts --no-audit --no-fund`, and a
120-second timeout. npm generates the lock; no integrity hashes are fabricated.
The manifest remains unchanged; a matching lock is required before copying it back.
Normal final dependency installation remains `npm ci`, with its existing lifecycle
behavior unchanged. There is no unconditional `npm install` fallback. Resolver
environment failures stop immediately; unclassified resolution failures stop UNKNOWN.
Unsupported forms remain explicitly unresolved within the same bounded budget.

Builder now explicitly requires matching locks and acknowledges host `npm ci`.
Fixer may correct manifest/configuration but may not install network dependencies.
No new agent, CLI flag, repair budget or Provider receipt exception was introduced.

## Modified Files

- `factory/dependencies.py` (new localized npm helper)
- `factory/runner.py`
- `prompts/builder.md`, `prompts/fixer.md`
- `CONTRACTS.md`
- `tests/test_dependency_repair.py` (new)
- `tests/test_existing_source.py` (owned traversal assertion)
- This report

## Validation

- Focused dependency tests: 23 passed in 15.889 seconds.
- Routing/build/Runner/Fixer/existing-source/attribution tests: 96 passed in 27.058 seconds.
- Includes real local npm, offline, zero-dependency missing-lock EUSAGE and controlled
  resolution followed by successful `npm ci`; other npm subprocess fixtures are synthetic.
- Initial full run: 507 tests, one failure in the old hard-coded traversal allowlist,
  one optional MySQL skip. The assertion was updated to allow ONLY the owned copied
  smoke directories needed for hash protection, retaining no-external-source traversal.
- Final full regression: 512 tests in 252.124 seconds, 511 passed, one optional
  real MySQL integration test skipped, zero failures. Includes Provider/receipt,
  architecture, Functional Floor, authorization/invariant, UI/build/start recovery,
  Runner/Builder/Fixer and real served Playwright regression suites.
- Python AST syntax: all 58 Factory/test Python files passed.
- `git diff --check` and `git fsck --full`: passed.
- Frozen export: all 210 tracked files match the frozen commit; Provider unchanged.
- Original drone result remains FAIL and its original source still has no lock.

Logs: `validation/dependency-failure-routing-20261016/{focused,routing,full}.log`.
No preservation claims depend on rewriting historical evidence. Source writes were
limited to the listed development files and temporary test/evidence outputs.

## Limits And Next Step

Real ECharts registry resolution and a real provider-driven customer recovery have
not been run. This implementation is deliberately not a general package solver;
unrecognized lock/manifest failures stop safely rather than guessing ownership.
The optional real MySQL integration gate is separate from provider-free regression.

Recommended next task, NOT executed: recover the preserved drone source using the
active development native CLI, a fresh output, `--existing-source`, Codex/HTTPS and
`CODEX_MODEL=gpt-6.1-sol`. Builder calls remain zero and Functional Fixer uses at most
two rounds. Do not rerun or alter the frozen failed lineage, and do not add
`--ui-references` to existing-source mode. All native acceptance gates must rerun.
