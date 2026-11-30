# Media Completeness Advisory

Factory's final report includes **Media Advisory: CLEAR / FINDINGS / NOT VERIFIED**
and an optional `mediaAdvisory` result object. This is always non-blocking: no
acceptance/repair/delivery decision reads it. It cannot certify media completeness,
photographic authenticity, visual quality or requirement fulfillment.

`factory/reporting.py` invokes `factory/media_advisory.py` after the existing
lifecycle decisions and cleanup. A separate read-only Python worker has a 3-second
outer timeout and a 2-second scan deadline. Exceptions, malformed evidence, budget
exhaustion and persistence errors become NOT VERIFIED. First failure, final blocker,
execution/functional/architecture/security status and repair budget remain unchanged.
No runtime, browser, Provider, download or repair is launched.

## Scope

- One customer `frontend` traversal, including custom frontend asset directories.
- PNG/JPEG/WebP/SVG/GIF presence; raster candidates, likely filename-based icons
  and other vectors are distinguished. File presence is not image decoding proof.
- Static template `src`/image `href`/`poster`, CSS `url(...)`, simple JS/TS asset
  imports, relative paths, conventional `@/` and `/src/` paths, and public URLs.
- Dynamic bindings, srcset, runtime uploads, custom aliases and data-driven paths
  remain uncertain. No complete Vue/JS/CSS parser or page classifier is added.
- Known UI-reference directories are excluded. Existing frozen reference manifests
  also identify byte-identical copies by SHA-256; these are not product media.
- Existing `screenshot-map.json` page/module mappings yield neutral observations;
  no-image admin pages or CSS illustrations are not automatically missing media.
- Current owned browser summaries may provide existing diagnostics for failed
  image HTTP requests or explicit image-loading observations. Stale, missing or
  image-unaware browser evidence leaves runtime NOT VERIFIED, without another test.

## Result Semantics

`media-advisory.json` retains file counts, classifications, static references,
missing references, reference-copy observations, runtime failures, mapped page
observations, limitations and evidence paths. The final report shows bounded
finding previews and links to this complete advisory record.

CLEAR means no finding among checks actually performed, not complete application
media coverage. Runtime can still be NOT VERIFIED. FINDINGS requires concrete
missing local references, observed image failures or known screenshot substitution.
With only ungrounded/dynamic media expectations, status is NOT VERIFIED. No media
quality percentage or inferred photographic requirement is produced.

Unreferenced counts describe supported static syntax, never guaranteed unused
assets; dynamic paths or skipped links make that count unknown. SVG icons do not
count as photographs. Screenshot design intent alone never creates a requirement.

## Bounds and Preservation

Symlinks/special files and dependency/build/evidence/history directories are skipped.
Reads use the existing confined no-symlink helper. Limits: 4000 directory entries,
512 KiB per text file, 8 MiB text total, 8 MiB per runtime summary, 256 KiB reference
metadata, 32 MiB bounded reference-byte comparisons and 1 MiB worker JSON output.
Output is only in the current run, never in customer source. Advisory errors cannot
mask an already failed workflow or consume customer repair rounds.

This feature observes omissions; it does not acquire media or automatically solve
them. Existing Media Slot Completion remains a separate explicitly authorized tool.
