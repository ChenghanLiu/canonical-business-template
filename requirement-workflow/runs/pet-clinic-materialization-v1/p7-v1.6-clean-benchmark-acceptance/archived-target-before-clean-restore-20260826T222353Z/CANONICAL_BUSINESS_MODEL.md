# Canonical Business Model V1

This template is a demo-showcase software-generation superset. Customer requirements should be mapped into this fixed business language wherever the behavior remains truthful.

## Module Classes

| Module | Class | Purpose |
| --- | --- | --- |
| IDENTITY | FIXED_INFRASTRUCTURE | Users, roles, permissions, JWT authentication, profile, and capability-based authorization. |
| MEDIA | FIXED_INFRASTRUCTURE | Persistent uploaded assets bound to business owners and rendered by public/admin surfaces. |
| NOTIFICATION_IN_APP | FIXED_INFRASTRUCTURE | Persistent read/unread in-app notifications for workflow feedback. |
| CONTENT | FIXED_BUSINESS_CORE | Announcements and banners with media-backed customer rendering. |
| CATEGORY | FIXED_BUSINESS_CORE | Lightweight classification for catalog and feedback-style grouping. |
| CATALOG | FIXED_BUSINESS_CORE | Customer-facing browsable items such as rooms, equipment, products, services, venues, or providers. |
| RESERVATION | FIXED_BUSINESS_CORE | Request and approval lifecycle for time-bound access to a target. |
| ORDER | FIXED_BUSINESS_CORE | Demo order lifecycle with optional wallet-backed demo payment. |
| TASK | FIXED_BUSINESS_CORE | Operational work queue with assignment, lifecycle actions, notes, media, and extension hooks. |
| REVIEW | FIXED_BUSINESS_CORE | Own/public reviews with moderation and configurable eligibility. |
| FEEDBACK | FIXED_BUSINESS_CORE | Customer support submissions, staff processing, replies, and history. |
| FORUM | FIXED_BUSINESS_CORE | Public/member posts, comments, attachments, and moderation. |
| WALLET_DEMO | FIXED_BUSINESS_CORE | Persistent demo balance and ledger for showcase transactions. |
| DASHBOARD | FIXED_BUSINESS_CORE | Reusable dashboard primitives and role-specific dashboard archetypes. |

## Canonical Statuses

Reservation: `PENDING`, `APPROVED`, `ACTIVE`, `COMPLETED`, `REJECTED`, `CANCELLED`.

Task: `PENDING`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`, `ISSUE_REPORTED`.

Order: `CREATED`, `PAID`, `FULFILLED`, `COMPLETED`, `CANCELLED`, `REFUNDED`.

Feedback: `OPEN`, `IN_PROGRESS`, `RESOLVED`, `CLOSED`.

Review: `PENDING`, `VISIBLE`, `HIDDEN`, `REJECTED`.

Content: `DRAFT`, `PUBLISHED`, `DISABLED`.

## Action Vocabulary

Data actions: `CREATE`, `VIEW`, `UPDATE`, `DELETE`.

Workflow actions: `APPROVE`, `REJECT`, `ACTIVATE`, `START`, `COMPLETE`, `CANCEL`, `ASSIGN`, `REASSIGN`, `PAY_DEMO`, `REFUND_DEMO`, `FULFILL`, `REPLY`, `PUBLISH`, `MODERATE`.

Media actions: `UPLOAD`, `LIST`, `PREVIEW`, `UPDATE_METADATA`, `DELETE`, `REORDER`, `SET_COVER`, `REPLACE`.

Use `DOMAIN_ACTION` only when a required customer behavior cannot be honestly represented by the canonical vocabulary.

## Domain Extension Rule

Canonical modules own common behavior, workflow, permissions, media slots, dashboard hooks, and admin/customer surfaces. Typed domain extension tables own customer-specific meaning and fields.

Examples:

- `CatalogItem` + `BoardingRoomDetail`
- `Reservation` + `Pet` + `BoardingStayDetail`
- `Task` + `FeedingTaskDetail`

Do not use giant `extraData` JSON columns or EAV tables as the default extension mechanism.

