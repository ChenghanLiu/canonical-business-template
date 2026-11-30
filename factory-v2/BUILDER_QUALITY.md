# Builder Quality Contract

One concise priority block in `prompts/builder.md` addresses architecture, task UX,
customer identity and media ownership inside the existing Builder invocation.
There is no additional role, inference, planner, layout engine or visual score.

Explicit customer technology overrides an incompatible starter implementation;
auth/RBAC behavior and the approved UI foundation still have to be preserved.
Distinct relational entities must not collapse into a generic document/EAV store.
Composition follows tasks, not one universal record-card or two-pane layout.
Official naming, text-first branding, honest statuses/contextual workflow actions
and business/presentation media ownership are contractual obligations, not static
proof of product-design quality. Human visual review remains final.

## Deterministic Checks

`factory/architecture.py` recognizes explicit Chinese/English selections for
MyBatis-Plus, MySQL, Spring Boot, Vue and ElementUI/Element Plus, plus explicit
relational modeling. Negated/optional/alternative wording is not silently resolved.

Supported source evidence:

- Parsed Maven production dependencies (not dependency management/test-only entries).
- Production Java imports, literal table annotations, typed BaseMapper declarations,
  receiver CRUD calls or typed mapper/entity registration in a CRUD registry.
- Ordered Flyway CREATE/DROP table structure, columns and declared references.
- Relational business mappings beyond the copied starter's identity schema; no fixed
  customer tables or entity/table count.
- Generic all-domain document/EAV storage joined to used Mapper/Entity/schema facts.
  Document rejection also requires discriminator assignment plus whole-Map JSON writes;
  a minimal JSON-shaped table alone remains unverified, not automatically rejected.
  Ordinary JSON metadata/DTOs, comments, string examples and inactive legacy tables
  are not automatically rejected.
- Vue dependency/SFC presence and ElementUI-compatible dependency/component evidence.
- Once the existing runtime provides resolved Compose JSON, MySQL image and backend
  datasource configuration, rejecting positively identified H2/PostgreSQL substitution.

Checks run before each build/runtime attempt, including existing-source validation
and every customer repair. A proven violation emits `architecture.json`, populates
`result.architecture`, fails with `CUSTOMER_SOURCE_ARCHITECTURE` and uses the existing
source-failure repair path only when a Fixer is supplied, within its unchanged
maximum of two rounds. Functional/UI Floor remain independent and unchanged.

## Limits

This is bounded static source integration evidence, not call-graph, schema execution
or runtime proof. MySQL driver presence does not prove the active datasource or a
running MySQL server; normal independent build/runtime/API checks remain required.
Only literal imported TableName/BaseMapper patterns and conventional Flyway DDL are
supported. Profile/property-dependent Maven declarations, other valid ORM forms,
mixed/hybrid document models, unsupported ALTER
shapes, unrecognized architectural selections (including wider separation guarantees),
assertions such as 3NF/microservices, or missing relationship
evidence remain `NOT VERIFIED`, never silently promoted to architecture PASS.
The overall functional result is not a claim that every architectural assertion or
UX guideline was verified. Naming, media semantics and aesthetics remain Builder
contracts plus ordinary browser/human review, not heuristic quality scoring.

Provider-free tests include the two preserved textbook sources: original generic
document persistence must fail; repaired relational source must pass the supported
checks. Its broader frontend/backend separation statement remains NOT VERIFIED by
this checker, rather than being confused with a full architecture guarantee.
Neither source nor any historical receipt is written by this checker.

```sh
python3.11 -B -m unittest discover -s tests -p test_architecture.py -v
python3.11 -B -m unittest discover -s tests -v
```
