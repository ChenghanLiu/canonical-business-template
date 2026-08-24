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
