# Pre-Benchmark Baseline Freeze

Annotated tag: `factory-v2-pre-benchmark-20261015` (the requested baseline label; validation may complete on the following UTC date).

This snapshot freezes Factory V2 source, prompts, tests/fixtures, starter, visual reference assets, tools, schemas and relevant root documentation. It does not change production behavior. Existing V1/root changes are deliberately outside the scoped commit. Customer runs, validation directories, dependencies, build output, credentials, local environment files and delivery ZIPs are excluded, not deleted.

Validation receipts, environment versions, commit/tag identities and per-file SHA-256 inventory live in the local ignored directory `validation/pre-benchmark-freeze-20261016T005531Z/`. Read its final `BASELINE_MANIFEST.json` and `BASELINE_REPORT.md` for the exact result; the manifest is outside the committed source to avoid a circular commit hash.

## Restore Without Disturbing Existing Work

From the repository, export into a new empty directory, rather than resetting the dirty primary checkout:

```sh
mkdir -p /path/to/new-empty-baseline
git archive factory-v2-pre-benchmark-20261015 factory-v2 | tar -x -C /path/to/new-empty-baseline
cd /path/to/new-empty-baseline/factory-v2
mkdir -p validation
```

Use Python 3.11+, a compatible JDK/Maven and Node/npm installation. Install frontend dependencies with `npm ci --prefix starter/frontend`. Provision the Playwright Chromium runtime expected by the installed Playwright version. The exact validated versions are recorded in the external manifest. Maven's local dependency cache is not part of Git; restore requires normal dependency provisioning where necessary. Docker Desktop/Engine and Compose are required for real customer runtimes, but this freeze does not start them.

One existing architecture regression reads two historical textbook sources under `runs/`. They are intentionally not committed as customer workspaces. A small external supplemental archive of only the files used by this regression is retained with the local freeze receipts, with its SHA-256/file inventory. To repeat the full suite on an exported checkout, extract that retained archive into the restored `factory-v2` directory before running:

```sh
tar -xzf /path/to/retained/historical-architecture-fixtures.tar.gz -C /path/to/new-empty-baseline/factory-v2
python3.11 -B -m unittest discover -s tests -v
npm run build --prefix starter/frontend
```

The Git tag alone is an exact Factory source baseline, not a self-contained dependency cache or historical-customer fixture archive. Do not claim all tests are independently reproducible without their documented external fixtures. The optional real MySQL reset integration test remains skipped unless its explicit required environment is enabled; skip is not PASS.

## Preserved Limits

- Unsupported noncritical architecture assertions may remain NOT VERIFIED; completed functional acceptance can have overall PARTIAL.
- UI Floor may not recognize every valid global CSS pattern.
- Builder runtime improvement is not established by repeated real benchmarks.
- Media completeness and task-oriented UX require human review.
- Windows runtime portability is not fully established.
- Full autonomous end-to-end customer success rate remains unproven.

No real provider call, customer generation, Docker reset/prune or remote push is part of this freeze. This document is not authorization to start the next benchmark.
