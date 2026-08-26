# Architecture Preservation Rules

The Golden Master's architectural organization is authoritative for conversions.

**A successful functional conversion that significantly degrades code organization is a failed conversion.**

Conversion Agents must preserve clean module and layer structure unless a new customer-specific feature genuinely requires a new module/package. Do not collapse entities, repositories, DTOs, services, and controllers into monolithic files merely because it is faster to generate.

## Reusable Infrastructure

Reusable infrastructure should remain in its stable Golden Master structure:

- Auth
- JWT
- RBAC
- User
- MediaAsset and upload infrastructure
- Wallet infrastructure
- Forum infrastructure
- Feedback infrastructure
- shared API/error handling
- Docker/Flyway conventions

Do not mix customer-domain entities into reusable infrastructure files for convenience.

## Customer-Specific Domain

Customer-specific business concepts should live in clearly identifiable feature modules/packages.

Examples:

- `ski/equipment`
- `ski/rental`
- `ski/coach`
- `ski/ticket`
- `laboratory/equipment`
- `dormitory/room`

The same canonical customer domain name should remain traceable across:

- `DOMAIN_SPEC`
- backend feature package
- frontend feature/module
- routes
- permissions
- navigation
- acceptance tests

Avoid mismatches such as backend `SkiEquipment`, frontend `Resource`, and navigation `Explore`.

## Backend Package Conventions

Prefer feature-based packages for customer-specific domains. Exact naming should follow existing Golden Master conventions.

Conceptual target:

```text
backend/src/main/java/com/example/ops/
  auth/
  user/
  media/
  wallet/
  forum/
  feedback/
  content/

  customer-domain/
    feature-a/
      Entity.java
      Repository.java
      Service.java
      Controller.java
      Request.java
    feature-b/
      Entity.java
      Repository.java
      Service.java
      Controller.java
      Request.java
```

Do not blindly enforce one class per file when the Golden Master intentionally groups tiny related DTOs. Do strongly prevent giant files containing unrelated architectural layers.

## Layer Boundary Rules

Customer-specific code should normally respect:

```text
Controller -> Service -> Repository -> Entity
```

DTO/request/response types should be placed with the feature they support or in a feature-local DTO/request area.

Do not place:

- REST controllers inside entity files
- repositories beside UI/domain seed definitions in giant files
- unrelated features in a single `CustomerDomain.java`, `SkiDomain.java`, or `AllServices.java`
- reusable infrastructure and customer-specific domain logic in the same file

unless the Golden Master intentionally follows that structure and the exception is documented.

## Frontend Feature Structure

Customer-specific Vue code should preferably be grouped by feature/domain rather than dumped into a giant generic view.

Conceptual target:

```text
frontend/src/
  features/
    equipment/
    rentals/
    coaches/
    tickets/
  views/
  components/
  layouts/
  config/
```

Follow current Golden Master conventions if they differ. Do not perform arbitrary mass restructure solely for aesthetics. The rule is for future conversions and customer-specific feature additions.

## Module Replacement Rule

Adding a customer-domain replacement is not sufficient if the superseded generic Golden Master module remains exposed.

If `SkiEquipment` replaces `ManagedResource`, verify:

- generic Resource frontend route disabled/removed
- generic Resource navigation disabled/removed
- generic Resource seed data removed/replaced
- generic Resource CTA removed/replaced
- generic Resource customer copy removed
- generic Resource customer API usage removed from customer-facing flows

The generic implementation may remain internally only if reused intentionally and hidden from customer-facing IA.

## Module Selection Must Drive Code Surface

`MODULE_SELECTION.md` must classify every Golden Master module as one of:

- `KEEP_UNCHANGED`
- `KEEP_AS_INFRASTRUCTURE_ONLY`
- `DOMAIN_ADAPT`
- `DISABLE_CUSTOMER_SURFACE`
- `REMOVE_IF_SAFE`
- `NEW_CUSTOMER_MODULE`

The Conversion Agent must honor these classifications at:

- backend route level
- frontend route level
- navigation
- seed data
- permissions
- customer-facing copy

## Monolithic File Guard

Flag for manual review when a customer-specific Java file contains multiple architectural categories, especially:

- several `@Entity` classes
- several repositories
- `@Service`
- `@RestController`

Do not fail solely on line count. Treat `Entity + Repository + Service + Controller` in one customer-domain file as a strong architecture smell.

Also flag broad files named like:

- `CustomerDomain.java`
- `SkiDomain.java`
- `AllServices.java`
- `AllControllers.java`

when they collapse multiple independent modules.

## Architecture Preservation Gate

Before a customer system can be `READY FOR HUMAN ACCEPTANCE`, verify:

- module boundaries remain understandable
- customer-specific domain is identifiable
- no major layer collapse
- reusable infrastructure remains isolated
- new modules follow Golden Master conventions
- superseded generic customer surfaces are disabled
- no unnecessary duplicate domain models
- architecture deviations are documented in `ARCHITECTURE_CONVERSION_REPORT.md`

Fail if:

- customer backend collapses into monolithic layer-mixed files
- reusable infrastructure and customer domain become tangled
- disabled generic modules remain exposed
- feature ownership becomes unclear
