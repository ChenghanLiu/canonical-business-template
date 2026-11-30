# Existing-Source Screenshot-Guided Maintenance

Explicit existing-source-only, default-off, post-FINAL-Functional-PASS maintenance.
Fresh generation uses --ui-references directly in the initial Visual-First Builder. Builder/Fixer
and their two-round functional repair budget are unchanged. One image-aware call
uses the existing configured provider's `finisher` role/model/1800-second timeout;
no new role, automatic retry, visual repair or Product Finisher invocation.

## CLI

```sh
cd /Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2
python3.11 -B -m factory.runner /path/to/requirements.md --provider codex \
  --existing-source /path/to/customer-source \
  --output runs/fresh-screenshot-demo --screenshot-guided-ui \
  --ui-references /path/to/ui-references
```

The required `--existing-source /path/to/customer-source` copies
that source into a fresh run and genuinely revalidates it before adaptation. Neither
example was executed for this foundation task. Quote paths containing spaces.
Both screenshot flags and existing-source are required; `--finish-product` is mutually exclusive.
No post-generation presentation call is added when disabled. Initial Builder reference
validation is independent of this maintenance opt-in.

## Inputs And Provider

A flat directory containing 1-12 PNG/JPEG/WebP files; 8 MiB per file, 32 MiB total,
16-8192 pixels per dimension and at most 16 million pixels. Existing host Playwright
decodes actual raster content, with bounded tool execution and no network. Files
are ordered by case-folded name then original name, hashed and copied to frozen
inputs. Symlinks, ancestor symlinks, traversal and nested directories are rejected.
Non-image regular files are ignored, not passed to the model.

The existing Codex boundary probes local `exec --help` and attaches each validated
copy using native repeated `--image` flags. Unsupported handoff blocks without a
text-only fallback. Provider-free subprocess tests verify flags/order/hashes, plus
the installed CLI's local `debug prompt-input` proves the image payload contains
the original bytes. Neither local probe performs inference. See the
[official CLI reference](https://developers.openai.com/codex/cli/reference).

Requirements, real API operations and business behavior take precedence over the
images. The prompt supports DIRECT_REPRODUCTION, GUIDED_ADAPTATION and
DESIGN_LANGUAGE_EXTENSION, including different existing role shells. It supplies
no UI DNA YAML, selected-profile prompt, random variant or fixed page geometry.
Protected API/session/router/config and functional inputs remain frozen. The neutral
UI engineering floor does not impose legacy shells, palettes or profile bindings.
Existing historical customer design files remain protected source, not new design rules.

## Isolation And Verification

The agent can write only an isolated frontend copy; backend, requirements, tests
and frozen inputs are outside its writable sandbox. Host fingerprints protect
API/stores/router/config, package/lock files, public media, source raster assets and media
binding/ownership files. Presentation pages/layouts/components/styles/utilities
may change. Reference screenshots cannot be promoted as application assets.

The agent writes a bounded `screenshot-map.json`: page/module, one of the three
modes, reference filenames, exact existing browser-test title and adaptations;
uncovered pages and unused references are explicitly listed. This is a reporting
map, not a route/selector/login/navigation DSL or visual classification engine.

The host creates a separate candidate, applies authorized presentation changes,
checks the existing UI Floor, installs frozen dependencies and runs the native
frontend build (vue-tsc + Vite). The baseline owned runtime is stopped before the
candidate starts. The candidate receives clean business state, unchanged endpoint
inventory and full existing API/browser/Functional Floor revalidation, including
the existing role/workflow checks. Only actual passing, executed browser cases
provide gallery images. Desktop viewport is 1440 x 900; full-page captures may
be taller. No mobile campaign or beauty score is added.

All source/input fingerprints are checked again after validation. Stop the owned
candidate runtime before a two-rename frontend promotion. Keep the prior accepted
frontend in stage evidence; ordinary promotion failures restore it. No failed
stage is promoted. Abrupt machine/power loss between filesystem operations is
not covered by a new crash-recovery system; cross-filesystem renames fail closed.

Stage results distinguish INVALID_REFERENCE_INPUT, IMAGE_HANDOFF_UNSUPPORTED,
PROVIDER_FAILURE, FRONTEND_BUILD_FAILED, BROWSER_REGRESSION_FAILED,
FUNCTIONAL_REGRESSION_FAILED, PRESERVATION_FAILED and ENVIRONMENT_BLOCKED.
Optional FAIL/BLOCKED means overall FAIL with `functionalStatus: PASS`; the original
functional source is retained when no promotion occurs. No customer Fixer is called
for this optional stage. Existing configured Product Finisher and standalone Media
Slot Completion remain unchanged/default-off. V1 reuses already-localized safe real
media; new acquisition remains an explicit separate host Media Slot Completion,
not automatic duplicate acquisition. AI images are prohibited.

## Evidence And Limits

`screenshot-guided-ui/` contains bounded input/decode hashes, source freeze,
provider receipts, mapping, changed files, native build/browser/Floor receipts,
rendered screenshots, `comparison.html` and `result.json`. The current native
capture limit is six passing-case images, not guaranteed coverage of every page.
Uncaptured mappings are labelled honestly. Browser titles associate evidence but
do not prove pixel similarity; real visual quality needs a separately authorized
customer benchmark and human review. Test mocks prove transaction boundaries,
HTTP/Playwright fixtures prove execution plumbing, neither claims customer quality.

```sh
python3.11 -B -m unittest discover -s tests -p test_screenshot_guided.py -v
python3.11 -B -m unittest discover -s tests -v
```

No real provider call, customer generation or benchmark is required for foundation
verification. Docker-backed MySQL integration remains the existing separate opt-in
gate; this provider-free task does not start it.
