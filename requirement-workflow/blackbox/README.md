# Canonical Black-Box Production Runner

Future customer runs and campaign measurements use `canonical_runner.run`.
`campaign_runner.run_campaign` is only a batch wrapper around that same entry.
Historical B/V/stable-track scripts under `runs` are immutable evidence, not
launcher templates. The older P1-P8 blueprint workflow is a separate product.

```python
from canonical_runner import run

result = run(requirements_path, {"runId": unique_run_id}, {
    "runDirectory": absolute_fresh_evidence_directory,
    "customerRoot": approved_customer_root,
})
```

Run the CLI from the repository root:

```bash
python3 requirement-workflow/blackbox/canonical_runner.py --graph
python3 requirement-workflow/blackbox/canonical_runner.py \
  --requirements /absolute/requirements.md \
  --configuration /absolute/configuration.json \
  --destination /absolute/destination.json --preflight-only
```

Omit `--preflight-only` to execute a **live** production run. Do not do so during
structural regression. Configuration accepts `runId`, `technicalConstraints`,
`timeoutSeconds` (1..600), `generationTimeoutSeconds` (1..7200, default 1800), and
the unchanged two-round repair ceiling. The native managed Codex provider/model
configuration remains authoritative; Spark and AI-generated images are forbidden.
Use the approved Developer customer root for native portable delivery. Evidence
inside the framework belongs under `requirement-workflow/runs`; customer source
must be outside the framework. Destinations must be fresh and disjoint.

## Portable Setup

Use Python 3.12+, Java 21, Maven 3.9+, and the Node version supported by the
locked frontend dependencies (validated with Node 24.19.0). Install Docker with
Compose v2 and the Codex CLI; authenticate Codex separately with managed ChatGPT
login. No credentials belong in this repository.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirement-workflow/blackbox/requirements-dev.txt
npm ci --prefix frontend
frontend/node_modules/.bin/playwright install chromium
.venv/bin/python -B requirement-workflow/blackbox/verify.py \
  --output requirement-workflow/runs/verification-NEW-UNIQUE-ID
```

Linux browser installations may also need Playwright's documented OS libraries
(`playwright install --with-deps chromium`). Run all commands from the checkout.
The verifier uses the active Python and PATH, sets the host Playwright module path,
and writes only to a fresh evidence directory. It executes all 15 gates, returning
nonzero for any failure. The existing live Docker delivery smoke remains opt-in
with `RUN_STAGE7_LIVE_SMOKE=1`; a skipped smoke is not live-delivery proof.

Workspace roots default to `~/Developer/canonical-workflow-blackbox-customers`,
`~/Developer/canonical-workflow-blackbox-deliveries`, and
`~/Developer/canonical-workflow-blackbox-delivery-verification`. Set the absolute
`BLACKBOX_CUSTOMER_ROOT`, `BLACKBOX_DELIVERY_ROOT`, and `BLACKBOX_RESTORE_ROOT`
environment variables **before launching Python** to choose different roots.
These are operator configuration, never customer-generated instructions.
The native destination's `customerRoot` must match the configured approved root.
Use dedicated roots outside the checkout, home root, and filesystem root.
Traversal, symlink escape, multiple writable roots, and the legacy Desktop
checkout remain forbidden. Existing evidence keeps its original absolute paths;
never rewrite frozen artifacts to relocate them.

`CODEX_MODEL` defaults to `gpt-5.6-terra` (GPT-5.6 Terra); an explicit override
applies to all provider-backed stages with no automatic escalation or fallback.
`CODEX_HOME` optionally selects Codex's
managed configuration directory. A local model catalog, when present, is checked;
without one the CLI remains authoritative. Browser binaries, Maven/npm caches,
and Codex's managed login are installed/reconfigured on the new machine, not
copied into Git. Historical `runs/*/verify.py` files are evidence only: use the
repository-owned verifier above.

## Contracts

The three external roots are requirements, configuration and destination.
Preflight validates the entire capability graph without creating customer source
or post-generation placeholders. `ArtifactStore.require(id)` selects the sole
producer, resolves prerequisites, validates the complete output set, then publishes
it. Consumers never create missing dependency files themselves. Failed producers
are not silently retried. `artifact-readiness-trace.json` records authority,
prerequisites, observing dependencies, consumer IDs, states and producer invocations.

Stage-owned transactions are registered as bounded bundles: ACCEPTANCE contains
plan/coverage/freeze, GENERATION_PROMPT contains prompt/manifest/UI brief,
FROZEN_BINDINGS contains the native API/browser/visual/reset manifests, and
DELIVERY_RESULT contains delivery manifest/archive/restore evidence references.
The runner owns each bundle's exact paths. Individual source files/images are not
separate pipeline artifacts. Interfaces record hashed source evidence, not a new
route/login language. The binding author reads the actual source and writes only
its isolated bindings directory. Native host freeze and real acceptance still
validate bindings against a served runtime.

The complete interface inventory is a protected file referenced by absolute path
and SHA-256 in the authoring prompt, not an inline payload. The host verifies the
file identity before authoring; no source evidence is truncated to fit provider
input limits. Local Maven `.m2` dependency caches are excluded from source hashes,
interface inventory, repair accounting, validation copies and portable packages.
Project `.mvn` configuration and wrapper inputs remain part of source identity.

## Failure Semantics

Lifecycle READY means the artifact is valid, not that customer acceptance passed.
Non-PASS execution receipts are DEGRADED and keep their findings. Reporting and
safe packaging observe dependency failures without pretending the dependency is
ready. Structural graph defects fail before generation. Frozen-input or source
identity violations can never produce a successful report.

The native Stage 2/Stage 6 ledger shares the two-round limit. Native Stage 3,
clean-state Stage 4 and Stage 5 execute through RealAcceptanceRevalidator.
Verified delivery requires its full evidence and exact final source identity.
Safe packaging after findings retains unaccepted identity and
`deliveryFullyVerified=false`, even if restored engineering succeeds. Unsafe
secrets, source boundaries or asset execution policy prevent packaging.

Regression replaces expensive provider/runtime boundaries only. Passing mocked
structural E2E is not proof of a live customer benchmark or delivery smoke.
