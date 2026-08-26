# One-Time Experiment Cleanup Report

## Scope

Manual cleanup was performed only for clearly disposable/rebuildable experimental artifacts under `/Users/liuchenghan/Desktop` and Docker resources associated with stopped experiment stacks.

No cleanup automation, scripts, cron jobs, workflow hooks, recurring tasks, or framework cleanup policies were created.

## Disk Usage

Before cleanup:

- Desktop volume: `228Gi` size, `174Gi` used, `29Gi` available, `86%` capacity.
- Docker: `77` images, `60` containers, `46` local volumes, `758` build-cache entries.
- Docker reclaimable snapshot: `27.26GB` images, `1.361GB` local volumes, `9.906GB` build cache.

After cleanup:

- Desktop volume: `228Gi` size, `173Gi` used, `30Gi` available, `86%` capacity.
- Docker: `61` images, `45` containers, `38` local volumes, `758` build-cache entries.
- Docker reclaimable snapshot: `28.58GB` images, `1.568GB` local volumes, `10.76GB` build cache.

Observed volume-level free space increased by approximately `1Gi`. The classified filesystem project snapshots removed represented approximately `3.75Gi` of duplicate benchmark material; Docker accounting can vary because image layers, build cache, and the Docker VM reclaim storage asynchronously.

## Deleted Filesystem Paths

