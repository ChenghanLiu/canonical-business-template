# Canonical Demo Media Seeding V1

Demo media is packaged as real local files and imported through the same `MediaAsset` storage path used by admin uploads.

Runtime flow:

`demo-assets/*` -> `config/demo-media.yaml` -> `DemoMediaSeeder` -> `UploadService` -> `/app/uploads` -> `media_assets` -> `/api/public/media` -> frontend media components.

## Directories

- `demo-assets/` stores real downloaded reference assets packaged with the project.
- `frontend/public/auth/login-hero.jpg` is a local copy of a packaged real reference asset used only when UI DNA selects the generic `SPLIT_MEDIA` auth archetype.
- `config/demo-media.yaml` records bindings, stable entity keys, local file paths, source URLs, acquisition notes, and license notes.
- `requirement-workflow/tools/demo_media_scan.py` validates local files, provenance, hotlink absence, coverage, and synthetic count.

## Stable Binding

The manifest uses `entityType`, `entityKey`, and `lookupName` instead of numeric database IDs. The runtime resolver maps current seeded owners by stable names:

- `RESOURCE` -> catalog resource `name`
- `BANNER` -> banner `title`
- `ANNOUNCEMENT` -> announcement `title`
- `USER` -> username

This avoids relying on auto-increment IDs while keeping customer-facing schemas unchanged.

## Idempotency

Fresh volumes import missing demo media. Restarts skip already-bound singular slots such as `RESOURCE/COVER`, `BANNER/IMAGE`, and `ANNOUNCEMENT/COVER`, so an admin cover replacement is not overwritten by the next startup. Non-singular slots skip existing seeded markers or matching original filenames.

## Provenance

Every accepted asset must include:

- `provider`
- `sourceUrl`
- `acquisitionMethod`
- `licenseNote`
- `acquiredAt`
- `productionStatus`

The current manifest uses downloaded Wikimedia Commons assets stored locally. Runtime rendering does not require internet access and does not hotlink remote images.

Generated/Synthetic Demo Images: 0

## Validation

Run:

```sh
python3 requirement-workflow/tools/demo_media_scan.py --manifest config/demo-media.yaml --root .
```

The scanner must report `Status: PASS` before customer regression.
