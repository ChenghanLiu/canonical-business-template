# MODULE_SELECTION

Select which Golden Master modules are enabled, disabled, configured, modified, or new for the customer system.

## Module Status Values

| Status | Meaning |
| --- | --- |
| `KEEP_UNCHANGED` | Keep existing module behavior and customer surface as-is because it matches the domain. |
| `KEEP_AS_INFRASTRUCTURE_ONLY` | Keep implementation internally but remove/translate customer-facing routes, navigation, seed data, and copy. |
| `DOMAIN_ADAPT` | Reuse module pattern/capability with customer-domain terminology, data, routes, permissions, and UI. |
| `DISABLE_CUSTOMER_SURFACE` | Keep code if needed but hide/remove customer-facing surface. |
| `REMOVE_IF_SAFE` | Remove module from customer copy when no runtime dependency remains. |
| `NEW_CUSTOMER_MODULE` | Add a customer-specific feature module in implementation stage. |

## Selection

| Module | Selection Status | Reason | Visible To Roles | Backend route surface | Frontend route surface | Navigation | Seed data | Permissions | Customer-facing copy | Related Requirements | Implementation Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Auth | KEEP_UNCHANGED |  |  | retained | retained | retained/adapted | retained/adapted | retained | translated as needed |  |  |
| Users / Roles / Permissions | DOMAIN_ADAPT |  |  | retained/adapted | retained/adapted | role-aware | domain roles | domain permissions | translated |  |  |
| Media | KEEP_AS_INFRASTRUCTURE_ONLY / DOMAIN_ADAPT |  |  | retained | media library or entity-bound only | role-aware | domain media | media permissions | image/photo/document wording |  |  |
| Resources |  |  |  |  |  |  |  |  |  |  |  |
| Bookings |  |  |  |  |  |  |  |  |  |  |  |
| Wallet |  |  |  |  |  |  |  |  |  |  |  |
| Forum |  |  |  |  |  |  |  |  |  |  |  |
| Feedback |  |  |  |  |  |  |  |  |  |  |  |
| Announcements |  |  |  |  |  |  |  |  |  |  |  |
| Banners |  |  |  |  |  |  |  |  |  |  |  |
| Analytics |  |  |  |  |  |  |  |  |  |  |  |
| Customer-specific modules | NEW_CUSTOMER_MODULE |  |  | new feature routes | new feature views | domain-specific | domain seeds | domain permissions | domain copy |  |  |

## Superseded Surface Check

For every module marked `KEEP_AS_INFRASTRUCTURE_ONLY`, `DOMAIN_ADAPT`, `DISABLE_CUSTOMER_SURFACE`, or `REMOVE_IF_SAFE`, verify:

- [ ] backend route exposure is intentional
- [ ] frontend route exposure is intentional
- [ ] navigation reflects the module status
- [ ] seed data is removed, replaced, or hidden
- [ ] permissions do not expose disabled customer surfaces
- [ ] customer-facing copy uses domain terminology
- [ ] any retained generic implementation is internal only and documented

## Architecture Impact

For every `NEW_CUSTOMER_MODULE`, record the intended feature package and layer placement in `ARCHITECTURE_CONVERSION_REPORT.md`.
