# DOMAIN_SPEC

This document is the authoritative domain and data contract for the ski resort implementation stage.

## Entity Classification

| Classification | Meaning |
| --- | --- |
| `INFRASTRUCTURE` | Platform foundation such as user, role, permission, audit, media. |
| `REUSABLE_MODULE` | Existing Golden Master module adapted or configured. |
| `CUSTOMER_DOMAIN` | Ski resort-specific entity or workflow record. |

## Entity Summary

| Entity | Classification | Purpose | Ownership | Lifecycle / Status | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- |
| User | INFRASTRUCTURE | Login identity for four roles | system/admin | enabled/disabled | REQ-AUTH-001 | REQUIRED |
| Role | INFRASTRUCTURE | Role assignment | system | active | REQ-AUTH-001 | REQUIRED |
| Permission | INFRASTRUCTURE | Capability permissions | system | active | REQ-AUTH-001 | REQUIRED |
| MemberProfile | CUSTOMER_DOMAIN | Member personal info | MEMBER | active | REQ-AUTH-002, REQ-PROFILE-001 | REQUIRED |
| CustomerServiceProfile | CUSTOMER_DOMAIN | Employee profile for service staff | ADMIN/CUSTOMER_SERVICE | active/inactive | REQ-ADMIN-002 | REQUIRED |
| CoachProfile | CUSTOMER_DOMAIN | Coach identity, level, photo, contact, bio | ADMIN/CUSTOMER_SERVICE/COACH | active/inactive | REQ-COACH-001 | REQUIRED |
| VenueInfo | CUSTOMER_DOMAIN | Venue environment, opening hours, safety notes | CUSTOMER_SERVICE | published/draft | REQ-VENUE-001 | REQUIRED |
| Announcement | REUSABLE_MODULE | Notice/activity/safety content | CUSTOMER_SERVICE | draft/published/archived | REQ-VENUE-002 | REQUIRED |
| Banner | REUSABLE_MODULE | Venue carousel image | CUSTOMER_SERVICE | active/inactive | REQ-VENUE-002 | REQUIRED |
| SkiEquipment | CUSTOMER_DOMAIN | Rentable equipment catalog item | CUSTOMER_SERVICE | on_shelf/off_shelf | REQ-EQUIPMENT-001 | REQUIRED |
| EquipmentCategory | CUSTOMER_DOMAIN | Equipment type taxonomy | CUSTOMER_SERVICE | active/inactive | REQ-EQUIPMENT-001 | REQUIRED |
| EquipmentInteraction | CUSTOMER_DOMAIN | Like/favorite relation | MEMBER | active/deleted | REQ-EQUIPMENT-003 | UNRESOLVED |
| RentalOrder | REUSABLE_MODULE | Equipment rental lifecycle/order | MEMBER/CUSTOMER_SERVICE | created/paid/picked_up/returned/closed/canceled | REQ-RENTAL-001 | REQUIRED |
| CoachScheduleSlot | CUSTOMER_DOMAIN | Coach bookable work time slot | CUSTOMER_SERVICE/COACH | available/booked/unavailable | REQ-COACH-003 | REQUIRED |
| CoachBooking | REUSABLE_MODULE | Member coach appointment order | MEMBER/COACH/CUSTOMER_SERVICE | created/paid/canceled/completed/refunded | REQ-COACH-003 | REQUIRED |
| TicketProduct | CUSTOMER_DOMAIN | Sellable venue ticket for date/venue | CUSTOMER_SERVICE | on_sale/off_sale/sold_out | REQ-TICKET-001 | REQUIRED |
| TicketOrder | CUSTOMER_DOMAIN | Member ticket purchase and voucher | MEMBER/CUSTOMER_SERVICE | created/paid/canceled/used/refunded | REQ-TICKET-002 | REQUIRED |
| Wallet | REUSABLE_MODULE | Member account balance | MEMBER | active/frozen | REQ-WALLET-001 | REQUIRED |
| WalletTransaction | REUSABLE_MODULE | Ledger for recharge/payment/refund/deposit | MEMBER/system | posted/reversed | REQ-WALLET-001 | REQUIRED |
| ForumPost | REUSABLE_MODULE | Member community post with images | MEMBER | published/deleted | REQ-FORUM-001 | REQUIRED |
| ForumComment | REUSABLE_MODULE | Comment/reply tree | MEMBER | published/deleted | REQ-FORUM-002 | REQUIRED |
| ForumLike | REUSABLE_MODULE | Like interaction | MEMBER | active/deleted | REQ-FORUM-002 | REQUIRED |
| Feedback | REUSABLE_MODULE | Member issue/suggestion and handling status | MEMBER/CUSTOMER_SERVICE | submitted/replied/closed | REQ-FEEDBACK-001 | REQUIRED |
| FeedbackReply | CUSTOMER_DOMAIN | Multiple text/image replies if threading is required | CUSTOMER_SERVICE/ADMIN | posted/deleted | REQ-FEEDBACK-003 | UNRESOLVED |
| MediaAsset | INFRASTRUCTURE | Uploaded media metadata and public URL | owner/business entity | active/deleted | REQ-MEDIA-001 | REQUIRED |

