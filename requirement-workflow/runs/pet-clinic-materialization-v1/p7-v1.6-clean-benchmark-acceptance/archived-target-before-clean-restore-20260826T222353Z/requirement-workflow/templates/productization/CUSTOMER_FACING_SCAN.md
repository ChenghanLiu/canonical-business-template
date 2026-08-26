# Customer-Facing Scan

Purpose: provide a repeatable scan before declaring a converted customer system ready.

Run this scan against customer-facing frontend files, especially:

- `frontend/src/views/**/*.vue`
- `frontend/src/components/**/*.vue` when copied/adapted into customer pages
- `frontend/src/config/demoContent.ts`
- `frontend/src/appMeta.ts`
- frontend seed/display constants

Exclude:

- developer docs
- architecture reports
- acceptance reports
- backend source code
- database migrations unless seed labels are customer-visible
- the Golden Master template itself when it is not a converted customer app

## Suggested Text Scan

Review matches for:

```text
resource
resources
persisted
API
MySQL
workflow
CRUD
RBAC
backend
frontend
configurable
database
record
real data
real persisted
workflow entry
MediaAsset
```

Do not blindly ban every occurrence. Check each against `DOMAIN_TERMINOLOGY_MAP.md`.

## Generic Seed Data Scan

Review customer-visible seed/display data for Golden Master reference labels:

```text
Shared Equipment Kit
Flexible Service Space
Guided Service Session
Reservable Asset
Service Room
Configured per conversion
Reusable community post
```

## Duplicate Action Scan

Inspect the first viewport and major pages for duplicated primary actions:

- Header Login + Hero Login
- two equivalent "start" buttons in one viewport
- navigation item and CTA with unclear overlapping destination

## Role Surface Scan

Inspect each authenticated role separately:

- unrelated role-specific navigation
- direct URL access to role-specific pages
- role-specific CTAs visible to wrong actors
- ADMIN receiving member/provider/service transaction actions without explicit requirement
- mismatch between route guards and API/business operation permissions

## Presentation Scan

Inspect whether pages fall into raw-rendering patterns:

- giant repeated cards for every record
- identical presentation for the same entity across all contexts
- account center as raw record dump
- service/provider workspace as passive history
- visual entities rendered text-only without placeholder/media slot

## Result Table

| File/route | Match | Customer-facing? | Allowed by terminology map? | Action |
| --- | --- | --- | --- | --- |
|  |  | yes/no | yes/no | remove / translate / justify |
