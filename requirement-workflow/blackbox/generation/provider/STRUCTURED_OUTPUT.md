# Provider Structured Output

## Capability And Limits

Audited local executable: `/Applications/ChatGPT.app/Contents/Resources/codex`,
`codex-cli 0.154.0-alpha.6.2`. Its `exec --help` advertises `--output-schema FILE`
and `--output-last-message FILE`; argument parsing was checked using `--help`,
without starting a provider session. Binary metadata contains `final_output_json_schema`,
`json_schema` and Responses format/strict fields. This is a genuine CLI final-response
schema mechanism, not a JSONL event switch or a schema embedded only in prose.

[Official CLI documentation](https://learn.chatgpt.com/docs/non-interactive-mode)
documents final responses conforming to the supplied schema.
[Structured Outputs constraints](https://developers.openai.com/api/docs/guides/structured-outputs)
require closed objects with all declared properties required; arrays support
`minItems`/`maxItems`. Refusal, timeout, unsupported model/schema and transport failure
remain possible. No live account/model conformance claim is made from offline tests.

Classification: the CLI provides **HARD / ENFORCEABLE STRUCTURED OUTPUT** for a
successful final response. `--json` is JSONL telemetry, not JSON mode or an artifact
schema. Other file-writing stages remain **PROMPT-ONLY + POST-HOC VALIDATION**.
The schema does not constrain files an agent writes with tools. No runtime fallback,
model escalation, parser repair, field aliases or new semantic normalization exists.

## Stage Inventory

| Stage | Output / canonical authority | Schema enforcement decision |
| --- | --- | --- |
| Requirement resolution | `requirements-resolution.json`; `validate_resolution_result` | Enabled for final JSON response, then validated/materialized by host. |
| Semantic compilation | `semantic-compilation.json`; `validate_semantic_result`, `observation_errors`, `actor_errors` | File contract retained. Sparse source quote maps do not fit closed/all-required objects directly. |
| Semantic coverage correction | Same complete semantic document; semantic preservation validator | Same file contract, one existing correction only; never silently drop multi-source facts to fit a schema. |
| WholeAppGenerator | Source tree plus `generation-result.json`; generation schema and independent engineering | Mixed code/file operation. No final-response constraint added. Receipt permits extra metadata, optional notes and nested extensibility. |
| BindingAuthor | `bindings.cjs`; sandboxed module validation and host freeze | Executable customer-local adapter module, not JSON. No schema flag. |
| Customer repair / early repair | Source changes plus round-specific repair JSON; `validate_repair_result` and real revalidation | Mixed code/file operation; receipt has extensible checks/findings. No schema flag. |
| UI brief, Stage 3/4/5, host receipts, delivery | Deterministic host artifacts / real execution evidence | No LLM provider call here to constrain. |

### Requirement Resolution

The root has exactly `schemaVersion` (integer 1), `rawRequirementsHash` (string),
`resolutions` (array, at most one record per input source). All keys are required.
Each record has exactly the existing `RESOLUTION_FIELDS`: `resolutionId` matching
`RES-` plus at least three digits; string `sourceRequirementId`, `originalText`;
nonblank `ambiguity`, `chosenInterpretation`, `rationale`, `resolvedRequirementText`;
`confidence` from HIGH/MEDIUM/LOW; `resolutionMode` from AUTONOMOUS/HUMAN_REQUIRED;
and a nonempty string array `supportingSourceRequirementIds`. All objects disallow
additional properties. No optional fields exist. The legacy mode remains readable;
the production prompt still requests AUTONOMOUS, unchanged in meaning.

`resolution_output_schema` is beside the canonical validator and derives fields and
enums from its authoritative constants. Permanent compatibility tests compare all
required/extra fields, scalar types, enums and collection bounds against the actual
validator using the standard `jsonschema` library. The canonical validator now also
explicitly rejects non-array resolutions; an empty object/string must not pass a
vacuous iteration. Hash equality, exact source text, unique decisions/IDs and
contextual support remain deterministic semantic checks, not provider assurances.

### Semantic Compilation And Correction

Root: integer `schemaVersion=1`, `requirementsHash`, `obligations`, `ambiguities`,
optional `sourceAccounting`. Both collections are bounded at 1000. An obligation
has ID/key/fact kind, actor, preconditions, one observation and side effects, plus
either legacy single-source ID/quote or compact source ID array/quote map. New
observations have exactly kind, behavior, trigger, predicate, persistence,
authorization, negativeCaseType. Kinds are BACKEND_API/BROWSER/VISUAL; behaviors
ACTION/PROPERTY; negative enums remain those in `observability.NEGATIVE_TYPES`.
Actor is null, nonblank string or EACH object with members and optional display.
Ambiguities have ID, source ID, quote, issue and impact. Accounting maps each source
to classification BUSINESS_OBSERVABLE/NON_BUSINESS_CONTEXT plus obligation/ambiguity
ID arrays. Extra semantic/atom/observation fields remain rejected, except the already
audited pre-freeze identical layer/kind representation rule.

The exact sparse keys of an atom's `sourceQuotes` depend on its selected source IDs.
Making all source keys required changes provenance. `additionalProperties` schemas,
nullable filler keys, forced single-source atoms or enumerating every source subset
are not introduced to work around the strict subset. Thus nested observation/actor
schema enforcement is explicitly **not implemented** here; existing validators and
their permanent malformed-actor/observation tests remain authoritative. This task
does not claim to prevent every future semantic-provider shape error at decoding.

### Code-Producing Receipts

Generation requires schemaVersion/status/customerWorkspace/compiledPromptHash,
backendBuild/frontendBuild/customerTests/runtimeStartup, generatedFilesSummary and
unresolvedGenerationIssues. Status GENERATED/FAILED; build/test PASS/FAIL/NOT_PRESENT;
runtime PASS/FAIL/NOT_RUN; test count nonnegative. Notes are optional. The existing
schema allows extra metadata and forbids self-grading fields; collections have no
declared maximum. Host validation and builds remain authority.

Repair requires schemaVersion/round/workspace identity, status
FIXED/PARTIAL/NO_CHANGE/FAILED, lists sourceFilesChanged/findingsAddressed/
findingsNotAddressed/customerLocalChecks/unresolvedIssues; summary is optional text.
Its current validator is intentionally not a closed deeply typed JSON contract.
Neither receipt is changed into a stricter business/compatibility contract here.

## Evidence And Compatibility

Resolution creates a run-local protected schema file and fresh final-response path.
Attempt receipts record exact schema path/hash, final-response path and selected
model; aggregate resolution receipts add `requirements-resolution-output-v1`.
Raw final responses remain available even when canonical semantic validation fails.
No source text, quote, actor or semantic value is repaired. Conflicting canonical
files fail closed; byte-identical/semantically identical redundant files are retained.

Two transport attempts maximum use the same command, model, schema and prompt.
Partial workspace output is archived and reset by the existing availability policy.
Schema mutation forbids retry. Invalid schema options, schema rejection, refusals
and semantic validation failures do not trigger an unconstrained fallback. If the
selected installation/model rejects the mechanism, the run stops truthfully.

Stage-1 producer compatibility includes the schema/transport implementation files;
the schema hash/version also appears in receipts. Canonical artifact schema versions,
plan meaning, proof contract, binding dependency identities, source identities and
repair budgets are unchanged. Existing frozen files are not rewritten. Native resume
continues to apply its existing producer/input freshness checks; this is not permission
to resume historical measurements under a different framework.

Install `requirements-dev.txt` for offline schema compatibility tests. Run the native
Stage 1-7/build gate after production edits. Never equate a provider process exit code
or schema-conforming response with acceptance PASS.
