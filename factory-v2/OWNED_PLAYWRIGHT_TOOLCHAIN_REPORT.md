# Factory-Owned Playwright Toolchain V1

## Ownership Correction

The prior drone run executed customer-local Playwright 1.51.1, which requires
Chromium 1161; only newer 1234/1243 binaries were present. Package installation
passed but browser launch failed. Ordinary smoke reporting treated that failure
as an executed customer test, permitting it into the mixed API/browser Fixer input.

The authoritative installation is now the existing
`factory-v2/starter/frontend/node_modules` installation. Both starter manifest
and lock pin **Playwright 1.63.0** exactly; playwright-core is verified at the same
locked version and required Chromium/headless revision is **1243**. No second
installation, new package manager, new agent or browser service was introduced.

CLI: `starter/frontend/node_modules/playwright/cli.js`, executed explicitly by Node.
Config/test/helper `playwright/test`, `playwright` and `playwright-core` resolve to
the same Factory installation. Customer package/lock/node_modules are not changed
and no longer select this acceptance dependency.

## Module Isolation

Discovery and each acceptance invocation copy the complete self-contained customer
`frontend/smoke` tree byte-for-byte into the invocation's run-local `.runner/smoke`.
Its sibling node_modules points only to Factory's existing dependency installation.
Node executes from `.runner`, not from customer package ancestry. Relative smoke
helpers/assets remain together. No import rewriting, custom JS loader, test/oracle
edits or acceptance threshold changes are used. A thin owned config wrapper
preserves ordinary config options and relative smoke test directories, but rejects
external testDir, alternate browsers/channels/executables and remote connections.
Original declarations are still
read from customer source for integrity/completeness checks.

Smoke inputs may not introduce nested package manifests, node_modules or symlinks.
External customer-source/package imports are outside the self-contained smoke
contract; they are not supplied via fallback customer dependencies. This is module
dependency isolation, **not an OS sandbox for hostile arbitrary test code**.
Explicit external/absolute imports or custom browser fixtures must not be treated
as adversarial-code confinement guarantees. No such guarantee is claimed.

## Cache And Readiness

Use the persistent standard OS Playwright cache. On this Mac:
`/Users/liuchenghan/Library/Caches/ms-playwright`.
An operator-set absolute PLAYWRIGHT_BROWSERS_PATH is supported; relative paths or
`0` are rejected; staging rejects caches inside customer/invocation workspaces.
Node startup injection paths are cleared for the owned runner;
automatic browser downloads are disabled. No cache revisions are removed.

Preflight checks the pinned declarations, installed Playwright/core versions,
module/CLI paths, browser revision and executable access, then performs a blank
headless launch (5-second launch timeout, 12-second outer process timeout). This
runs before Builder/Provider work. Each discovery/invocation verifies resolution
again; browser acceptance additionally repeats the bounded launch probe. API
discovery does not run a full browser scenario. Receipts retain exact tool paths,
cache, executable and actual readiness error/output. This cannot guarantee future
host health after the probe or certify any customer UI behavior.

Browser preparation remains an explicit infrastructure operation documented in
README, never an automatic customer-stage install. No npm install/ci or browser
download was executed for this implementation; existing cached binaries were used.

## Attribution And Budget

Readiness failures are ENVIRONMENT_FAILURE / UNSAFE. Playwright launch errors
with confirmed missing executable/dependencies are intercepted before ordinary
test summarization, preserving the raw Playwright JSON/command receipt. No
customer Fixer invocation follows those errors. An unexplained launch error
retains UNKNOWN / INSUFFICIENT and stops rather than establishing a page failure.

Real page assertions and application failures remain ordinary execution evidence
for the Generic Recoverability Gate. UNKNOWN cause remains distinct from repair
eligibility. Existing two-round budget, Provider receipts, source integrity,
rebuilds, Functional Floor and security/invariant proof rules remain unchanged.
No historical native verdict was reclassified or overwritten.

## Files Changed

- New `factory/browser_toolchain.py`: owned staging, environment and readiness gate.
- New `tools/check_browser_toolchain.mjs`: deterministic metadata/module checks and
  bounded blank launch, no installer or customer code execution.