| Path | Classification | Approx Size | Reason |
| --- | --- | ---: | --- |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-archive-before-attempt8-20260825223918` | `SUPERSEDED_EXPERIMENT` | `333M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-archived-before-p7-v1.1-clean-20260826-070836` | `SUPERSEDED_EXPERIMENT` | `242M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-attempt8-archive-20260826` | `SUPERSEDED_EXPERIMENT` | `334M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-attempt9-archive-before-attempt10-20260826` | `SUPERSEDED_EXPERIMENT` | `337M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1-preserved-before-fresh-p4-20260826063350` | `SUPERSEDED_EXPERIMENT` | `242M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.archived-before-attempt7-20260825172059` | `SUPERSEDED_EXPERIMENT` | `332M` | Superseded generated pet-clinic benchmark archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.attempt4-failed-backup-20260825030146` | `SUPERSEDED_EXPERIMENT` | `327M` | Failed generated benchmark backup; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.attempt5-failed-backup-20260825035427` | `SUPERSEDED_EXPERIMENT` | `331M` | Failed generated benchmark backup; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.partial-v1.5-restore-20260826T210207Z` | `SUPERSEDED_EXPERIMENT` | `142M` | Partial generated restore artifact; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.pre-p7-v1.3-acceptance-20260826144413` | `SUPERSEDED_EXPERIMENT` | `247M` | Superseded generated acceptance archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.pre-v1.4-acceptance-20260826T202605Z` | `SUPERSEDED_EXPERIMENT` | `361M` | Superseded generated acceptance archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.pre-v1.5-acceptance-20260826T210121Z` | `SUPERSEDED_EXPERIMENT` | `367M` | Superseded generated acceptance archive; no `.git`; current benchmark preserved. |
| `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1.pre-v12-acceptance-archive-20260826074655` | `SUPERSEDED_EXPERIMENT` | `244M` | Superseded generated acceptance archive; no `.git`; current benchmark preserved. |

Total classified filesystem snapshot size removed: approximately `3.75Gi`.

## Deleted Docker Resources

Stopped containers removed:

- `community_fresh_grocery_v4-frontend-1`
- `community_fresh_grocery_v4-backend-1`
- `community_fresh_grocery_v4-mysql-1`
- `pet_boarding_care_center-backend-1`
- `pet_boarding_care_center-frontend-1`
- `pet_boarding_care_center-mysql-1`
- `venue_booking_v4_fixture-frontend-1`
- `venue_booking_v4_fixture-backend-1`
- `venue_booking_v4_fixture-mysql-1`
- `ops_template-backend-1`
- `ops_template-frontend-1`
- `ops_template-mysql-1`
- `ski-resort-frontend-1`
- `ski-resort-backend-1`
- `ski-resort-mysql-1`

Named experiment volumes removed:

- `community_fresh_grocery_v4_mysql_data`
- `community_fresh_grocery_v4_uploads`
- `pet_boarding_care_center_mysql_data`
- `pet_boarding_care_center_uploads`
- `venue_booking_v4_fixture_mysql_data`
- `venue_booking_v4_fixture_uploads`
- `ops_template_mysql_data`
- `ops_template_uploads`

Rebuildable experiment images removed:

- `canonical_v15_check-backend:latest`
- `canonical_v15_check-frontend:latest`
- `community_fresh_grocery_v4-frontend:latest`
- `community_fresh_grocery_v4-backend:latest`
- `pet_boarding_care_center-backend:latest`
- `pet_boarding_care_center-frontend:latest`
- `venue_booking_v4_fixture-frontend:latest`
- `venue_booking_v4_fixture-backend:latest`
- `ops_template-backend:latest`
- `ops_template-frontend:latest`
- `ski_resort_operations_v3-frontend:latest`
- `ski_resort_operations_v3-backend:latest`
- `ski_resort_operations_v2-frontend:latest`
- `ski_resort_operations_v2-backend:latest`
- `ski_resort_ops-frontend:latest`
- `ski_resort_ops-backend:latest`

## Preserved

- `/Users/liuchenghan/Desktop/canonical-business-template`
- `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1`
- `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1`
- Current pet-clinic dependencies and build outputs.
- Active canonical Docker runtime:
  - `canonical_business_template-frontend-1`
  - `canonical_business_template-backend-1`
  - `canonical_business_template-mysql-1`
- Active canonical Docker volumes:
  - `canonical_business_template_mysql_data`
  - `canonical_business_template_uploads`
- Active or ambiguous noncanonical running containers:
  - `wine_shop_mysql`
  - `food_retail_frontend`
  - `food_retail_redis`
  - `pet_system_backend`

## Unknown Or Active Candidates Left Untouched

The following were not deleted because they are active references, current benchmark targets, user/private material, or insufficiently proven disposable:

- `/Users/liuchenghan/Desktop/Desktop_local_backup`
- `/Users/liuchenghan/Desktop/comprehensive-operations-template`
- `/Users/liuchenghan/Desktop/venue-booking-workflow-v4-fixture`
- `/Users/liuchenghan/Desktop/community-fresh-grocery-canonical-v4`
- `/Users/liuchenghan/Desktop/lab-equipment-management-canonical-v2`
- `/Users/liuchenghan/Desktop/mountain-resort-canonical-v3`
- `/Users/liuchenghan/Desktop/pet-boarding-care-center`
- Other unrelated Desktop projects and running services not clearly classified as disposable.

## Verification

- Confirmed `/Users/liuchenghan/Desktop/canonical-business-template` exists after cleanup.
- Confirmed `/Users/liuchenghan/Desktop/pet-clinic-canonical-materialization-v1` exists after cleanup.
- Confirmed `/Users/liuchenghan/Desktop/canonical-business-template/requirement-workflow/runs/pet-clinic-materialization-v1` exists after cleanup.
- Confirmed all 13 targeted superseded pet-clinic archive directories were removed.
- Confirmed active canonical Docker containers remain running, with backend and MySQL healthy.

## Final Required Confirmation

One-Time Cleanup Only = YES

Cleanup Automation Added = NO

Canonical Framework Preserved = YES

Current Pet Clinic Benchmark Preserved = YES

Canonical Workflow Evidence Preserved = YES

Unknown Candidates Deleted = 0

Disk Space Recovered = approximately 1Gi observed at filesystem level; approximately 3.75Gi classified filesystem snapshots removed plus targeted Docker experiment resources