## Entity Field Contracts

### User

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Long | yes | generated | yes | yes | generated | ASSUMED | Golden Master convention |
| username | String | yes | non-empty | yes | yes | none | REQUIRED | login/account |
| passwordHash | String | yes | hashed | no | no | none | REQUIRED | login/password |
| enabled | Boolean | yes | boolean | no | yes | true | ASSUMED | account lifecycle |
| roles | Role set | yes | one or more | no | yes | MEMBER for registration | REQUIRED | four roles |

### MemberProfile

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| userId | Long | yes | existing MEMBER user | yes | yes | none | REQUIRED | member registration |
| realName | String | yes | non-empty | no | yes | none | REQUIRED | "姓名" |
| phone | String | yes | phone-like | yes | yes | none | REQUIRED | "手机号" |
| avatarMediaId | Long | no | MediaAsset USER/AVATAR | no | no | null | ASSUMED | profile media pattern |

### CustomerServiceProfile

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| userId | Long | yes | CUSTOMER_SERVICE user | yes | yes | none | REQUIRED | employee login |
| employeeNo | String | yes | non-empty | yes | yes | none | REQUIRED | admin-assigned work number |
| displayName | String | yes | non-empty | no | yes | none | ASSUMED | profile editing |
| phone | String | no | phone-like | no | no | null | ASSUMED | profile editing |

### CoachProfile

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| userId | Long | yes | COACH user | yes | yes | none | REQUIRED | coach role |
| employeeNo | String | yes | non-empty | yes | yes | none | REQUIRED | admin-assigned work number |
| name | String | yes | non-empty | no | yes | none | REQUIRED | coach info |
| gender | String/Enum | no | allowed values TBD | no | no | null | REQUIRED | coach info |
| level | Enum | yes | beginner/intermediate/advanced | no | yes | none | REQUIRED | level filter |
| contact | String | yes | phone/contact | no | no | none | REQUIRED | coach info |
| bio | Text | no | max length TBD | no | no | empty | REQUIRED | coach intro |
| status | Enum | yes | active/inactive | no | yes | active | REQUIRED | service listing |

### VenueInfo

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Long | yes | generated | yes | yes | generated | ASSUMED | Golden Master convention |
| type | Enum | yes | environment/safety_note/opening_hours | no | yes | environment | REQUIRED | venue info |
| title | String | yes | non-empty | no | yes | none | REQUIRED | notices/environment |
| content | Text | yes | non-empty | no | no | none | REQUIRED | venue info |
| openStartTime | Time | no | valid time | no | no | null | REQUIRED | ticket/equipment open hours |
| openEndTime | Time | no | after start | no | no | null | REQUIRED | ticket/equipment open hours |
| status | Enum | yes | draft/published | no | yes | draft | REQUIRED | uploaded content |

