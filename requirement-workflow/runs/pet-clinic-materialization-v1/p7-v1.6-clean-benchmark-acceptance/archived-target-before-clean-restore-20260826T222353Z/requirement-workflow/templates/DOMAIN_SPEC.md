# DOMAIN_SPEC

This document is the authoritative domain and data contract for implementation.

## Entity Classification

| Classification | Meaning |
| --- | --- |
| `INFRASTRUCTURE` | Platform foundation such as user, role, permission, audit, media. |
| `REUSABLE_MODULE` | Existing Golden Master module adapted or configured for the customer. |
| `CUSTOMER_DOMAIN` | Customer-specific entity required by the target system. |

## Entities

### Entity: `<EntityName>`

| Field | Value |
| --- | --- |
| Requirement IDs |  |
| Classification | `CUSTOMER_DOMAIN` |
| Purpose |  |
| Ownership |  |
| Lifecycle / Status |  |
| Source Status |  |
| Evidence |  |

#### Fields

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Long / UUID | yes | generated | yes | yes | generated | ASSUMED | Golden Master convention |

#### Relationships

| Relationship | Target Entity | Cardinality | Required | Delete Behavior | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |

#### Media Slots

| Slot | Purpose | Multiple? | Required? | Backing Model | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| cover | Primary visual | no | no | MediaAsset or documented raw field |  |  |
| gallery | Supporting visuals | yes | no | MediaAsset or documented raw field |  |  |

#### Audit Fields

| Field | Required | Status | Notes |
| --- | --- | --- | --- |
| createdAt | yes | ASSUMED | Use Golden Master convention where available. |
| updatedAt | yes | ASSUMED | Use Golden Master convention where available. |
| createdBy |  |  |  |
| updatedBy |  |  |  |

## Cross-Entity Constraints

| Requirement ID | Constraint | Entities | Enforcement Point | Status |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## Entities That Bypass MediaAsset

List any image/avatar/banner/gallery fields that remain raw strings.

| Entity | Field | Reason | Migration Needed? | Status |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |
