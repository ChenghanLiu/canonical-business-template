# Architecture Fidelity Diagnosis and Minimal Hardening

## Root Cause

The tea culture verdict was not caused by failed MyBatis-Plus recognition, missing MySQL API results, or lost runner evidence. The exact requirement `本茶文化电商平台采用前后端分离架构` contains a selection verb and architecture terminology but no technology in the checker's supported vocabulary. `constraints()` preserves it in `notVerified`. `inspect_architecture()` emits `unsupported-or-ambiguous-assertion = NOT VERIFIED`, and its aggregate status remains NOT VERIFIED.

Classification: unsupported architecture assertion / bounded verification capability (B/G), not a demonstrated customer mismatch. This is an honest limitation, not a reason to silently discard the requirement. The native runner persists this status in architecture.json and result.json; functional PASS and architecture verification are distinct. No propagation defect was found.

Authoritative inputs and historical evidence inspected:

- `/Users/liuchenghan/Desktop/chawenhua.md`
- `validation/tea-culture-recoverable-recovery-20261015T093058Z/REPORT.md`, machine result, native-run/architecture.json and source.
- `validation/tea-culture-fixture-revalidation-20261015T103330Z/REPORT.md`, machine-result.json, native-final/architecture.json, resolved runtime Compose evidence and source.

## Actual Customer Architecture

The document explicitly selects Spring Boot, MyBatis-Plus, MySQL, Vue and ElementUI, plus front/back separation. It does not mandate exclusive ORM use or require Spring Data JPA.

| Area | Actual evidence | Bounded verdict |
|---|---|---|
| Spring Boot | Boot 3.3.4 parent/starters, imported @SpringBootApplication, main calling SpringApplication.run with the same application class | PASS for dependency and supported bootstrap shape; not fresh startup proof |
| MyBatis-Plus | 3.5.7 production starter; imported BaseMapper; typed mapper interfaces; TableName entities linked to migration tables; actual select/insert/update calls in repositories/services | PASS for recognized source integration, not dependency-only inference |
| MySQL | runtime connector-j, jdbc:mysql datasource, resolved mysql:8.4 Compose service | PASS for dependency/configuration; historical real MySQL acceptance is separate evidence |
| Vue | Vue 3.5 dependency, Vue SFCs, Vite configuration, createApp and router initialization | Existing bounded production check PASS |
| Element | Element Plus 2.8 dependency, registered plugin and actual el-* component tags | PASS under the existing Element-compatible contract; not a claim of literal legacy ElementUI/Vue 2 |
| Persistence/schema | Flyway enabled; versioned SQL creates typed domain tables and foreign keys; MyBatis-Plus CRUD plus JdbcTemplate transactional/conditional SQL | Mixed Plus/JDBC usage, not JPA substitution. JDBC is not counted as proof of Plus |
| Separation | Separate Maven backend and Vue/Vite frontend, HTTP client and Compose services are observable | Generic separation assertion remains NOT VERIFIED; no new semantic architecture engine added |

No concrete required-stack contradiction was found. Spring Data Commons is present for shared types; it is not Spring Data JPA. No production JPA entity/repository substitution was observed in the tea source. This is bounded evidence, not exhaustive architecture certification.

## Minimal Change

A separate real gap was found in the supported Spring Boot check: a starter dependency alone previously satisfied it, even with no bootstrap evidence. Added `spring-boot.bootstrap` to the existing checker. It recognizes imported Boot annotation/application types, a matching annotated class, and a standard main/run entry point. Comments/string examples do not count.

Recognized source shape returns PASS with paths and scope. Absent or unsupported bootstrap shapes remain NOT VERIFIED, not an inferred violation. Existing dependency contradictions and MyBatis/JPA substitution failures remain FAIL. No blanket status promotion, parser relaxation, customer exception, agent, stage, provider, or architecture redesign was introduced.

Production/test files modified:

- `factory/architecture.py`: bounded Spring Boot bootstrap evidence check.
- `tests/test_architecture.py`: eight additional tests and a real bootstrap in the minimal valid fixture.
- This report and new run-local evidence under `validation/architecture-fidelity-20261015/`.

The requirement parser, native runner, MyBatis/JPA rules, provider settings, Builder/Fixer contracts and acceptance thresholds were not modified. JPA remains distinct: actual JPA substitution fails when Plus is required; JPA customers without that requirement are not rejected by that rule. This task does not add a JPA certification engine. A real preserved electronic tendering JPA source was inspected successfully without mutation; its bounded architecture result remains NOT VERIFIED.

## Verification

Focused architecture/parser/runner/JPA/MyBatis/verdict tests: 41 passed. The first focused run exposed a new test fixture that placed two English selections in one parser clause; the fixture was corrected to separate the clauses. The production parser was not changed or weakened. The failed log is retained.

Full Factory provider-free regression: 475 tests in 232.613 seconds, zero failures/errors, one configured skip (474 passed). See `validation/architecture-fidelity-20261015/full-regression.log` and machine-result.json. This includes native runner, checklist parser, Functional Floor, authorization/invariants, provider doubles and controlled HTTP/Chromium fixtures. No real model call or new customer benchmark is involved. The opt-in live MySQL reset test is intentionally not enabled; no Docker start is necessary for this static change.

Python AST syntax: 54 files passed. `git diff --check` and `git fsck --full` passed. Source manifests are used in addition to Git checks because Factory V2 is an existing untracked tree in this working repository.

Both historical recovered and fixture-revalidated tea sources were checked read-only using their already captured resolved Compose data. Verdict before/after: NOT VERIFIED -> NOT VERIFIED. All supported technology checks pass, now including bootstrap. The only remaining unverified tea item is front/back separation. No historical result was rewritten.

## Preservation and Next Step

Before/after manifests show only architecture.py and test_architecture.py changed within recorded Factory production/test directories. Starter, prompts, tools, schemas, historical tea runs, enriched delivery directory, authoritative requirements and UI references are unchanged. The JPA source was separately hashed before/after inspection. No other historical customer or root/V1 file was targeted.

Provider calls = 0. Customer generations = 0. Customer source edits = 0. Docker starts = 0. No Maven/customer/browser benchmark rerun was needed or performed.

Recommended next benchmark (not executed): one fresh customer benchmark through the unchanged native CLI, retaining the architecture status separately from functional acceptance. Do not relabel the historical tea run as complete architecture PASS. Generic separation certification, qualified/custom bootstrap forms and exhaustive persistence coverage remain outside this bounded checker.

STOP.
