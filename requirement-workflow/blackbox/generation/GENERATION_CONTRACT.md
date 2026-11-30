# Canonical Generated Application Contract

Current version: `canonical-spring-boot-vue-v1`.

`generation/contract.py` is the normative definition. `contract_prompt()` renders
the same versioned rules/file list that structural preflight uses. The identity is
the version plus SHA-256 of the definition, recorded in the frozen generation
prompt manifest, Stage-2 receipt and early-repair context. It is host-owned, not a
generator self-grading assertion. Model selection cannot change these rules.

Future generated applications use Java/Spring Boot/Maven under `backend/` and
Vue/Vite under `frontend/`, each with its own Dockerfile, plus one root
`docker-compose.yml` and `README.md`. Internal business implementation and UI
composition remain customer-specific. Service names and port numbers are not
fixed: source ownership and one declared TCP target per service determine them.

The pipeline separates three questions:

1. Structural preflight: does the candidate implement the integration interface?
2. Engineering: do its declared commands actually build deployable artifacts and
   does its owned runtime serve reachable frontend/backend endpoints?
3. Acceptance: does observed behavior satisfy frozen customer obligations?

Preflight runs immediately after canonical result materialization and before
asset acquisition or builds. It parses Maven/package metadata and uses Docker
Compose's `config --format json` parser for normalized configuration, without
starting a daemon, building images or starting containers. Known persistent Vite
commands, watch builds and npm aliases/lifecycle hooks are rejected. Arbitrary
shell semantics are not inferred. Engineering still runs `npm run build`, removes
stale `dist` for versioned candidates and checks the new production entry artifact.

A deterministic violation is `CUSTOMER_CODE` / repairable, with preserved source
and a canonical finding. Missing tooling is `ENVIRONMENT`, and inconsistent or
unknown host contract identity is `FRAMEWORK`. Preflight neither retries generation
nor consumes repair budget. The existing source-bound repair authority still
controls any later repair.

Unversioned historical candidates are not retroactively subject to this contract.
The legacy build/runtime helpers remain available; no arbitrary-layout discovery
has been added. A damaged versioned prompt cannot silently become an unversioned
prompt. No historical candidate or finding is rewritten.
