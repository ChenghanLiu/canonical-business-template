# Workflow Report Tools

These scripts are report-oriented checks for converted fixture projects. They do not modify source files.

| Script | Purpose |
| --- | --- |
| `customer_facing_term_scan.py` | Flags likely leftover template/generic terms in frontend, backend resources, and README files. |
| `java_layer_mixing_scan.py` | Reports Java files that appear to combine entity, repository, service, and controller layers. |
| `route_nav_role_scan.py` | Collects static route and navigation role/permission evidence for manual review. |
| `action_traceability_scan.py` | Maps normalized role-action entries to implementation evidence files. |
| `localization_scan.py` | Reports likely visible untranslated UI literals so localized builds get manual review before acceptance. |
| `validate_conversion.py` | Runs Conversion Validator v1 and writes consolidated console, JSON, and Markdown reports. |
| `validate_workflow_artifacts.py` | Validates Canonical Conversion Workflow V1 artifacts, phase transitions, cross-artifact references, and repair routing. |
| `verify_v2_baseline.py` | Verifies the frozen Canonical Workflow V2 executable framework hash manifest before normal generation. |
| `run_canonical_workflow_v2.py` | Runs the normal Canonical Workflow V2 interface from requirements plus a name or output path, delegating to the orchestrator. |
| `../compiler/requirement_compiler.py` | Compiles raw `.md`/`.txt` customer requirements into P1 `customer-requirements.yaml` artifacts and controlled P1 results. |
| `../mapper/canonical_mapper.py` | Maps P1 PASS requirements into P2 Canonical mapping artifacts without product planning or customer code generation. |
| `../planner/product_planner.py` | Plans P3 product presentation and P4 handoff artifacts without media acquisition or customer code generation. |
| `prepare_customer_delivery.py` | Creates a sanitized copy/staging directory from a delivery manifest without mutating the source project. |

Example:

```bash
python3 requirement-workflow/tools/customer_facing_term_scan.py /path/to/project --output /path/to/project/reports/customer-facing-term-scan.md
```

Localization example:

```bash
python3 requirement-workflow/tools/localization_scan.py /path/to/project --output /path/to/project/reports/localization-scan.md
```

Conversion Validator v1 example:

```bash
python3 requirement-workflow/tools/validate_conversion.py \
  --project /path/to/converted-project \
  --spec /path/to/converted-project/docs/productization \
  --output-dir /path/to/converted-project/reports/conversion-validator-v1 \
  --docker-ps
```

Outputs:

- `conversion-validation.json`
- `conversion-validation.md`
- console status summary

Automated checks include customer-copy leakage, generic seed leakage, architecture/layer preservation, route/nav role-surface evidence, role-action traceability, media/feature wiring, feature-completeness claim mismatches, spec artifact traceability, optional build/test hooks, and manual visual QA reminders.

Status model:

- `FAIL`: a hard conversion contract is broken, such as customer-visible media upload paths that store assets but never render them, backend-only required actions, layer collapse, or feature-completeness claims contradicted by wiring evidence.
- `WARNING`: static evidence suggests follow-up is needed, such as migration-only generic seed text, incomplete action evidence, or missing optional productization artifacts.
- `MANUAL_REVIEW`: the validator cannot judge product/visual quality from source alone.
- `SKIPPED`: an optional input or execution hook was not supplied.
- `PASS`: no issue found by that check.

Optional feature manifest:

```yaml
features:
  banner:
    required: true
    customerVisible: true
    media:
      ownerType: BANNER
      slots:
        - IMAGE
  venue:
    required: true
    customerVisible: true
    media:
      ownerType: VENUE
      slots:
        - COVER
        - GALLERY
```

Place the manifest at `conversion-validation.yaml`, `conversion-validation.yml`, or in the supplied spec directory. A starter lives at `requirement-workflow/templates/conversion-validation.yaml`.

The validator is intentionally evidence-oriented. It does not replace browser-based visual QA or human acceptance, and conversion agents must explain warnings instead of silently ignoring them.

Canonical Workflow V2 normal generation:

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py \
  --requirements ~/Desktop/my-system-requirements.md \
  --name "我的管理系统"
```

Default generated-system workspace:

```text
~/Desktop/canonical-workflow-benchmarks
```

The normal interface verifies the frozen V2 baseline before generation and refuses baseline drift unless `--allow-baseline-drift` is explicitly supplied.

Baseline verifier:

```bash
python3 requirement-workflow/tools/verify_v2_baseline.py \
  --repo /Users/liuchenghan/Desktop/canonical-business-template
```

Workflow artifact validation example:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --fixture requirement-workflow/fixtures/valid-ski-v1
```

Repair routing example:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py --repair DEAD_SURFACE
```

Requirement Compiler V1 offline example:

```bash
python3 requirement-workflow/compiler/requirement_compiler.py \
  --input requirement-workflow/compiler/fixtures/inputs/simple-valid.md \
  --fixture requirement-workflow/compiler/fixtures/model-responses/simple-valid.json \
  --output requirement-workflow/runs/p1-valid
```

Canonical Mapper V1 offline example:

```bash
python3 requirement-workflow/mapper/canonical_mapper.py \
  --input requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml \
  --output requirement-workflow/runs/p2-grocery
```

P2 output validator example:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --p2-dir requirement-workflow/runs/p2-grocery \
  --p1 requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml
```

Product Planner V1 example:

```bash
python3 requirement-workflow/planner/product_planner.py \
  --requirements requirement-workflow/mapper/fixtures/customer-requirements/grocery.yaml \
  --mapping /tmp/p2/canonical-mapping.yaml \
  --role-matrix /tmp/p2/role-capability-matrix.yaml \
  --modules /tmp/p2/module-selection.yaml \
  --extensions /tmp/p2/domain-extension-plan.yaml \
  --mapping-result /tmp/p2/mapping-result.yaml \
  --output /tmp/p3
```

Delivery sanitizer dry-run example:

```bash
python3 requirement-workflow/tools/prepare_customer_delivery.py \
  --project requirement-workflow/fixtures/delivery/valid-project \
  --manifest requirement-workflow/fixtures/delivery/valid-project/delivery-manifest.yaml \
  --dry-run
```

Delivery staging example:

```bash
python3 requirement-workflow/tools/prepare_customer_delivery.py \
  --project requirement-workflow/fixtures/delivery/valid-project \
  --manifest requirement-workflow/fixtures/delivery/valid-project/delivery-manifest.yaml \
  --output /tmp/customer-delivery
```
