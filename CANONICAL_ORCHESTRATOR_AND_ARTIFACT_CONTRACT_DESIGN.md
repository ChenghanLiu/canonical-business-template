# Canonical Orchestrator And Artifact Contract

## Audit

B-series and V1-V4 run directories contain copied prepare, generation, adapter,
acceptance, repair and delivery scripts. They assemble protected-file lists,
context paths and prompts independently. V4's prepare script required an unwritten
input-scope file. Its adapter script expected an unwritten legacy adapter prompt,
despite production already exposing adapter_runtime.binding_authoring_prompt and
freeze_bindings. These are launcher ownership failures, not customer defects.
Historical scripts and their reported results are evidence and are not migrated.

The existing completion_first module is a policy helper, not a materializing
runner. The older workflow_orchestrator runs the distinct P1-P8 blueprint pipeline;
it is not the black-box Stage 1-7 runner. Low-level stage APIs remain reusable
primitives, while future black-box customer and measurement entry points use
blackbox/canonical_runner.py.

## Design

External roots are RAW_REQUIREMENTS, CONFIGURATION and CUSTOMER_DESTINATION.
Artifact definitions declare authority, required/degradable semantics and a
validator. Capabilities declare requires/produces and one callable producer.
The registry validates all references, unique producers, cycles, external-root
completeness and terminal reachability before executing any producer.

Consumers request artifact IDs. A lazy store resolves producers recursively,
validates their complete output set before publication, records READY, DEGRADED,
FAILED or NOT_APPLICABLE, and never reruns a failed producer implicitly. Failure
receipts are valid evidence, not an acceptance PASS. Independent terminal work
continues after a local failure. Invalid output never becomes READY.

Intake owns the immutable input-scope document. Existing Stage 1 compilation owns
resolved requirements, semantic observations, assumptions, plan, coverage and
freeze together: its current transaction is not split into competing producers.
Hook assignment owns the unchanged framework-derived hook manifest. Generation
prompt compilation owns the UI brief, compiled prompt and manifest. Generation
owns customer source and the independent Stage 2 receipt. Post-generation source
inventory and normalized Compose coordinates feed the existing binding prompt;
customer endpoints/demo credentials remain source-backed context for the binding
author, never fabricated routes or a new navigation DSL.

Binding authoring, host freeze, reset/revalidation context, acceptance, repair,
final source identity, delivery and restore each have declared owners. The native
repair ledger remains authoritative across early and late repair, with two rounds
maximum. Acceptance gates and source hashes remain authoritative for verified
delivery. Packaging with findings must retain its distinct unaccepted status.

## Migration And Verification

Provide a single CLI/API and a thin future campaign example. The example supplies
only requirements/config/destination. Do not copy historical launchers or alter
their evidence. Tests replace expensive provider/runtime boundaries, not the
artifact store or the canonical sequence. Exercise omitted scope/prompt,
malformed outputs, missing/competing producers, cycles, lazy readiness, failure
isolation, single invocation and trace ownership. Run all Stage 1-7 regressions,
builds, syntax and repository checks. No live customer or V5 run is authorized.
