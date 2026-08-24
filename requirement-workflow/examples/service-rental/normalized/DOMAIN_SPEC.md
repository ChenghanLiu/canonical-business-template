# DOMAIN_SPEC

## Entities

### Entity: Equipment

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-EQUIPMENT-001, REQ-MEDIA-001 |
| Classification | `CUSTOMER_DOMAIN` |
| Purpose | Rentable equipment type with stock and media |
| Ownership | ADMIN managed |
| Lifecycle / Status | active, inactive |
| Source Status | REQUIRED |
| Evidence | Customer Fact |

#### Fields

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Long | yes | generated | yes | yes | generated | ASSUMED | Golden Master convention |
| name | String | yes | non-empty | no | yes | none | REQUIRED | Customer Fact |
| categoryId | Long | yes | existing category | no | yes | none | REQUIRED | Customer Fact |
| description | Text | no | max length TBD | no | no | empty | REQUIRED | Customer Fact |
| dailyPrice | Decimal | yes | >= 0 | no | no | 0 | REQUIRED | Customer Fact |
| depositAmount | Decimal | yes | >= 0 | no | no | 0 | REQUIRED | Customer Fact |
| stockCount | Integer | yes | >= 0 | no | yes | 0 | REQUIRED | Customer Fact |
| status | Enum | yes | active/inactive | no | yes | active | REQUIRED | Customer Fact |

#### Relationships

| Relationship | Target Entity | Cardinality | Required | Delete Behavior | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| category | EquipmentCategory | many-to-one | yes | restrict if used | REQUIRED | Customer Fact |
| bookings | Booking | one-to-many | no | restrict active bookings | REQUIRED | Customer Fact |
| media | MediaAsset | one-to-many by ownerType/ownerId/slot | no | preserve until explicitly deleted | REQUIRED | Customer Fact |

#### Media Slots

| Slot | Purpose | Multiple? | Required? | Backing Model | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| cover | Catalog card and detail hero | no | no | MediaAsset | REQUIRED | Customer Fact |
| gallery | Detail page supporting images | yes | no | MediaAsset | REQUIRED | Customer Fact |

### Entity: Booking

| Field | Value |
| --- | --- |
| Requirement IDs | REQ-BOOKING-001, REQ-BOOKING-002 |
| Classification | `REUSABLE_MODULE` |
| Purpose | Member equipment rental workflow record |
| Ownership | MEMBER owns own bookings |
| Lifecycle / Status | pending_payment, paid, approved, completed, canceled |
| Source Status | REQUIRED |
| Evidence | Customer Fact |

#### Fields

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| memberId | Long | yes | existing member | no | yes | none | REQUIRED | Customer Fact |
| equipmentId | Long | yes | active equipment | no | yes | none | REQUIRED | Customer Fact |
| quantity | Integer | yes | > 0 and available | no | no | 1 | REQUIRED | Customer Fact |
| startDate | Date | yes | valid date | no | yes | none | REQUIRED | Customer Fact |
| endDate | Date | yes | after startDate | no | yes | none | ASSUMED | Rental duration needed |
| status | Enum | yes | valid lifecycle state | no | yes | pending_payment | REQUIRED | Customer Fact |

## Cross-Entity Constraints

| Requirement ID | Constraint | Entities | Enforcement Point | Status |
| --- | --- | --- | --- | --- |
| REQ-BOOKING-003 | Active booked quantity cannot exceed available stock | Equipment, Booking | booking create/cancel/return service | REQUIRED |
| REQ-BOOKING-004 | Inventory cannot become negative | Equipment, Booking | booking workflow service | REQUIRED |

## Entities That Bypass MediaAsset

| Entity | Field | Reason | Migration Needed? | Status |
| --- | --- | --- | --- | --- |
| None expected | n/a | MediaAsset requested for uploads | no | REQUIRED |
