# UI DNA V1 Acceptance

## Implementation Status

Runtime complete:

- Six palettes
- Four layout token dimensions
- Five homepage archetypes
- Six hero variants
- Maintained homepage section library
- Five active listing archetypes plus one reserved partial type
- Four detail archetypes
- Four dashboard archetypes
- Dashboard section map
- Four navigation variants
- Media intensity gates on homepage, catalog, detail, and dashboard
- Build-time preset selection with fallback
- `/ui-dna-showcase`
- `LOW_VISUAL_VARIATION` validation concept
- en-US and zh-CN shared copy
- Module toggle filtering for backed sections

Partial:

- `EDITORIAL_CARDS` is typed and documented, but not currently used by the catalog page.
- Screenshots use canonical seeded media placeholders where no customer media is present.

Documented only:

- None of the required palettes/presets/archetypes are documentation-only.

## Screenshot Evidence

Representative Docker-served screenshots are under:

- `reports/ui-dna/scientific/`
- `reports/ui-dna/industrial/`
- `reports/ui-dna/outdoor/`
- `reports/ui-dna/warm/`

Each folder contains:

- `homepage-1440.png`
- `catalog-1440.png`
- `detail-1440.png`
- `dashboard-1440.png`
- `homepage-1280.png`
- `catalog-390.png`

## Preset Differentiation

- `SCIENTIFIC_INSTITUTIONAL`: blue institutional split hero, quick actions, featured catalog, capability sections, announcement band, search-directory catalog.
- `INDUSTRIAL_SERVICE`: dark industrial canvas, service hero with accent rail, search discovery first, process/category/service sections, operational dashboard posture.
- `OUTDOOR_PREMIUM`: zh-CN run, outdoor ice palette, full-bleed media hero, high-media visual grid catalog, gallery-first detail.
- `WARM_MARKETPLACE`: warm canvas, search hero, visual marketplace catalog, relaxed radius and warm card rhythm.

Observed differences exceed palette changes: hero composition, section order, catalog structure, media prominence, density, radius/elevation, navigation treatment, and dashboard section posture differ.

## Auth And Media Layout Gates

- `MINIMAL` and `SPLIT_MEDIA` auth archetypes render without overflow at desktop and mobile widths.
- `SPLIT_MEDIA` uses local verified media or an explicitly supplied customer asset; no remote hotlinks or generated demo media are allowed by default.
- Catalog/listing cards use the UI DNA media-ratio token and remain centered/aligned in visual, search-directory, and dense-list archetypes.

## Regression Gates

Expected commands:

- `mvn test`
- `mvn package`
- `npm run build`
- Four preset builds with `VITE_UI_DNA_PRESET`
- One zh-CN preset build with `VITE_APP_LOCALE=zh-CN`
- Localization scan
- Docker health and browser smoke

## Customer Conversion Readiness

UI DNA V1 is intended to let future conversions choose a coherent visual product expression through configuration and maintained archetypes before adding customer-specific extensions. The expected future visual conversion percentage achievable through UI DNA alone is approximately 70-80% for standard CRUD/catalog/reservation/service/dashboard systems, assuming customer media and terminology are supplied.
