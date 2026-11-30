# Visual-First Builder

Requirements + reference images enter the same initial Builder call. Requirements
are functional authority; images are visual authority. No intermediate canonical UI,
profile selection, mandatory shell or automatic second frontend reconstruction.

```sh
CODEX_MODEL=gpt-6.1-sol python3.11 -B -m factory.runner /path/to/requirements.md \
  --provider codex --codex-transport https --ui-references /path/to/references \
  --output runs/fresh-visual-first-demo
```

Output must not exist. This is a real generation command, not a preflight example to
execute during framework verification. Plain generation without images remains valid.

## Inputs

The existing native image validation is reused: flat directory, 1-12 PNG/JPEG/WebP,
8 MiB each, 32 MiB total, decoded dimensions 16-8192, at most 16 million pixels.
Deterministic case-folded/name ordering, SHA-256, symlink/traversal rejection and
run-owned read-only reference copies. Every validated copy is passed as native
`--image` content, not merely a text path. Unsupported handoff fails without guessing.
Builder now shares the same handoff with the existing presentation role; Fixer is not
a new visual role. Model, authentication, transport, receipt, timeout and retry policies
are unchanged. One logical Builder invocation; existing transport retry limits apply.

## Mapping And Navigation

Builder writes bounded `frontend/screenshot-map.json` using the existing screenshot
mapping contract. Pages have page (including role), module, mode, referenceFiles,
browserTest and adaptations, plus uncoveredPages and unusedReferences accounting.
Modes: DIRECT_REPRODUCTION, GUIDED_ADAPTATION, DESIGN_LANGUAGE_EXTENSION.
The host validates real source paths, discovered browser titles and every image's
accounting; it does not infer roles, routes or visual quality from this map.
The map is rechecked after repair and before final acceptance.

Inspect all supplied images. Prioritize layout/navigation/media/proportions before
typography/spacing/table geometry/colors/icons. Adapt unsupported labels/features
to requirements, never fabricate functionality or embed screenshots as assets.
One navigation system per role, no duplicate shells/menus/page trees. Different
roles may have different layouts. Uncovered pages extend the same design language.

## Engineering And Acceptance

Starter remains a buildable Vue/Vite/TypeScript identity example with Router guards,
API/session plumbing, Element Plus, Docker, migrations and real smoke helpers.
Optional low-level controls, charts and media helpers are tools, not mandatory pages.
UI Floor now checks engineering/control structure, not product geometry or palettes.
Architecture, API/browser, Functional Floor, authorization and business-invariant
acceptance remain independent and unchanged. Functional Fixer retains two rounds
by default and must preserve screenshot-derived language while fixing behavior.
Failed generation leaves original Starter/customer/reference inputs unmodified;
run-local failed source and receipts are preserved, never reported as accepted.

## Maintenance And Retained Capabilities

`--existing-source` copies and revalidates without Builder. With references it requires
explicit `--screenshot-guided-ui`: isolated post-PASS maintenance with unchanged strict
provider receipt, freeze, validation and promotion/rollback boundaries.
It cannot run as part of initial Visual-First generation. Product Finisher remains
explicit/default-off for maintenance, cannot accompany reference-guided generation,
and has no required canonical visual instructions. Existing customer Hero components
are not overwritten when supplying optional helpers.

Safe Media Slot Completion remains explicit/provider-free and no longer requires a
visual profile. Historical composition slot names are recognized only for existing
customer media compatibility, not selected/installed by Builder. Provenance, upload
precedence, stable identities and no-AI-image rules remain.
The inert old visual catalog is retained as historical reference data, not an active
generation dependency. Test-only presentation CSS exercises low-level media/control
behavior; it is neither copied into Starter nor supplied to Builder.

Actual reference fidelity and customer quality require a separately authorized real
benchmark and human review. Provider-free tests do not prove either.
