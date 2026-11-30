# Nonblocking Architecture Limitations and Failure Attribution

## Previous Behavior and Evidence

Inspected the native runner, architecture checker and schema, `ARCHITECTURE_FIDELITY_HARDENING_REPORT.md`, and the existing tea recovery/revalidation evidence. The original tea benchmark source and historical receipts were not modified.

The previous Runner already continued when architecture `ok=true` even if `status=NOT VERIFIED`. The tea revalidation therefore completed API/browser/Functional Floor acceptance; it was not stopped by the front/back-separation assertion. The missing distinction was in native serialization: top-level status only supported PASS/FAIL, and the outer experiment report had to represent architecture incompleteness as PARTIAL separately. Initial repair evidence existed, but there was no consolidated chronological attribution, first failure, or final unresolved blocker.

`build_and_ready()` checks architecture before builds and against resolved Compose data. The repair loop still consumes only observed failed layers. Final smoke is unchanged. The implementation extends these existing points and native finalization; it does not create another workflow engine or repair agent.

## Execution and Verdicts

- `status`: overall PASS / PARTIAL / FAIL.
- `executionStatus`: COMPLETED / STOPPED / INTERRUPTED.
- `functionalStatus`: PASS / FAIL / NOT VERIFIED; accepted functional evidence remains preserved if an optional presentation stage fails.
- `architectureStatus`: the independent original architecture verdict, unchanged in meaning.
- `securityStatus`: declared safety/invariant verdict; no declarations or no execution remain NOT VERIFIED, not security certification.

Only a known `unsupported-or-ambiguous-assertion` with no blocking policy can continue as an architecture limitation. It is recorded as `UNSUPPORTED_ASSERTION`, kept NOT VERIFIED, and never consumes a Fixer round. Other incomplete architecture checks (such as missing supported-framework usage evidence), `ok=false`, or explicit blocking metadata stop instead of being broadly permitted as unsupported assertions. This is a narrowly scoped tightening of gap handling; there is no new requirements DSL or customer exception.

Confirmed architecture violations remain FAIL and retain their existing source-failure repair path. Required security checks with NOT VERIFIED evidence stop without customer repair. Provider/receipt, integrity and environment exceptions still bypass the repair loop and perform owned cleanup. Existing receipt validation and source-preservation logic were not relaxed.

PARTIAL is applied only after existing native functional and optional-stage processing finishes. Thus a noncritical unsupported assertion does not short-circuit safe stages. The CLI exits 0 for a COMPLETED PARTIAL run, indicating completed execution, not full acceptance; interrupted/fatal/failed runs still return nonzero. Consumers must read `status` and the separate acceptance verdicts, not interpret exit code alone as acceptance PASS.

Undeclared optional safety scope does not introduce a new mandatory gate or downgrade existing constraint-free functional PASS fixtures. Its NOT VERIFIED status remains explicit and must never be advertised as complete security verification.

## Attribution and Evidence

Each non-PASS observed layer/architecture limitation receives a run-local `attribution/NNN.json` receipt and an entry in `findings`:

- affected stage, observed verdict, small category and literal reason;
- blocking/continuation decision;
- Fixer eligibility, actual invocation and originating repair round;
- source evidence reference when an existing file is available;
- its own attribution receipt reference and bounded returned failure details;
- final continuation/stop explanation.

Categories used are CUSTOMER_CODE_DEFECT, UNSUPPORTED_ASSERTION, INSUFFICIENT_EVIDENCE, PROVIDER_FAILURE, ENVIRONMENT_FAILURE, INTEGRITY_FAILURE and UNKNOWN. Compiler/test assertion ownership is not inferred as customer code merely because a test failed. No automatic fixture-cause detector was added: a browser failure with unproven ownership is UNKNOWN and retains the existing bounded routing. Provider-stage categories identify the failed boundary, not an invented transport root cause. Missing source evidence is explicitly shown as unavailable, rather than fabricating a log.

`firstFailure` keeps the original observed failure, while `findings` preserves subsequent repair/revalidation observations. `finalBlocker` identifies an unresolved terminal failure; a derived Functional Floor failure does not displace a more direct failed API/browser layer. Resolved failures remain in history but do not become a current blocker. Successful PARTIAL runs have limitations, not a manufactured terminal failure. Native `REPORT.md`, CLI output and `result.json` derive from the same finalized result.

## Changed Files

- `factory/runner.py`: bounded gate handling, observation points, finalization, CLI summary/exit semantics.
- `factory/reporting.py`: small receipt/summary writer; no independent routing or root-cause inference.
- `schemas/result.schema.json`: PARTIAL and independent verdict/attribution fields.
- `tests/test_failure_attribution.py`: 14 provider-free behavioral tests.
- `tests/test_architecture.py`: existing propagation fixture now explicitly represents a known unsupported assertion and expects overall PARTIAL, while keeping architecture NOT VERIFIED.
- This report and new validation evidence only.

No changes to architecture detection/parsing, Visual-First Builder/image handoff, prompts, provider transport/receipts, Functional Fixer implementation, customer requirements or acceptance oracles. The repair budget remains at most two rounds. No separate architecture/UI repair budget exists.

## Verification

Initial focused attribution tests: 13 passed. Related architecture/parser/Runner/recoverable-routing/build/Functional Floor/safety/provider tests: 159 passed. Final combined CLI/attribution tests: 31 passed, including all 14 attribution tests. Full latest-source provider-free results are recorded in `validation/failure-attribution-20261015/full-regression-latest.log` and `machine-result.json` once finalized. The first full-run log is preserved separately: its sole failure was an existing CLI regression expecting the diagnostic phrase `api smoke failed`. Production now preserves the old api/browser smoke-failure phrase while appending ownership uncertainty; no assertion or acceptance threshold was weakened. Source review also corrected the Functional Floor evidence reference to its actual completeness.json file and added a permanent regression; the final full gate is rerun against that final source. The full suite includes Acceptance Fixture Consistency, Builder/image handoff, provider/receipt and real controlled HTTP/Chromium fixtures; it does not invoke a real provider or generate a customer.

Python syntax (56 files), result schema JSON parsing, `git diff --check`, and `git fsck --full` passed. Manifest comparisons supplement Git because Factory V2 is an existing untracked directory. Historical sources/evidence, frozen requirements, reference images, delivery data and unchanged production modules are checked against pre-edit hashes.

Final full gate: 489 tests in 235.007 seconds; 488 passed, one configured skip, zero failures/errors. The skipped test is the opt-in real MySQL reset check, not enabled for this provider-free/source-only task. Final manifest comparison passed with only the five expected production/schema/test files changed; historical architecture and tea evidence also remained unchanged.

## Limits and Next Benchmark

Attribution states observed evidence, not omniscient causation. Unknown assertion failures still need diagnosis; this change does not prove whether every browser failure belongs to the customer or its fixture. Receipt files are outputs, not resume state. Hard process termination before finalization still cannot guarantee a completed report. No new architecture proof was implemented: the historical tea architecture remains NOT VERIFIED, and no old result was rewritten.

Provider calls = 0. Customer generations = 0. Customer source modifications = 0. Docker benchmark/start = 0. No customer success-rate improvement is claimed without a real benchmark.

Recommended next end-to-end benchmark (NOT EXECUTED): a single fresh native customer run with an explicit known noncritical unsupported assertion, checking that generation/functional repair remains bounded, safe stages complete, and the resulting native PARTIAL verdict and evidence are consistent. Do not regenerate or overwrite historical tea evidence to populate this report.

STOP.
