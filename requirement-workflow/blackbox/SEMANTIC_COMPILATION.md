# Stage-1 Semantic Compilation

Stage 1 uses one model-assisted compiler for natural-language semantics. Markdown
and text extraction preserves original-language text, source IDs, line provenance
and hashes. It does not classify verbs, actors, negation or evidence from keywords.
Sources default to REQUIRED. Explicit [OPTIONAL] and [DOCUMENTARY] markers select
the other criticalities; model output cannot silently downgrade a source.

Production intake is implementation-authorized. The resolver chooses and records
conservative assumptions for vague, incomplete, contradictory or low-confidence
product details. Ambiguity never grants a stop/clarification authority. Resolution
decisions and resolved text are hashed into the frozen plan, shared by generation,
acceptance, repair and delivery. Legacy HUMAN_REQUIRED mode is readable provenance
only, never a production status. Schema, identity and required observation coverage
remain technical gates: an ambiguity note cannot replace a required observation.

The configured general Codex CLI model writes exactly one canonical structured
result in a fresh confined compilation workspace. Requirements are data in the
prompt, not tool instructions. The invocation, prompt and result are retained;
provider failure, missing results and protected-input changes fail closed without
a retry or lexical fallback. Live compilation requires an output directory.

Each atom has one typed observation (BACKEND_API, BROWSER or VISUAL), scalar action
and outcome, explicit strengths, exact source quote and source ID. Validation checks
schema, types, IDs, hashes, complete quote-span coverage, provenance, evidence and
negative/side-effect consistency. Cross-layer observations require separate atoms.
The model is responsible for semantic decomposition and reporting ambiguity;
structural validation cannot mathematically prove that arbitrary natural-language
prose is semantically atomic, correct or unambiguous. This is a remaining model
quality boundary, not a claim of deterministic natural-language understanding.

The canonical routing field is `observation.kind`, not `layer`. At the live semantic
provider boundary, before validation/freeze, a redundant `layer` may be removed only
when the remaining observation fully matches the canonical schema and its value
exactly equals a supported `kind`. The original provider JSON remains untouched;
`semantic-observation-normalization.json` binds raw/canonical semantic hashes and
each changed pointer. This is a representation receipt, not semantic PASS. Full
actor, source-accounting, coverage and semantic validation still follow. Coverage
recovery uses the same boundary and cannot change existing facts.

Lists are never flattened, separate observations are never merged/discarded, and
missing kinds are never inferred from aliases. Contradictory layer values, unknown
fields and malformed values fail closed. Frozen plans still require the original
strict canonical shape: downstream validation does not normalize them. Diagnostics
distinguish missing observations, container/cardinality errors, missing/unknown
fields, unsupported kinds, invalid scalars/booleans and cross-layer semantic
conflicts; Stage 1 includes the obligation ID, source IDs and JSON pointer.

Only validated plans can freeze PASS. The frozen evidenceRequirements remain the
sole routing authority regardless of observation.behavior. New observations also
distinguish ACTION (participant required) from PROPERTY (actor may be explicit
null when the fact has no participant context). Authorization facts always retain
an actor, including role-scoped properties. Empty strings remain invalid. No
SYSTEM fallback or language-specific actor extraction is used. A property has no
transactional sideEffects; persistence still expresses readback strength. VISUAL
describes properties, never participant actions. Legacy observations without the
behavior field retain their previous strict actor rule. The model must not label
an actor-driven action as a property merely because its actor is unresolved.
Both behaviors retain a nonempty trigger and predicate. For properties, the trigger
describes when/where the property is inspected, not an invented mutation or actor.
Empty triggers remain invalid; the compiler never fills them with fabricated text.

The frozen evidenceRequirements remain the
sole routing authority for Stages 3/4/5. Those stages do not call the model or parse
prose. Historical frozen v1 artifacts and their downstream selectors are unchanged;
newly compiled v1 plans include compilationMethod and observableBehavior metadata.

Offline tests inject explicit expected responses. Legacy English fixtures are
recorded regression expectations, not live model transcripts. Paired fixtures
exercise the same contract in English and Simplified Chinese; a separate recorded
live invocation verifies actual model compilation. No universal language guarantee,
language-specific router, translation subsystem, or domain production rule is added.
