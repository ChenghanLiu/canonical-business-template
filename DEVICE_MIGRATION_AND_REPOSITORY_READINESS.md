# Device Migration And Repository Readiness

Audit date: 2026-09-08. Authoritative working tree:
`/Users/liuchenghan/Developer/canonical-business-template-blackbox`.
The Desktop/iCloud checkout is forbidden and is not an authority or migration source.

## Readiness And Current Mission

The current working tree is not yet clone-ready: essential production files and
tests are untracked, and existing source changes are uncommitted. No commit, push,
transfer, history rewrite, or customer generation was performed in this recovery.
The exact reviewed-commit candidate list is in `REPOSITORY_COMMIT_MANIFEST.md` and
`device-migration-readiness-result.json`. Copying only HEAD would lose the current
runner and engineering fixes. Do not use `git add -A` over this worktree.

The autonomous target remains `COHERENT_FRAMEWORK + HIGH_PROBABILITY_USABLE_DEMO_OUTPUT`.
Controlled-demo reliability is **NOT_YET_PROVEN**. No complete three-system,
unchanged-framework cohort exists. Fresh measurement remains paused while disk
space is below 10 GiB. Only attributable disposable Docker resources were removed;
permission to remove the remaining unattributed unused build cache is pending.
At least 10 GiB free, preferably 20+ GiB, is required before restarting measurement.

## Current Architecture

The production entry is `requirement-workflow/blackbox/canonical_runner.py`.
`campaign_runner.py` only invokes that same entry for several systems.
`artifact_contract.py` controls sole-producer ownership, prerequisite resolution,
validated artifact publication, and readiness traces. `canonical_services.py`
connects the graph to real provider, build, runtime, acceptance, repair, and delivery.
The older P1-P8 blueprint orchestrator is a separate product, not the current runner.

The path is semantic resolution and frozen assumptions, Acceptance Plan and routing,
compiled generation prompt, one whole-app generation, independent engineering,
frozen adapters, API/browser/visual acceptance, bounded repair, portable packaging,
and fresh restore. Missing execution is BLOCKED, executed customer assertion failure
is FAIL, and only legitimate customer findings consume the two-round shared budget.
Initial and final acceptance remain source-bound and distinct. Safe delivery with
findings is not verified acceptance. Screenshots of a login/error page do not prove
core workflows. Customer routes/selectors stay in authored bindings, not framework rules.

## Authoritative State To Preserve

- Commit the full production/test/prompt/schema/configuration changes enumerated in
  the manifest, including the new canonical runner, workspace configuration, Pillow
  dependency declaration, and portable regression entrypoint.
- Preserve existing tracked `backend/`, `frontend/`, Docker/Compose definitions,
  lockfiles, environment examples, and all permanent test fixtures.
- Commit this runbook, the commit manifest, and machine result. Concise architecture
  and engineering decision reports are recommended; bulk evidence is not source.
- Copy `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers` separately:
  50 top-level entries, about 2.16 GiB allocated at audit. It contains unique generated
  applications, adapters, source-bound evidence, and restored references. Preserve
  all unique source and local assets. None is an implicit production dependency.
- Copy `/Users/liuchenghan/Developer/canonical-workflow-blackbox-deliveries` separately:
  three top-level entries, about 81 MiB, containing portable historical deliveries.
  The default `canonical-workflow-blackbox-delivery-verification` root does not exist;
  existing restores are under the customer/evidence trees, not that missing root.
- Preserve the entire current `requirement-workflow/runs` evidence tree outside Git
  as well as the repository history. About 5.3 GiB is present; 10,156 run files totaling
  3,167,799,363 logical bytes are already tracked. Do not remove tracked history here.
  Use a verified external archive with checksums before any later retention cleanup.

There are no new customer applications to discard. Keep A8/B-family/campaign and
coherent-demo sources as historical references, not repeatable clean benchmark runs.
Compact permanent regression reproductions already live under `blackbox/**/tests`;
do not replace those with imports from a historical customer workspace.

## Evidence Policy

Keep small requirement documents, measurement designs, current machine summaries,
architecture decisions and permanent fixtures in Git. Keep screenshots, network
captures, full provider transcripts, archives and unique customer applications in
an access-controlled evidence archive with a checksum index. Build outputs and
caches are not evidence. Historical logs can contain sensitive customer material;
review before publication, even when they do not contain credentials.

Frozen historical paths and hashes must stay unchanged. On another device, retain
an external old-root to archive-location index for reading evidence. Do not rewrite
canonical artifacts or attempt to resume closed lineages by changing their paths.
Only new lineages use the new machine's configured roots. Existing historical run
scripts containing this Mac's paths are not supported launchers.

