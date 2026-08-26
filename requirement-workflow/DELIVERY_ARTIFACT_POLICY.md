# Delivery Artifact Policy V1

Canonical development repositories are factories. Generated customer delivery repositories are products.

The final customer deliverable must include runnable source, runtime-required configuration, migrations, Docker files, required demo assets, environment examples, and customer-facing README/deployment documentation. It should normally exclude Canonical workflow policies, requirement compiler artifacts, mapping/planning artifacts, validation reports, browser QA evidence, upstream reports, regression reports, fixtures, prompts, and private build metadata.

## Classification Vocabulary

| Classification | Meaning | Default delivery behavior |
| --- | --- | --- |
| `INTERNAL_BUILD_ARTIFACT` | Requirement, mapping, planning, compiler, or agent build evidence. | Exclude |
| `INTERNAL_VALIDATION_ARTIFACT` | Validation reports, browser QA screenshots, regression evidence. | Exclude |
| `INTERNAL_FRAMEWORK_ARTIFACT` | Canonical framework rules, prompts, fixtures, and policies. | Exclude |
| `RUNTIME_REQUIRED` | File or directory required to build, run, seed, or deploy the customer system. | Include |
| `DELIVERY_DOCUMENTATION` | Customer-facing README, deployment, API, license, or maintenance docs. | Include |
| `DELIVERY_SOURCE` | Backend/frontend/source/scripts/migrations intended for customer delivery. | Include |
| `DELIVERY_OPTIONAL` | Optional customer-facing docs or examples. | Include only when manifest says so |

## Delivery Modes

- `DEMO_SHOWCASE`: includes runnable source, Docker/demo config, demo assets, and demo credentials where intended.
- `CUSTOMER_SOURCE`: includes maintainable source and customer docs; may omit internal demo-only evidence.
- `PUBLIC_REPOSITORY`: may keep useful developer docs, but still excludes Canonical reasoning, regression evidence, prompts, fixtures, and customer acceptance scratch files.

## Runtime Exception

Planning-originated files become `RUNTIME_REQUIRED` when runtime code consumes them. Examples include `config/ui-dna.yaml`, `config/demo-media.yaml`, and `demo-assets/` when fresh demo seeding depends on them.

## Demo Media Exception

For `DEMO_SHOWCASE`, retain `demo-assets/` when fresh Docker/demo seed behavior needs local media. Do not retain internal media audit reports unless the manifest classifies a customer-facing attribution/provenance document as delivery documentation.

## Provenance / License Exception

License or attribution obligations may require retaining a concise customer-facing provenance document. Internal media coverage, QA, or agent reasoning reports remain excluded unless explicitly reclassified.

## Sanitization Gate

P8 delivery acceptance requires:

1. Product acceptance is approved.
2. Delivery manifest is valid.
3. Sanitized staging copy is created without mutating the development project.
4. Runtime-required files are preserved.
5. Obvious secret/local files are absent.
6. Canonical/Golden Master/regression terminology leaks are absent from delivery paths.
7. Delivery build/runtime smoke is performed where applicable.

## Examples

```yaml
artifacts:
  - path: backend/
    classification: DELIVERY_SOURCE
    include: true
    reason: Backend source is part of delivery.
  - path: requirement-workflow/
    classification: INTERNAL_FRAMEWORK_ARTIFACT
    include: false
    reason: Conversion framework is internal.
  - path: config/demo-media.yaml
    classification: RUNTIME_REQUIRED
    include: true
    runtimeDependency: true
    reason: Fresh demo seed uses it.
```

