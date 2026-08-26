# CUSTOMER_SPEC

## System Overview

| Field | Value | Status | Evidence / Source |
| --- | --- | --- | --- |
| System name | Community Equipment Rental | REQUIRED | Customer Fact |
| Category | Equipment rental / community operations | REQUIRED | Customer Fact |
| Business purpose | Let members browse, book, pay for, pick up, and return shared equipment | REQUIRED | Customer Fact |
| Primary users | Visitor, Member, Staff, Admin | REQUIRED | Customer Fact |
| Deployment model | Docker local deployment | REQUIRED | Customer Fact |
| Explicit technical constraints | Use Golden Master UI; uploaded images persist after restart | REQUIRED | Customer Fact |

## Terminology Dictionary

| Canonical Term | Aliases | Meaning | Status |
| --- | --- | --- | --- |
| MEMBER | user, customer | Registered customer who books equipment | REQUIRED |
| EQUIPMENT | item, rental item | Rentable inventory unit type | REQUIRED |
| STAFF | operator | Employee who confirms pickup/return | REQUIRED |

## Roles

| Role Code | Display Name | Purpose | Account Creation Model | Main Capabilities | Data Scope | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADMIN | Admin | Manage system data and access | Seeded or admin-created | Manage equipment, categories, announcements, banners, members, staff, media | ALL | REQUIRED | Customer Fact |
| STAFF | Staff | Operate pickup and return workflow | Admin-created | Confirm pickup, confirm return, view assigned/active bookings | ALL | REQUIRED | Customer Fact |
| MEMBER | Member | Book and manage own rentals | Self-register | Browse, book, pay, cancel eligible booking, profile, feedback | OWN | REQUIRED | Customer Fact |
| VISITOR | Visitor | Browse public catalog | Anonymous | Browse equipment and public content | public | REQUIRED | Customer Fact |

## Modules

| Module | Required / Optional / Disabled | Involved Roles | Major Actions | Dependencies | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Auth | Required | ADMIN, STAFF, MEMBER | login, registration | User/Role | REQUIRED | Customer Fact |
| Equipment Catalog | Required | all | browse, manage | Media, Category | REQUIRED | Customer Fact |
| Booking | Required | MEMBER, STAFF, ADMIN | create, cancel, pickup, return | Equipment, Wallet | REQUIRED | Customer Fact |
| Wallet | Required | MEMBER | payment, refund | Booking | REQUIRED | Customer Fact |
| Media | Required | ADMIN | upload, select, persist | uploads volume | REQUIRED | Customer Fact |
| Feedback | Required | MEMBER, ADMIN | submit, review | Auth | REQUIRED | Customer Fact |
| Forum | Disabled | none | none | none | ASSUMED | Not mentioned in source |

## Non-Functional Requirements

| Requirement ID | Area | Requirement | Target | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| REQ-NFR-001 | Deployment | Docker local deployment | `docker compose up` style local stack | REQUIRED | Customer Fact |
| REQ-NFR-002 | Persistence | Uploaded images persist after restart | Docker uploads volume | REQUIRED | Customer Fact |
| REQ-NFR-003 | Concurrency | Prevent oversold bookings | inventory non-negative | REQUIRED | Customer Fact |
| REQ-NFR-004 | UI | Use Golden Master UI | existing variants only | REQUIRED | Customer Fact |

## Assumptions

| ID | Assumption | Reason | Impact | Needs Approval |
| --- | --- | --- | --- | --- |
| ASM-001 | Staff can see all active bookings | Source does not define staff assignment | Simpler operations model | yes |
| ASM-002 | Wallet payment is the payment method | Golden Master includes wallet | Reuses existing module | yes |

## Unresolved Items

| ID | Question | Affected Area | Blocking? | Notes |
| --- | --- | --- | --- | --- |
| UNR-001 | What exact refund rule applies after payment but before pickup? | Booking / Wallet | yes | Source says refund rules are not fully specified |
