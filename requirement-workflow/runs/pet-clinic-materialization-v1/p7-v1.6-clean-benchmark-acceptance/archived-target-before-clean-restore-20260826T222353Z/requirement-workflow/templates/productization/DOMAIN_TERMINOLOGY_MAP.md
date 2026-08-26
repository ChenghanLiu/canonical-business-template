# Domain Terminology Map

Purpose: prevent Golden Master abstractions from leaking into customer-facing UI.

## Terminology Table

| Customer concept | Internal capability | Customer-facing label | Allowed in customer UI? | Notes |
| --- | --- | --- | --- | --- |
| `[domain concept]` | `[Golden Master capability]` | `[label]` | YES |  |
| Resource | Generic Golden Master abstraction | N/A | NO unless customer says "resource" | Translate to domain term |
| MediaAsset | Media infrastructure | N/A | NO | Use image/photo/document wording |
| CRUD | Implementation capability | N/A | NO | Use create/edit/manage only where user-facing |

## Default Forbidden Customer-Facing Terms

Flag these in customer-facing Vue templates/pages unless explicitly approved by this map:

- Resource, Resources, Resource Media
- Generic Operations
- Workflow Entry Point
- Configurable
- Persisted Resource
- MediaAsset
- CRUD
- RBAC
- API
- MySQL
- JPA
- Flyway
- Database Record
- Backend
- Frontend
- real persisted data
- records from MySQL
- this page demonstrates

Developer documentation, architecture reports, and acceptance reports are excluded from this customer-facing scan.

## Validation

- [ ] Every internal capability has a customer-facing term or is hidden.
- [ ] Every forbidden term occurrence in customer-facing UI is removed or explicitly justified.
- [ ] Seed/demo labels use domain language.
