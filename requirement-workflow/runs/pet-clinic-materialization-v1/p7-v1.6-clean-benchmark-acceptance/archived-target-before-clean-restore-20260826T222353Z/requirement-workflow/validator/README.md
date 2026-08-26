# P5 Validation Agent V1.1

P5 is a read-only workflow validation phase. It validates a materialized
customer project against approved P1/P2/P3 artifacts and P4 evidence, then
emits structured findings and a bounded repair handoff without repairing or
regenerating anything.

## Contract

```bash
python3 requirement-workflow/validator/validation_agent.py \
  --project /path/to/customer-project \
  --p1-dir requirement-workflow/runs/<lineage>/p1 \
  --p2-dir requirement-workflow/runs/<lineage>/p2-v1.1 \
  --p3-dir requirement-workflow/runs/<lineage>/p3-v1.1 \
  --p4-dir requirement-workflow/runs/<lineage>/p4-v1.7-attempt10-real-execution \
  --output-dir requirement-workflow/runs/<lineage>/p5-v1-validation \
  --backend-url http://localhost:8093 \
  --frontend-url http://localhost:8094
```

Outputs:

- `validation-result.yaml`
- `validation-result.json`
- `validation-summary.md`
- `repair-handoff.yaml`
- `repair-handoff.json`
- `findings.yaml`

Overall status is one of:

- `PASS`
- `REPAIR_REQUIRED`
- `BLOCKED`

## Read-Only Behavior

Default execution performs deterministic static checks and safe HTTP probes.
It does not edit Canonical code or customer code.

Build/test commands are available only with `--run-builds`, because Maven and
Vite write build outputs such as `target/` and `dist/` inside the customer
project.

Runtime probes can be disabled with `--skip-runtime-probes` when Docker/runtime
is intentionally unavailable.

P5 records `customerFunctionalChangesByP5` through representative functional
file hashes before and after validation. P5 may write only under its output
directory and isolated temporary validation space. It does not delete
`node_modules`, `target`, `dist`, Docker volumes, or caches to recover space;
low disk is reported as an environment blocker.

## Check Registry

Each check declares:

- `checkId`
- `category`
- `requiredInputs`
- `executionMode`
- `applicability`
- `failureSeverity`
- `repairScopeHint`
- `repairClassHint`

Findings use controlled categories and severities from the P5 V1 request and
include repair ownership/classification without performing repairs.

## Finding Contract

Every finding includes:

- stable `findingId`
- deterministic `fingerprint`
- `checkId`
- controlled `category`, `severity`, `status`, `confidence`, `detectedBy`
- structured `evidence`
- upstream references where available
- `repairScope`
- `suggestedRepairClass`
- affected files/routes/apis/roles/modules

Finding IDs and fingerprints are stable for unchanged inputs. Duplicate
findings with the same fingerprint are collapsed.

## Repair Handoff

`repair-handoff.yaml` and `repair-handoff.json` are the authoritative input
package for future P7. They contain only actionable findings, repair groups,
upstream escalations, and environment blockers. PASS check evidence remains in
`validation-result.*`.

P5 detects, classifies, groups, and hands off.

P7 will later consume the handoff and decide how to repair. P5 does not emit
unrestricted implementation prompts.

## Repair Routing

Repair scope answers: where is the earliest correct layer to fix this?

- `CUSTOMER_CODE`: generated customer implementation or post-generation
  corruption.
- `P4_FRAMEWORK`: the executor/materializer failed despite valid upstream
  planning.
- `P3_PLAN`: the product/build plan omitted or contradicted an approved mapping.
- `P2_MAPPING`: mapping lost or misrepresented P1 intent.
- `P1_REQUIREMENT`: the requirement is contradictory or impossible as written.
- `ENVIRONMENT`: infrastructure prevents validation; not a code repair.
- `UNKNOWN`: evidence is insufficient; P5 must not guess.

Future orchestration should route `P4_FRAMEWORK` to framework hardening, route
P3/P2/P1 scopes back upstream, and keep environment blockers out of P7 customer
code repair queues.
