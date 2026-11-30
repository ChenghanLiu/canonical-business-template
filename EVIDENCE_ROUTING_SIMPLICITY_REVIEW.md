# Evidence Routing Simplicity Review

Scope: runtime evidence declaration/resolution; no second persistent artifact registry.

## Replacement

The historical five callbacks each made their own unsupported-evidence decision. New bindings declare technical producers, semantic needs, optionality, alternatives and action dependencies once, then call evidence.require(name). One EvidenceResolver selects an available declared capability, validates its envelope, records provenance and separates primary/cascade absence. Actual observation production stays in existing host boundaries.

No obsolete large production router was deleted: none existed. The reduction is in adapter-owned unsupported/discovery decisions for the five patterns, not a claim that unchanged historical callbacks were rewritten. Existing ordinary binding APIs remain compatible. New capability consumers do not implement filesystem, port discovery, browser harness, or generic fallback algorithms.

## Measured Boundaries

| Metric | Before | After |
| --- | ---: | ---: |
| Independent unsupported-evidence decisions in the five historical patterns / equivalent new consumer policy sites | 5 | 1 shared resolver policy |
| Host-owned equivalent-capability selection algorithms | 0 | 1 |
| Adapter-owned generic alternative-discovery algorithms required by new contract | No shared contract | 0 |
| Explicit host producer identities | No unified catalog | 7 |
| Central resolver literal AST branches (IfStatement + ConditionalExpression) | 0 (component absent) | 18 (17 + 1) |
| Historical-case, route-name, language or label-alias tables added | 0 | 0 |

The 5-to-1 policy metric and 0-to-18 literal branch metric are deliberately separate. Total code/branch count did not decrease: previously unsupported capabilities now have implementation and validation. Shared selection removes the need to duplicate the same fallback/dependency policy across callbacks; it does not eliminate the distinct HTTP, lifecycle, document, asset and browser producers. Do not call this a literal branch-count reduction.

## Single Abstraction

A frozen need resolves to an immutable identity-bound evidence handle. Producers own readiness and observation validity. The resolver checks action dependencies before invoking producers, considers only declared semantic alternatives, and returns truthful optional absence or a non-repairable evidence-capability block. Returned observations never replace business assertions or native acceptance requirements.

Lifecycle receipts bind runtime, binding hash, and plan hash. Initial bootstrap is read-only apart from declared role authentication, produced before acceptance use, and cannot be backfilled on an already-used runtime. A successful ordinary restart is explicitly not proof of a repeated fresh deployment.

## No Patch-Case Table

The seven catalog entries are transport/observation mechanisms, not cases, domains, languages or routes. Existing hook lookup remains authoritative for hook-covered workflows. Stable technical selectors are supported for non-hook observations; visible labels are not capability identity. No label compatibility list was introduced.

A new API domain or UI language using these mechanisms requires different frozen bindings, not framework evidence-routing code. A genuinely new evidence mechanism may require a generic producer, but not a domain exception. This claim is not unlimited support for arbitrary new external systems.

## Explicit Remaining Boundary

The repeat-fresh-deployment part of the lifecycle limitation still needs an actual repeated fresh-owned-deployment receipt. Document, restart, reset/clean-state and initial-bootstrap access are implemented; none is declared equivalent to repeated fresh deployment. The regression deliberately keeps that unsupported observation BLOCKED. It is generically solvable, not a reason to add domain rules, and is not claimed resolved by the narrower lifecycle fixture.

The design avoids historical-case patches, but complete five-limitation closure and live Docker proof are not yet established. Completion must not be claimed from unit fixtures alone.