### SkiEquipment

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Long | yes | generated | yes | yes | generated | ASSUMED | Golden Master convention |
| name | String | yes | non-empty | no | yes | none | REQUIRED | equipment list/detail |
| categoryId | Long | yes | active category | no | yes | none | REQUIRED | equipment type |
| brand | String | no | max length TBD | no | yes | null | REQUIRED | brand |
| specification | String | no | max length TBD | no | no | null | REQUIRED | spec |
| hourlyPrice | Decimal | yes | >= 0 | no | no | 0 | REQUIRED | hourly charge |
| stockQuantity | Integer | yes | >= 0 | no | yes | 0 | REQUIRED | inventory |
| totalQuantity | Integer | yes | >= stockQuantity | no | no | 0 | REQUIRED | total quantity |
| depositAmount | Decimal | yes | >= 0 | no | no | 0 | REQUIRED | deposit |
| status | Enum | yes | on_shelf/off_shelf | no | yes | off_shelf | REQUIRED | shelf status |
| likeCount | Integer | no | >= 0 | no | no | 0 | UNRESOLVED | DB design mentions likes |
| favoriteCount | Integer | no | >= 0 | no | no | 0 | UNRESOLVED | DB design mentions favorites |

### RentalOrder

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orderNo | String | yes | generated | yes | yes | generated | REQUIRED | electronic receipt |
| memberId | Long | yes | MEMBER | no | yes | none | REQUIRED | rental owner |
| equipmentId | Long | yes | on_shelf equipment | no | yes | none | REQUIRED | equipment selected |
| plannedStartAt | DateTime | yes | within venue hours | no | yes | none | REQUIRED | rental time period |
| plannedEndAt | DateTime | yes | after plannedStartAt, hourly granularity | no | yes | none | REQUIRED | hourly rental |
| pickupAt | DateTime | no | set by CUSTOMER_SERVICE | no | yes | null | REQUIRED | pickup workflow |
| returnedAt | DateTime | no | after pickup | no | yes | null | REQUIRED | return workflow |
| rentalAmount | Decimal | yes | >= 0 | no | no | computed | REQUIRED | rental payment |
| depositAmount | Decimal | yes | >= 0 | no | no | from equipment | REQUIRED | deposit |
| depositRefundAmount | Decimal | no | 0..depositAmount | no | no | null | REQUIRED | deposit refund |
| depositRefundRemark | String | no | max length TBD | no | no | null | REQUIRED | refund remark |
| electronicReceiptCode | String | yes | generated | yes | yes | generated | REQUIRED | pickup ticket |
| status | Enum | yes | created/paid/picked_up/returned/closed/canceled | no | yes | created | REQUIRED | lifecycle |

### CoachScheduleSlot

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| coachId | Long | yes | active coach | no | yes | none | REQUIRED | coach time slot |
| startAt | DateTime | yes | valid | no | yes | none | REQUIRED | course time |
| endAt | DateTime | yes | after start | no | yes | none | REQUIRED | course time |
| status | Enum | yes | available/booked/unavailable | no | yes | available | REQUIRED | slot availability |
| unique(coachId,startAt,endAt) | Constraint | yes | no duplicate slot | yes | yes | n/a | REQUIRED | double-book prevention |

### CoachBooking

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bookingNo | String | yes | generated | yes | yes | generated | REQUIRED | booking order |
| memberId | Long | yes | MEMBER | no | yes | none | REQUIRED | appointment person |
| coachId | Long | yes | active coach | no | yes | none | REQUIRED | selected coach |
| slotId | Long | yes | available slot | yes while active | yes | none | REQUIRED | no double booking |
| contactName | String | yes | non-empty | no | no | none | REQUIRED | fill personal info |
| contactPhone | String | yes | phone-like | no | no | none | REQUIRED | fill personal info |
| appointmentAmount | Decimal | yes | >= 0 | no | no | TBD | UNRESOLVED | full fee vs deposit unclear |
| completionStatus | Enum | yes | not_completed/completed | no | yes | not_completed | REQUIRED | order detail sync |
| status | Enum | yes | created/paid/canceled/completed/refunded | no | yes | created | REQUIRED | lifecycle |

### TicketProduct

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| venueNo | String | yes | non-empty | no | yes | none | REQUIRED | venue number |
| ticketDate | Date | yes | date | no | yes | none | REQUIRED | selected date |
| price | Decimal | yes | >= 0 | no | no | 0 | REQUIRED | ticket price |
| capacity | Integer | yes | >= 0 | no | yes | 0 | REQUIRED | ticket count limit |
| soldCount | Integer | yes | 0..capacity | no | yes | 0 | REQUIRED | capacity |
| openStartTime | Time | yes | valid | no | no | none | REQUIRED | opening hours |
| openEndTime | Time | yes | after start | no | no | none | REQUIRED | opening hours |
| status | Enum | yes | on_sale/off_sale/sold_out | no | yes | off_sale | REQUIRED | sell status |

