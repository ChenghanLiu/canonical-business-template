# Product Planner V1.1

Product Planner V1.1 automates P3 only.

It consumes P1/P2 PASS artifacts and produces:

- `product-plan.yaml`
- `customer-build-spec.yaml`
- `planning-result.yaml`
- optional `planning-review-questions.md`

## Responsibility

P3 decides product presentation: locale, terminology, product identity, entry behavior, navigation intent, role landings, maintained UI DNA values, page archetypes, dashboard archetypes, executive analytics plan, demo data plan, media opportunities, semantic media relevance, and P4 handoff structure.

V1.1 adds a preservation invariant: P3 may enrich presentation, but it must not drop or mutate approved P2 semantics. The planner freezes a P2 semantic inventory, reconciles model/fixture output against that inventory, and then derives `product-plan.yaml` and `customer-build-spec.yaml` from the same preserved concepts.

## Boundary

P3 does not acquire media, generate Java/Vue/SQL/Docker/CSS, define Chart.js options, copy customer projects, implement P4, or orchestrate P1-P3 end to end.

## CLI

```bash
python3 requirement-workflow/planner/product_planner.py \
  --requirements requirement-workflow/runs/demo/p1/customer-requirements.yaml \
  --mapping requirement-workflow/runs/demo/p2/canonical-mapping.yaml \
  --role-matrix requirement-workflow/runs/demo/p2/role-capability-matrix.yaml \
  --modules requirement-workflow/runs/demo/p2/module-selection.yaml \
  --extensions requirement-workflow/runs/demo/p2/domain-extension-plan.yaml \
  --mapping-result requirement-workflow/runs/demo/p2/mapping-result.yaml \
  --output requirement-workflow/runs/demo/p3
```

Fixture/live modes follow the P1/P2 model-client boundary. Live mode uses `OPENAI_API_KEY`, optional `OPENAI_BASE_URL`, and `CANONICAL_PRODUCT_PLANNER_MODEL`.

## Validation

The planner validates schema shape, maintained UI DNA values, disabled-module surfaces, role landing conflicts, media coverage, generated-image prohibition, executive analytics, build-spec completeness, and P4 implementation leakage.

V1.1 also validates:

- supporting entity preservation into product plan and build spec
- domain extension preservation into product plan and build spec
- explicit role identity preservation, including `p1RoleId` and display name
- role landing semantics based on capability intent, data scope, self-service vs assigned work, operations queues, management scope, and negative capabilities
- terminology grounding in P1/P2 customer concepts, with fixture/default domain leakage rejected
- media semantic specificity and traceability to actual domain entities, supporting entities, UI DNA, or P1 media needs
- analytics grounding in P1/P2 mapped business sources
- build-spec lossiness via deterministic P2 to P3 comparison

`planning-result.yaml` exposes these V1.1 metrics:

- `supportingEntityPreservationCoverage`
- `domainExtensionPreservationCoverage`
- `explicitRolePreservationCoverage`
- `roleLandingSemanticConflictCount`
- `terminologyDomainConflictCount`
- `mediaSemanticSpecificityIssueCount`
- `analyticsDomainConflictCount`
- `buildSpecLossCount`

P3 `PASS` requires all preservation coverage metrics to be `1.0` and all conflict/loss counts to be `0`.

Role landing rules are semantic rather than name-only:

- customer self-service roles land in `ACCOUNT_CENTER`
- assigned execution workers land in `PERSONAL_WORKSPACE`
- operations staff land in `OPERATIONAL`
- management/admin roles land in `EXECUTIVE`

`ACCOUNT_CENTER` is not a generic authenticated-user landing.

P3 output can be checked with:

```bash
python3 requirement-workflow/tools/validate_workflow_artifacts.py \
  --p3-dir requirement-workflow/runs/demo/p3 \
  --p2-modules requirement-workflow/runs/demo/p2/module-selection.yaml \
  --p2-role-matrix requirement-workflow/runs/demo/p2/role-capability-matrix.yaml
```

`PASS` allows P4. `MANUAL_REVIEW_REQUIRED` and `FAIL` block P4.