- New `tools/owned_playwright_config.mjs`: ordinary-config boundary validation,
  not a module loader or test rewrite.
- `factory/smoke.py`: use owned CLI and staged modules, recheck readiness, distinguish
  browser-launch errors before ordinary summaries.
- `factory/runner.py`: readiness in existing pre-Provider preflight.
- `starter/frontend/package.json` / `package-lock.json`: exact Playwright pin only.
- New `tests/test_browser_toolchain.py`: real isolation/readiness/page-failure tests.
- `README.md`, `CONTRACTS.md`, this report and new task-local validation evidence.

Existing unrelated development changes were preserved, not reset.

## Validation

- New ownership/readiness suite: **12 tests passed, 15.957 seconds**. Customer
  1.51.1 and 1.63.0 poison modules cannot override config/test/core/CLI resolution;
  no-Playwright/no-framework fixture also executes real Chromium successfully.
  Customer manifest/lock/source snapshots remain unchanged.
  Additional cases reject customer-local caches and runtime/testDir overrides.
- Existing real HTTP/Playwright suite: **5 tests passed, 27.643 seconds**.
- Focused Generic Recoverability/Maven/dependency/existing-source/Visual-First/
  Functional Floor/security/Provider suite: **168 tests passed, 37.489 seconds**.
- Real bounded launch: **PASS**, pinned 1.63.0 / revision 1243, existing shared cache.
- Missing-cache preflight test uses a real Node readiness probe and an empty cache;
  Builder/Fixer are never called, repair rounds stay zero and nothing downloads.
- Real page assertion failure produces real FAIL evidence and remains TRUSTED /
  Fixer-eligible through the existing gate. Known and unexplained launch failures
  follow the separate safe-stop paths.
- Final full provider-free Factory V2 regression: **553 tests in 279.932 seconds**,
  **552 passed, 1 skipped**, zero failures/errors. The skip is the opt-in owned
  real MySQL reset integration gate (`FACTORY_V2_MYSQL_TEST=1`), not a PASS.
  Final log: `validation/owned-playwright-toolchain-20261017/full-current.log`.
  Earlier full run before the final config boundaries also passed 551 tests
  (one skip); its separate log is retained.
- Python AST: **61 files passed**. Git fsck --full and diff --check passed.

Logs and raw launch receipt are in
`validation/owned-playwright-toolchain-20261017/`. Initial development failures
are retained: an assumed older internal Playwright registry API was replaced by
the public executablePath API; a new test Mock was corrected to provide an empty
usage list. No customer acceptance assertion was weakened to resolve those failures.

## Preservation And Limits

Frozen tag remains `factory-v2-pre-benchmark-20261015` at
`67702d688fb981e1c15feec2c7ecf5ffd1cc7be6`. Historical drone sources/evidence,
requirements, reference images and frozen export are inventoried before/after.
The recorded before/after hash maps compare exactly equal, including all recorded
drone recovery directories and the frozen export. Receipts:
`validation/owned-playwright-toolchain-20261017/preservation-{before,after}.json`.
Other customer projects, V1, root Canonical Template, Docker resources/settings
and global Codex configuration were not modified.

Real Provider calls: **0**. Customer generations: **0**. Browser downloads: **0**.
No real customer benchmark/recovery, packaging or delivery change occurred.
No claim of improved real customer success rates is made.

Remaining boundaries: tests/config/helpers must be self-contained smoke inputs;
this does not sandbox arbitrary JS or certify custom browser fixtures. The
readiness executable check uses Playwright's public Chromium executable path,
and the real headless probe additionally validates the actual headless installation.
Existing unrelated malformed safety-proof evidence is not fixed by this task.

Recommended next validation, **not executed**: authorize a fresh native
existing-source acceptance run from the preserved latest repaired drone source,
verify the same owned toolchain executes real browser scenarios, and independently
check API, UI, Functional Floor and safety proofs. Preserve all previous failures;
do not reinterpret this provider-free regression as customer acceptance PASS.

STOP.