### TicketOrder

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orderNo | String | yes | generated | yes | yes | generated | REQUIRED | purchase order |
| memberId | Long | yes | MEMBER | no | yes | none | REQUIRED | buyer |
| ticketProductId | Long | yes | on_sale ticket | no | yes | none | REQUIRED | ticket product |
| quantity | Integer | yes | > 0 and available | no | no | 1 | REQUIRED | ticket count |
| amount | Decimal | yes | price * quantity | no | no | computed | REQUIRED | payment |
| voucherCode | String | yes | generated QR/barcode payload | yes | yes | generated | REQUIRED | electronic voucher |
| status | Enum | yes | created/paid/canceled/used/refunded | no | yes | created | REQUIRED | lifecycle |

### Wallet / WalletTransaction

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| wallet.userId | Long | yes | MEMBER | yes | yes | none | REQUIRED | account amount |
| wallet.balance | Decimal | yes | >= 0 unless overdraft allowed | no | no | 0 | REQUIRED | balance |
| transaction.type | Enum | yes | recharge/payment/refund/deposit_refund/overtime_deduction | no | yes | none | REQUIRED | ledger |
| transaction.amount | Decimal | yes | > 0 | no | no | none | REQUIRED | amount flow |
| transaction.relatedOrderType | Enum | no | rental/coach/ticket | no | yes | null | REQUIRED | payment/refund records |
| transaction.relatedOrderId | Long | no | existing order | no | yes | null | REQUIRED | traceability |
| transaction.remark | String | no | max length TBD | no | no | null | REQUIRED | deposit refund remark |

### ForumPost / ForumComment / ForumLike

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| post.authorId | Long | yes | MEMBER | no | yes | none | REQUIRED | member posts |
| post.content | Text | yes | non-empty or image present | no | yes | none | REQUIRED | text + image |
| comment.postId | Long | yes | post exists | no | yes | none | REQUIRED | comments |
| comment.parentCommentId | Long | no | comment exists | no | yes | null | REQUIRED | replies |
| like.targetType | Enum | yes | post/comment | no | yes | post | REQUIRED | likes |
| like.targetId | Long | yes | target exists | no | yes | none | REQUIRED | likes |
| unique(userId,targetType,targetId) | Constraint | yes | one active like per target | yes | yes | n/a | ASSUMED | interaction integrity |

### Feedback / FeedbackReply

| Field | Type | Required | Validation | Unique | Indexed | Default | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| feedback.memberId | Long | yes | MEMBER | no | yes | none | REQUIRED | submit feedback |
| feedback.category | Enum/String | no | damage/booking/other | no | yes | other | ASSUMED | examples given |
| feedback.content | Text | yes | non-empty | no | no | none | REQUIRED | issue/suggestion |
| feedback.status | Enum | yes | submitted/replied/closed | no | yes | submitted | REQUIRED | processing result |
| reply.feedbackId | Long | yes | feedback exists | no | yes | none | UNRESOLVED | one reply vs thread unclear |
| reply.replierId | Long | yes | ADMIN or CUSTOMER_SERVICE | no | yes | none | REQUIRED | service/admin reply |
| reply.content | Text | yes | non-empty or image present | no | no | none | REQUIRED | text/image reply |

## Relationships

