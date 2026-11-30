# Final Evidence Capability and Restore Simplicity Review

## Single Mechanism

The generic addition is `evidenceScopeId`, owned by the runtime lifecycle. Project
identity still owns Docker resources; evidence scope identifies an observation
instance. Restart can retain the project while changing the evidence scope.
Replacement destroys only the owned deployment, creates a new owned project and
volumes from the same source, and exposes the resulting current-instance receipts.

The proven missing producer lifecycle is now executable through
`ctx.replaceRuntime()`. `LIFECYCLE/replaceRuntime` returns the actual completed
replacement receipt; `LIFECYCLE/bootstrap` invokes the existing frozen read-only
callback at the new initialization boundary. These remain distinct observations.
Neither a reset nor a restart is relabelled as fresh deployment.

## Freshness

- Scope rotates before start, restart, cleanup and replacement, including failure.
- Retained handles and their nested objects check scope on access. Immutable audit
  snapshots preserve history but cannot be imported as current producer receipts.
- Producers must return the current scope. Mismatch or scope change during
  acquisition is blocked rather than relabelled.
- Completed lifecycle receipts require matching scope, runtime, binding and plan.
- Sessions, browser contexts, action responses and dependencies are invalidated
  when the host reports a scope change; subsequent calls use host-owned URLs.
- Valid handles and completed bootstrap receipts may be reused in the same scope.
- No stale fallback, implicit deployment retry, or business-action replay exists.
- Primary/cascade keys include the scope, separating failures across deployments.

This adds one lifecycle dimension, not an evidence-version graph. The existing
declared-capability alternatives loop remains the routing mechanism. Literal
branch count is not claimed to decrease: freshness checks and an owned lifecycle
operation are new, bounded checks. No patch-case dispatch table was introduced.

## Scope Review

| Question | Answer |
| --- | --- |
| Runtime/deployment identity added to evidence lifecycle? | YES, one evidence scope |
| Stale handles structurally invalidated? | YES, including retained nested handles |
| Domain-specific rule? | NO |
| Language-specific rule? | NO |
| Label or route exception? | NO |
| Fixed-port fallback? | NO |
| Another domain/runtime using these supported mechanisms needs framework changes? | NO |

An unsupported runtime technology may still require its own legitimate generic
runtime adapter; this is not a claim to support arbitrary infrastructure.

## Proof Boundary

Real HTTP fixture deployments prove fresh observations and scope enforcement.
They do not prove Docker restoration. Existing restore unit contracts retain the
sole `RUN_OWNED_RUNTIME_CONTEXT` URL authority and ownership-scoped cleanup.
The explicit Docker fixture must prove occupied-8080 and concurrent isolation;
an unresponsive Docker daemon cannot be turned into PASS by these unit tests.
No delivery-policy or port-allocation change was made in this task.
