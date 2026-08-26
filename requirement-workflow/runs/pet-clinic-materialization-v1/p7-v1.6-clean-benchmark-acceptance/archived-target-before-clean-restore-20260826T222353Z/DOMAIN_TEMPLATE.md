# Domain Specification Template

Use this human/AI-readable format before implementing customer-specific entities. This file is an instruction contract, not a code generator.

## Entity: ResourceName

Fields:

- `name`: String, required, searchable
- `description`: Text
- `price`: BigDecimal, min 0
- `status`: Enum, values `ACTIVE`, `INACTIVE`
- `createdAt`: timestamp
- `updatedAt`: timestamp

Relations:

- many-to-one `Category`
- one-to-many `ResourceImage`
- many-to-many `Tag`
- owned by `User` when applicable

Permissions:

- `ADMIN`: all
- `STAFF`: read/update
- `USER`: read/create own

Frontend:

- list columns: name, category, status, price
- filters: keyword, category, status
- form fields: name, description, price, status
- detail sections: basic info, related records, audit info

Backend Checklist:

- entity
- migration
- repository
- service
- controller
- request/response DTOs
- validation
- permissions
- tests