| Relationship | Target Entity | Cardinality | Required | Delete Behavior | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| User.roles | Role | many-to-many | yes | restrict if assigned | REQUIRED | RBAC |
| User.memberProfile | MemberProfile | one-to-one | for MEMBER | cascade/profile delete | REQUIRED | registration |
| User.customerServiceProfile | CustomerServiceProfile | one-to-one | for CUSTOMER_SERVICE | cascade/profile delete | REQUIRED | employee login |
| User.coachProfile | CoachProfile | one-to-one | for COACH | restrict if bookings exist | REQUIRED | coach management |
| SkiEquipment.category | EquipmentCategory | many-to-one | yes | restrict if equipment exists | REQUIRED | equipment type |
| SkiEquipment.media | MediaAsset | one-to-many by owner/slot | yes for cover | explicit media delete | REQUIRED | equipment image |
| RentalOrder.member | User | many-to-one | yes | restrict active orders | REQUIRED | rental |
| RentalOrder.equipment | SkiEquipment | many-to-one | yes | restrict active rentals | REQUIRED | rental |
| CoachScheduleSlot.coach | CoachProfile | many-to-one | yes | restrict booked slots | REQUIRED | scheduling |
| CoachBooking.slot | CoachScheduleSlot | one-to-one active | yes | release on cancellation | REQUIRED | no duplicate slot |
| CoachBooking.member | User | many-to-one | yes | restrict active bookings | REQUIRED | appointment |
| TicketOrder.product | TicketProduct | many-to-one | yes | restrict paid tickets | REQUIRED | ticket |
| TicketOrder.member | User | many-to-one | yes | restrict paid tickets | REQUIRED | ticket |
| Wallet.user | User | one-to-one | yes for MEMBER | restrict if transactions | REQUIRED | account amount |
| WalletTransaction.wallet | Wallet | many-to-one | yes | append-only preferred | REQUIRED | ledger |
| ForumComment.parent | ForumComment | many-to-one | no | soft delete | REQUIRED | replies |
| MediaAsset.owner | business entity | polymorphic ownerType/ownerId/slotName | no | explicit delete/orphan rules | REQUIRED | media pattern |

## Media Slots

| Owner Type | Slot | Purpose | Multiple? | Required? | Backing Model | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VENUE | BANNER | Venue carousel | yes | yes | MediaAsset | REQUIRED | venue carousel |
| VENUE | ENVIRONMENT | Venue environment images | yes | no | MediaAsset | REQUIRED | venue environment |
| ANNOUNCEMENT | COVER | Activity/notice cover | no | no | MediaAsset | ASSUMED | announcement pattern |
| SKI_EQUIPMENT | COVER | Equipment primary image | no | yes | MediaAsset | REQUIRED | equipment image |
| SKI_EQUIPMENT | GALLERY | Equipment detail images | yes | no | MediaAsset | ASSUMED | detail listing |
| COACH | AVATAR | Coach photo | no | yes | MediaAsset | REQUIRED | coach photo |
| FORUM_POST | ATTACHMENT | Forum post images | yes | no | MediaAsset | REQUIRED | text + image post |
| FEEDBACK | ATTACHMENT | Feedback/reply image evidence | yes | no | MediaAsset | REQUIRED | text/image reply |
| USER | AVATAR | Member/staff/coach avatar | no | no | MediaAsset | ASSUMED | profile image pattern |

## Cross-Entity Constraints

| Requirement ID | Constraint | Entities | Enforcement Point | Status |
| --- | --- | --- | --- | --- |
| REQ-TICKET-002 | Paid ticket quantity cannot exceed capacity | TicketProduct, TicketOrder | ticket purchase transaction/unique stock update | REQUIRED |
| REQ-COACH-003 | Same coach time slot cannot have multiple active bookings | CoachScheduleSlot, CoachBooking | unique active slot booking + transaction | REQUIRED |
| REQ-COACH-004 | Cancelled coach booking releases schedule slot | CoachBooking, CoachScheduleSlot, Wallet | cancellation service | REQUIRED |
| REQ-RENTAL-001 | Rental period must be inside venue opening hours | RentalOrder, VenueInfo/TicketProduct | rental create validation | REQUIRED |
| REQ-RENTAL-004 | Available inventory cannot become negative | SkiEquipment, RentalOrder | rental create/cancel/return transaction | REQUIRED |
| REQ-WALLET-001 | Every payment/refund/deposit movement creates wallet ledger record | Wallet, WalletTransaction, Orders | wallet service | REQUIRED |
| REQ-FORUM-002 | Member can like a target at most once unless unlike is supported | ForumLike | unique constraint | ASSUMED |

## Entities That Bypass MediaAsset

| Entity | Field | Reason | Migration Needed? | Status |
| --- | --- | --- | --- | --- |
| None planned | n/a | Compiler requires Golden Master MediaAsset pattern for images | no | REQUIRED |