## Toolchain And Configuration

Supported bootstrap target: POSIX macOS or Linux (WSL2 for Windows), not native
Windows Python: runtime ownership uses POSIX process and file-lock primitives.
The exact observed versions and health commands are in the audit's
`toolchain-health.json`.

| Component | Observed / Required Setup |
| --- | --- |
| Git | 2.39.5 observed; preserve full repository history and review uncommitted state |
| Docker | Engine/client 28.3.3 observed; responsive daemon and permission to run owned containers |
| Compose / Buildx | 2.39.2-desktop.1 / 0.27.0-desktop.1 observed; Compose v2 JSON config support required |
| Java | CLI Corretto 21.0.8; backend POM targets Java 21 and Spring Boot 3.3.4 |
| Maven | 3.9.12 observed, using Homebrew Java 25.0.2; explicitly set JAVA_HOME on the new machine |
| Node / npm | 24.19.0 / 11.17.0 observed; locked Vite engine is `^20.19.0 || >=22.12.0` |
| Python | 3.12.14 observed; use Python 3.12+ with a new virtual environment |
| Pillow | 12.3.0 pinned in `blackbox/requirements-dev.txt`; required for real image validation |
| Playwright | 1.63.0 from frontend lockfile; install matching Chromium and OS dependencies |
| Codex CLI | 0.153.3 observed; managed ChatGPT login verified; configured model `gpt-6-astra` |

The versions above are the verified baseline, not a claim that every older/newer
version works. Use Java 21 for the project target; re-run gates after choosing a
new Maven/JDK combination. Registry access is needed for Maven/npm/Docker/Python
dependencies. Public asset downloads require working HTTPS/DNS and allowed licensed
sources. Source-backed local asset provenance and hashes remain required; no AI images.

Optional operator variables, set before Python imports the framework:
`BLACKBOX_CUSTOMER_ROOT`, `BLACKBOX_DELIVERY_ROOT`, `BLACKBOX_RESTORE_ROOT`.
Defaults are the corresponding `~/Developer/canonical-workflow-blackbox-*` folders.
Native `destination.customerRoot` must equal the configured approved customer root.
Use dedicated absolute roots outside the checkout. Workspace traversal, symlink
escapes, multiple writable roots and the legacy Desktop checkout remain forbidden.
Do not copy this Mac's NVM, Homebrew, or bundled Codex runtime paths into configuration.

`CODEX_MODEL` defaults to `gpt-6-astra`; Spark is rejected. `CODEX_HOME` optionally
selects managed Codex configuration. A cached model catalog is optional; the CLI
remains authoritative when absent. `NODE_PATH` is set by the verifier/adapter host
to the checkout's `frontend/node_modules`. `RUN_STAGE7_LIVE_SMOKE=1` enables the
separately opt-in Docker delivery test; it is not necessary for standard regressions.

## New-Machine Bootstrap

After a reviewed commit or verified complete working-tree copy, enter the new
checkout. Install the toolchain above, then run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirement-workflow/blackbox/requirements-dev.txt
npm ci --prefix frontend
frontend/node_modules/.bin/playwright install chromium
git fsck --full
git diff --check
docker version
docker ps
docker compose version
java -version
mvn -version
codex --version
codex login status
.venv/bin/python -B requirement-workflow/blackbox/canonical_runner.py --graph
.venv/bin/python -B requirement-workflow/blackbox/verify.py \
  --output requirement-workflow/runs/verification-NEW-UNIQUE-ID
