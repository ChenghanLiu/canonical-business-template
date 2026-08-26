# P7 Auto-Fix / Repair Loop

Purpose: route failures to the phase that owns the cause with bounded retries and clear human-required conditions.

Inputs: `validation-static.yaml`, `validation-runtime.yaml`, failure report.

Outputs: `repair-plan.yaml`, `repair-result.yaml`.

Schema: `requirement-workflow/schemas/validation-result.schema.yaml`.

Gates: repair owner identified, repair level identified, retry count within limit, human-required issues escalated.

Policies: `requirement-workflow/AUTOMATION_PREPARATION.md`.

Failure classes: `REPAIR_OWNER_UNRESOLVED`, `RETRY_LIMIT_EXCEEDED`, `HUMAN_REQUIRED`.

Retry policy: maximum 3 automatic repair iterations, then `MANUAL_REVIEW_REQUIRED`.

Handoff: owning phase P1-P6, or P8 when human review is required.

