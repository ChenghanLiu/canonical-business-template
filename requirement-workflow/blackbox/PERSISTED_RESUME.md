# Persisted Compatibility and Bounded Resume

Disk presence and native PASS text are not completion authority. New canonical
runs write `provenance/<capability>/intent.json`, `outputs.json`, and `commit.json`.
Only the final atomic receipt commits the output and dependency/contract identities.
The progress trace is telemetry. Historical artifacts are never overwritten.

## Inspection

Use the same supported Python and the run's original input JSON files:

```sh
python3 -B requirement-workflow/blackbox/canonical_runner.py \
  --requirements /absolute/frozen-requirements.md \
  --configuration /absolute/configuration.json \
  --destination /absolute/destination.json --resume-plan
```

This does not execute providers or capabilities. It reports REUSABLE, STALE,
INCOMPATIBLE, INCOMPLETE or UNKNOWN for each DAG artifact, reasons, earliest work,
downstream invalidation, provider possibility, generation need and repair authority.
UNKNOWN is not reusable. Relevant contracts, not timestamps or whole-framework
revision alone, determine compatibility. Business truth is never migrated.

A valid source plus stale engineering selects independent engineering verification,
not generation. The result is a plan, not permission to replay unfinished side
effects. A repairable current CUSTOMER finding and native guards remain mandatory.

## Supported Continuation Boundaries

- `RealAcceptanceRevalidator(...)(customer, fresh_attempt, resume_from=old_revalidation)`
  verifies a committed Stage-3 checkpoint before work. It rebuilds on a fresh owned
  runtime, verifies build identity, reuses immutable Stage-3 observations and runs
  Stage 4 with the native reset, then Stage 5. Old runtime URLs/state are historical.
- `resume_committed_revalidation(customer, operation_path, fresh_attempt, revalidator)`
  verifies a committed repair/source/context and runs only revalidation. It does
  not reserve a round or call a provider. A RESERVED operation without a source
  commit blocks automatic provider replay, even after restart.
- `resume_portable_delivery(prior_output, fresh_output, fresh_restore_root, run_id,
  accepted_source_hash, acceptance_results, runtime, restore_verifier=None)` verifies
  the original archive commitment and uses that exact zip for new restore evidence.
  An archive without a restore commit is incomplete, never VERIFIED or UNRESOLVED.
- `--publish-report /new/evidence/canonical-result.json` (instead of `--resume-plan`)
  reconstructs only a report from fully compatible native outcomes. It never calls
  generation, authoring, repair or acceptance, and refuses historical/customer paths.

## Legacy Artifacts

`legacy_binding_compatibility` accepts an unchanged pre-envelope native freeze only
when its completion receipt commits the exact manifest/module, plan, dependency
contract and host validation. It never stamps current contracts onto old files.
Legacy command adapters and unproven artifacts remain UNKNOWN. Top-level old runs
without journal provenance are not silently hydrated into the canonical scheduler.
Use equivalent native completion proof when available; otherwise recompute only an
explicitly authorized derived stage. No acceptance semantics migration is supported.

## Intentional Limits

There is no automatic full-DAG replay, provider retry engine, recovery of uncommitted
source edits, or reinterpretation of partially written resolver outputs. Mutable
repaired source has its own repair commitment; it is not an alias for pre-repair
acceptance evidence. Interrupted Stage 3 itself reruns, and Stage 4/5 continuation
currently restarts at the committed Stage-3 boundary, not mid-browser case.
Provider retries and repair budget ownership remain governed by the native pipeline.
