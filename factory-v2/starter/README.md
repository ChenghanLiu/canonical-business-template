# Domain-Neutral Demo Starter

Spring Boot 3.3.4 / Java 21 target / Maven, MySQL 8.4 / Flyway, Vue 3 / Vite /
Element Plus / Pinia / Router / Axios / Chart.js. Versions are inherited from the
local starter, not a claim of newest releases or production security certification.

Only generic identity/account infrastructure is included. Builder adds the domain.
Optional low-level UI implementations live in `frontend/src/components/`.
The stylesheet provides neutral engineering defaults, not a product identity.
No page composition, navigation shell, palette selector or business lifecycle is required.
Reference screenshots guide the initial Builder when supplied; requirements remain
the functional authority. See `docs/ENGINEERING_STARTER.md`.

Local demo accounts:

| Username | Password | Role |
| --- | --- | --- |
| admin | admin123 | ADMIN, user management |
| user | user123 | USER, own account |

Registration is disabled by default. BCrypt hashes, role/permission checks, JWT
verification and validation are real implementations. Local database/JWT defaults
are intentionally demo-only; this is not a production deployment configuration.

Flyway establishes the initial baseline. `smoke/reset.sql` explicitly restores the
same IDs, users and permissions inside the owned local test database. Builder must
extend its deletes/inserts in relationship order for domain tables and fixtures.
Tests should use returned IDs for newly created records, not assume sequence reset.

The Factory runner sends this SQL through `docker compose exec` to its own MySQL
service. There is no reset HTTP route. The script is outside backend/frontend image
contexts, and smoke test code is excluded from the frontend image context.

The runner publishes ephemeral loopback ports and records actual addresses in
runtime command receipts. It reuses one Compose project for all tests; repairs may
rebuild services within that project. It deletes only that run's project/volume.
Do not run the reset script against an existing or shared customer database.

Set `VITE_APP_NAME`, `VITE_APP_LOCALE` (`en-US` or `zh-CN`) and
`VITE_CURRENCY` at frontend build time where needed. Builder localizes its new pages;
the tiny identity example is English-first with shared en/zh localization plumbing.

Offline Maven tests use H2/MockMvc, not MySQL. Passing those tests and a Vite build
does not prove the Docker/MySQL/Flyway combination; validate that combination in the
separately authorized first connected V2 run.
