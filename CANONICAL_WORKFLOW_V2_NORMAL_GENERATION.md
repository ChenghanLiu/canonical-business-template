# Canonical Workflow V2 Normal Generation Interface

Interface Version = 1.0

The normal interface turns a raw requirements file into a generated customer system without using the long benchmark acceptance harness.

## Minimal Run

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py \
  --requirements ~/Desktop/my-system-requirements.md \
  --name "我的管理系统"
```

## Custom Output

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py \
  --requirements ~/Desktop/my-system-requirements.md \
  --output ~/Desktop/my-system
```

## Required Inputs

- `--requirements`: readable, non-empty `.md` or `.txt` requirements file.
- `--name` or `--output`: a human display name for default workspace layout, or an exact customer project output path.

Optional inputs include `--workspace`, `--delivery-output`, `--run-id`, `--run-dir`, runtime URLs, `--resume`, and `--max-repair-rounds` from `0` to `2`.

## Default Workspace

The default generated-system workspace is:

```text
~/Desktop/canonical-workflow-benchmarks
```

It can be overridden with `--workspace` or `CANONICAL_WORKFLOW_V2_WORKSPACE`.

With `--name`, the normal layout is:

```text
<workspace>/<safe-slug>/
  requirements/
  customer/
  delivery/
  run-summary/
```

With `--output`, the requested output is the generated customer project. The run summary is written beside it as `<customer-name>-run-summary`.

## Baseline Gate

Normal generation starts with:

```bash
python3 requirement-workflow/tools/verify_v2_baseline.py --json
```

Default mode is strict. If the baseline verifier reports drift, the normal interface returns `BASELINE_DRIFT` and does not run the orchestrator. The explicit `--allow-baseline-drift` flag permits a `NON_BASELINE_RUN`, never a frozen V2 run.

## Output Safety

Existing non-empty customer and delivery targets are refused unless `--resume` is supplied. The normal interface does not silently overwrite or delete user output.

Project names preserve the human-readable display name while deriving a filesystem-safe slug. Path traversal in project names or output paths is rejected.

## Status Model

- `COMPLETE`: orchestrator completed and delivery passed.
- `TRUTHFULLY_BLOCKED`: generation reached a bounded blocker such as validation or repair budget.
- `ENVIRONMENT_BLOCKED`: required local dependencies or runtime prerequisites are unavailable.
- `BASELINE_DRIFT`: frozen baseline verification failed in strict mode.
- `FAILED`: orchestration or delivery failed.
- `INTERRUPTED`: the user interrupted the normal interface.

## Result Files

Each run writes:

```text
run-summary/result.json
run-summary/result.yaml
run-summary/NORMAL_GENERATION_REPORT.md
```

The compact result includes baseline identity, requirements source/hash, stored requirements path, workspace paths, phase statuses, repair rounds, archive identity, first blocking owner/reason, and the internal run artifact directory.

## Internal Pipeline

The interface delegates to the existing canonical orchestrator:

```bash
python3 requirement-workflow/orchestrator/workflow_orchestrator.py \
  --requirements <requirements.md> \
  --run-id <run-id> \
  --customer-output <customer-dir> \
  --delivery-output <delivery-dir>
```

The normal interface does not duplicate Semantic Blueprint, Adapter, P4, P5, P6, P7, or P8 logic.

Benchmark Acceptance Harness Used During Normal Generation = NO
