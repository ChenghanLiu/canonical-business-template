# Factory V2 Builder Quality Contract Upgrade

Status: COMPLETE / PASS for this framework implementation task. No real customer
benchmark or inference was run. This is not a customer product-quality PASS.

## Historical Evidence

Read all four corresponding reports and compared actual non-generated source files:

- Original Builder -> relational repair: 27 changed files.
- Relational repair -> accepted UX rehabilitation: 15 changed files.
- Accepted UX -> final branding/media: 15 changed files, including the subsequently
  added Windows launchers/documentation. Final source currently resides in
  `runs/textbook-branding-media-final-20261009T211442Z/教材循环`; the historical report's
  old `source` path is not present. This task did not rename or modify either location.

Original `Domain.java` maps `DomainRecord` to `domain_records`, uses a typed
BaseMapper but serializes whole business Maps into `payload` while assigning a
`kind` discriminator. V3 stores unrelated business entities in that one table.
Thus MyBatis-Plus dependency/CRUD alone did not establish relational domain fidelity.

Repaired `RelationalDomain.java` has typed business entities, table-specific Mappers,
typed registry bindings/CRUD, and V4 relationship/constraint DDL. Maps/ObjectMapper
serve HTTP DTO conversion, not whole-document primary storage. No fixed table count
or customer table names have been embedded in the production checker.

Reviewed the actual reservation BEFORE/AFTER screenshots and maintainer review AFTER
screenshot. Source differences show compact name-first queues, natural-height details,
current work before history, contextual request/matching/republish navigation, review
evidence/reasons, readable metadata, state-specific actions and honest empty states.
Final `appMeta.ts`, ProductEntry/EntityCard/media changes preserve the official text
wordmark and distinguish uploaded photos from labelled representative book photography.

## Implementation And Results

1. Historical source differences inspected: YES; machine file lists are in
   `validation/builder-quality-contract-upgrade/historical-differences.json`.
2. Architecture shortcut evidence: dependency + used Mapper + discriminator + whole
   Map JSON writes + migration columns, not a table-name blacklist or dependency-only claim.
3. Architecture contract: concise high-priority block before UI guidance. Explicit
   technology overrides incompatible starter implementation while preserving behavior.
4. Product UX: task-oriented adaptation of existing compositions, compact review,
   active/history hierarchy, natural height/density, meaningful status/action/navigation,
   contextual workflow links and no fabricated data/actions. No design score is claimed.
5. Naming: exact supplied official name; otherwise neutral requirement-derived name.
   No required invented brand/nickname/abbreviation; no customer name hard-coded.
6. Logo: clean text wordmark by default; no automatic circular character/initial mark
   and no AI logos/images. Supplied actual logos remain possible.
7. Media: preserve relevant hero/login/entity slots and local fallbacks. Uploaded
   business media uses business storage/API and takes precedence; representative
   presentation media stays frontend-owned, labelled and provenance-backed.
8. Architecture implementation: `factory/architecture.py`, dependency-free bounded
   source checks using Maven XML, tokenized Java/SQL and parsed Vue template tags.
9. Original source: architecture FAIL, `CUSTOMER_SOURCE_ARCHITECTURE`; proven primary
   generic JSON store. Prior benchmark's historical environment BLOCKED is not rewritten.
10. Repaired source: 8/8 supported checks PASS; broader frontend/backend separation
    declaration remains NOT VERIFIED. Overall static receipt honestly says NOT VERIFIED.
11. Supported: literal dependency/production mapping/CRUD/schema evidence, compatible
    frontend components and resolved MySQL Compose datasource/image checks when available.
    Unsupported ORM/qualified forms, profile/property-dependent Maven declarations,
    ALTER shapes, mixed models and broader assertions remain NOT VERIFIED.
12. False-positive protections: no comment/string/test-only/dependency-management proof;
    no JSON metadata/DTO rejection; ambiguous minimal JSON shapes remain unverified;
    whole-Map writes required for document rejection; inactive DROP tables respected.
13. Integration: runner checks before each build and after the existing runtime exposes
    normalized Compose JSON, including existing-source validation and every repair.
    `architecture.json` and `result.architecture` retain supported/unsupported evidence.
14. Failure: proven architectural source violations use existing SourceFailure/customer
    repair handling and block PASS. No new workflow/acceptance pipeline; maximum 2 rounds.
15. Focused provider-free regression: 33 tests PASS.
16. Final frozen-code provider-free regression: 344 tests, 343 executed PASS and one
    opt-in real MySQL reset test skipped (`FACTORY_V2_MYSQL_TEST=1` not enabled).
    Duration: 293.589 seconds. Code hashes before/after match; the skipped test is not
    represented as executed evidence. See `final-current-code-regression.json` and
    `tested-code-preservation.json` in the task evidence directory.
17. Engineering/fixtures: Maven offline test/package PASS; frontend typecheck/build PASS;
    starter UI and Compose validation PASS; real existing composition/profile/media/
    visual-reference HTTP/Playwright fixtures are included in the full suite.
18. Factory files: `prompts/builder.md`, `factory/architecture.py`, `factory/runner.py`,
    `schemas/result.schema.json`, `tests/test_architecture.py`, `BUILDER_QUALITY.md`,
    this report; new verification receipts only in the task-local validation directory.
19. Historical files changed: NONE. Protected non-generated repository/input hash guard
    covers 94,481 pre-existing files; requirements SHA-256 remains
    `b854751d311d525c57a248d2ff422777253ffffbdabe3a48022926f98f8b6134`.
20. Functional Floor changed: NO.
21. UI Floor changed: NO. Existing profiles, canonical compositions and media safety
    production files unchanged. Shared template/browser fixtures were not edited.
22. Additional real provider inference calls: 0. No new provider role or call path.
23. Real customer generations: 0. No real Builder/Fixer/Finisher execution.
24. Limits: static evidence is not full call-graph/schema-execution/datasource behavior
    or UX proof. Existing real build/runtime/functional verification remains required;
    official-name/media/interaction/aesthetic quality still needs browser/human review.
25. Recommended next benchmark, NOT RUN: a fresh first-Builder textbook run using the
    same unchanged requirements, gpt-6.1-sol, DISCOVERY, maximum two functional Fixer
    rounds, optional Media Slot Completion after Functional PASS and no Product Finisher.
    Measure first-attempt architecture/UX quality; do not reuse historical evidence.
26. STOP. Final verification/report complete. No follow-on benchmark started.

Evidence directory: `validation/builder-quality-contract-upgrade`.
Earlier full runs remain separate receipts; final authority is the frozen-code
regression receipt and `machine-result.json`, not a rewritten earlier run.
