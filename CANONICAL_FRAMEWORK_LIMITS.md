# Canonical Framework Limits

| Limitation | Default Handling |
| --- | --- |
| Complex BPMN or arbitrary workflow graphs | SIMPLIFY or CANONICAL_ESCAPE_REQUIRED |
| Multi-stage enterprise approval chains | MAP to canonical action plus typed extension, or escape |
| Multi-assignee collaborative tasks | DOMAIN_EXTENSION |
| Distributed transactions | CANONICAL_ESCAPE_REQUIRED |
| Real financial settlement | SIMPLIFY to WALLET_DEMO unless explicitly overridden |
| Production payment gateways | CANONICAL_ESCAPE_REQUIRED |
| Production scanner infrastructure | SIMPLIFY to recorded/demo scan state |
| Highly dynamic custom fields | DOMAIN_EXTENSION; avoid generic JSON/EAV |
| Microservices and event streaming | SIMPLIFY to one Spring Boot application |

