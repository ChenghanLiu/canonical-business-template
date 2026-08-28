# P7 Auto-Fix / Repair Loop

Purpose: route failures to the phase that owns the cause with bounded retries and clear human-required conditions.

Inputs: `validation-static.yaml`, `validation-runtime.yaml`, failure report.

Outputs: `repair-plan.yaml`, `repair-result.yaml`.

Current P7 repair agent: V1.16. Accessibility repairs distinguish the source repair target from the generated DOM target and now also distinguish broad P6 check status from exact repaired target status. A repair is kept only when build safety passes, runtime asset freshness is attested, fresh P6 BrowserSample evidence proves the exact target is present and passes P6-equivalent accessible-name semantics, and the bounded regression guard passes. A sibling accessibility failure may keep the broad P6 check failing without forcing rollback of a verified repaired target; that sibling remains open for full P6 revalidation. Source text containing an accessibility attribute, absence from `missingControlNames`, ambiguous target evidence, missing target evidence, or unavailable evidence is not sufficient by itself. Element Plus input, select, and upload accessible-name repairs are selected only from rendered-DOM-proven strategies, and unknown Element Plus controls fail closed as `NO_PROVEN_REPAIR_STRATEGY`. V1.16 preserves Docker runtime identity, running image observation, transaction, rollback, and repair-attempt budget semantics.

Schema: `requirement-workflow/schemas/validation-result.schema.yaml`.

Gates: repair owner identified, repair level identified, retry count within limit, human-required issues escalated.

Policies: `requirement-workflow/AUTOMATION_PREPARATION.md`.

Failure classes: `REPAIR_OWNER_UNRESOLVED`, `RETRY_LIMIT_EXCEEDED`, `HUMAN_REQUIRED`.

Retry policy: maximum 3 automatic repair iterations, then `MANUAL_REVIEW_REQUIRED`.

Handoff: owning phase P1-P6, or P8 when human review is required.