```

Set `JAVA_HOME` using the new machine's Java installation before Maven if needed.
On Linux, install Chromium OS libraries using Playwright's `install --with-deps`
procedure. Do not silently skip browser tests when dependencies are unavailable.
The repository-owned verifier runs all 15 gates, including Maven test/package and
frontend build, records logs and counts, and returns failure if any gate fails.
It does not import historical run scripts or generate a customer application.

Authenticate on the new device using the official managed ChatGPT sign-in flow,
then verify with `codex login status`. Never commit/copy login tokens into this repo.
The CLI and authentication setup are described in the
[official CLI documentation](https://learn.chatgpt.com/docs/codex/cli) and
[authentication documentation](https://learn.chatgpt.com/docs/auth).
Git/SSH or credential-manager access is separately required for your chosen Git
remote. Private registry credentials are only needed if your deployment uses them.
No OpenAI API key is required by the selected managed-ChatGPT provider.

## Regenerate, Do Not Migrate

Recreate Maven/npm caches, `node_modules`, `target`, `dist`, build output, virtual
environments, Playwright browsers, Codex runtime binaries/cache, Docker images and
build cache. Keep manifests/lockfiles and source, not installed machine-specific
binaries. Recreate run-owned networks and containers from source Compose.
Do not treat unknown Docker volumes as disposable: export needed application data
separately after confirming ownership. No volumes or unrelated containers were
deleted in this recovery. Temporary restores are regenerable only after source,
archive and verification evidence are independently preserved.

## Resume The Autonomous Mission

First satisfy the storage gate; then run the repository-owned full verifier.
Use fresh duplicate-safe IDs and the canonical runner, never historical `measure.py`.
Preserved proposed cohort: hiring, equipment lending, and translation operations.
The exact raw requirements and `measurement-design-v6.json` are under
`requirement-workflow/runs/coherent-demo-engineering-20260908` and are listed as
compact commit candidates. They were agent-authored under implementation authority,
not independently human-reviewed customer submissions; report that distinction.

Create new configuration/destination JSON inputs outside the new execution folder.
Use `repairRounds: 2`, `timeoutSeconds: 600`, `generationTimeoutSeconds: 3600`,
`aiGeneratedImages: false`, and technical constraints for Java/Spring Boot/Maven,
portable relational storage, coherent demo bootstrap, a domain-appropriate responsive
UI, and licensed real localized assets with provenance. Destination contains a fresh
`runDirectory` and the configured approved `customerRoot`.

```bash
.venv/bin/python -B requirement-workflow/blackbox/canonical_runner.py \
  --requirements /absolute/fresh-requirements.md \
  --configuration /absolute/new-configuration.json \
  --destination /absolute/new-destination.json --preflight-only
```

Only after preflight and sufficient free storage, omit `--preflight-only` to run.
Freeze one framework identity across all three final systems. Preserve raw and
resolved requirements, assumptions, acceptance routing, source identities, actual
execution receipts, and before/after Docker inventories. Track genuine core workflow
execution, not only runtime startup. Customer repair remains at most two rounds with
real rebuild/revalidation. If a material framework contradiction appears, preserve
and close that lineage, fix generically between lineages, run full regression, and
start a fresh cohort. Never edit customer source or frozen oracles manually.

## Interrupted And Closed Evidence

- `coherent-demo-hiring-20260908T150535Z`: environment-blocked, operator-interrupted
  at about 328 MiB free before generation; zero generated apps, not a measurement.
- `coherent-demo-rooms-20260908T135629Z`: completed with findings on the predecessor
  framework; reset-plan handoff and missing repair invocation receipt defects were
  subsequently fixed. Initial API 29 PASS / 25 FAIL / 13 BLOCKED of 67; browser
  40 BLOCKED; visual FAIL. Packaging and restored engineering did not prove acceptance.
- `coherent-demo-maintenance-20260908T104438Z`, `coherent-demo-course-20260908T111832Z`,
  `coherent-demo-wholesale-20260908T121128Z`, `coherent-demo-visitor-20260908T130004Z`:
  closed predecessor engineering evidence, not an unchanged-framework success cohort.

The last pre-storage measurement freeze was
`bdc8693a39ea56fdcfe4eb64192f5ccb7857120ed450370d3a4c07b2e8ee0c3f`, backed by
`coherent-demo-engineering-20260908/verification-10`: 706 Python tests passed,
one opt-in skip, 26 Maven tests passed in each test/package invocation, 15 gates PASS.
The portability changes supersede that source identity; do not resume its hiring run.
Current verification and engineering snapshot are in
`requirement-workflow/runs/storage-recovery-migration-20260908/verification-1` and
`engineering-framework-freeze.json`. This is a verified engineering snapshot, not a
new successful customer measurement. Final counts are in the root machine result.

## Portability And Audit Limits

Production username-specific roots were removed; fresh-home/configured-root tests
exercise confinement. Delivery/repair tests now use isolated temporary roots.
The active black-box runtime has no required old-Mac absolute paths or source
symlinks. Remaining path strings are historical reports/baselines, deliberate
portability/security test vectors, path-safety scanners, or a legacy browser fallback
with environment/PATH alternatives. Do not mass-rewrite them.

No undocumented external source dependency was found. Explicit toolchain/auth and
archived mission evidence are documented here. Cross-device execution has not yet
been performed. Migration readiness therefore requires a reviewed source commit,
verified evidence copy and bootstrap verification on the destination. Nothing has
been staged, committed, pushed, or transferred by this task.
