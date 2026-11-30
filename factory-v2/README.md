# Factory V2

Existing-source Screenshot-Guided maintenance is optional/default-off: `--screenshot-guided-ui --ui-references
/path/to/images` adds one native image-aware frontend adaptation after FINAL
Functional PASS, with independent regression before promotion. It cannot be combined
with `--finish-product`. See [SCREENSHOT_GUIDED_UI.md](SCREENSHOT_GUIDED_UI.md).

Provider-free Media Slot Completion is a separate, explicit post-PASS command, disabled
by default. It fills shipped Hero/entity slots in an isolated copy without another
Builder/Fixer/Finisher call. See [MEDIA_SLOT_COMPLETION.md](MEDIA_SLOT_COMPLETION.md).

Product Finisher foundation is optional: `--finish-product` adds one frontend-only
presentation pass after FINAL FUNCTIONAL PASS. Normal execution remains unchanged.
See [PRODUCT_FINISHER.md](PRODUCT_FINISHER.md) for freeze boundaries, Golden Heroes,
screenshots, bounded real-media search/acquisition and the provider-free checks.

A small demo-application factory: copy working Spring Boot/Vue infrastructure,
assign source-order checklist IDs, ask a Builder to implement the original
requirements and write normal tests,
then build and exercise the result. A human reviews the demo before delivery.

Builder and Fixer can use the installed Codex CLI through a thin V2-only
provider. Real execution is opt-in (`--provider codex`). Without that flag the
disconnected agents still fail explicitly without calling any provider.

## Visual-First Builder

Use `--ui-references /path/to/images` with `--provider codex` for initial generation.
Requirements and every validated reference image enter the SAME Builder call through
native Codex image input. Requirements govern functionality; screenshots govern design.
Use `--codex-transport https` to select the existing run-local HTTPS transport.

Starter is a buildable engineering foundation, not a product design template.
UI DNA, DIRECTORY/DISCOVERY selection, canonical compositions and mandatory navigation
shells are retired. Vue/Vite/TypeScript, Router guards, API/session plumbing,
Element Plus, Docker and ordinary API/browser tests remain.
Builder reproduces/adapts reference pages and extends their language to uncovered pages,
writing a concise `frontend/screenshot-map.json` tied to source/browser test titles.
One coherent navigation system per role; no duplicate shells or parallel page trees.

`--ui-references` alone never schedules a second visual provider invocation.
`--screenshot-guided-ui` now requires `--existing-source` and is separate maintenance.
Reference-guided generation cannot also run Product Finisher. Plain generation without
references remains available without legacy profile selection.
Real visual quality remains unproven until a separately authorized benchmark.

## Run Factory V2

The functional floor separately checks literal operation pairs, real API endpoint
execution, required UI action hooks, and Builder-declared workflow/role checks.
Spring exports its actual mappings privately once per build; all tests reuse the same
owned runtime. Exact missing sets are normal input to the existing two-round Fixer.
See `CONTRACTS.md` for helper calls, the conservative Chinese lexicon, scope fallback
and limitations. PASS is still a demo-quality floor plus human review, not proof of
semantic completeness or production security. No fresh customer run is implied by
provider-free fixture verification.

No orchestration prompt or open Codex conversation is needed. Use the existing
module CLI with a requirements file and a fresh output directory:

```sh
cd /Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2
python3.11 -B -m factory.runner /path/to/requirements.md --provider codex --output runs/my-first-demo
```

Optional human model override (no fallback or escalation):

```sh
CODEX_MODEL=gpt-6.1-sol python3.11 -B -m factory.runner /path/to/requirements.md --provider codex --output runs/my-explicit-model-demo
```

The default is `gpt-6.1-sol` for Builder, Fixer and the opt-in Product Finisher. `CODEX_MODEL` can
explicitly select another model for all enabled roles; there is no model blacklist. Models must
be available to the installed, authenticated `codex` CLI. These are real pipeline
commands that consume provider usage; do not run them merely to check installation.
The provider prefers usable `codex` on PATH, then on macOS tries
`/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`, then the legacy
`/Applications/ChatGPT.app/Contents/Resources/codex` location. It never changes PATH
or loads interactive shell initialization; no manual PATH export is needed for
the bundled app. An explicitly configured executable remains
authoritative. A missing Codex executable fails CLI preflight without an attempt.
CLI startup errors appear in the terminal reason and sanitized attempt receipts.

Use Python **3.11 or newer** explicitly. On the validated machine, `python3.11`
resolves to `/opt/homebrew/bin/python3.11` (3.11.14); bare `python3` resolves to an
unsupported Python 3.6.8 and is rejected before agent imports. Node 24+, Maven
3.9+, a Java 21-compatible JDK, Docker Compose with a running daemon, saved Codex
login, and installed Playwright Chromium are required for a real run.

Before Builder, the runner checks mandatory local executable presence and runs
bounded `docker info` and `docker compose version` checks (10 seconds each).
It also verifies the Factory-owned starter Playwright 1.63.0 / Chromium 1243
installation and performs a bounded blank headless launch before any Provider.
An unavailable daemon fails with `Docker daemon unavailable`, before any model
invocation. These are small prerequisite checks, not a guarantee that every later
dependency download, build or browser launch will succeed.

Requirements and output paths can be absolute or relative to your current working
directory; quote paths containing spaces. `~` is expanded. The CLI validates the
requirements file and reports absolute paths. Choose a new output name every time:
existing directories are rejected without overwriting their evidence. The existing
runner copies the starter to `<output>/source`; requirements, checklist, logs and
`result.json` live in the same run directory. Output inside `starter/` is rejected
before writes. Normal runs never build or edit the original starter.

At completion the terminal shows PASS/FAIL, run and customer-source paths, result
path, duration, provider attempts/model/reported token totals and repair rounds.
Unavailable token usage is identified, not guessed. Detailed JSON stays in
`<output>/result.json`; errors include a concise reason and evidence location.
The runtime is cleaned up on completion, so the printed source path is the saved
application, not a promise of a still-running server.

Exit codes: **0** success, **1** pipeline/configuration failure, **2** invalid CLI
arguments/paths, **130** Ctrl-C. A single Ctrl-C in the pipeline records FAIL with
an interruption reason and runs the existing owned-runtime cleanup in `finally`.
Allow cleanup to finish. A forced kill or interruption during cleanup cannot
guarantee resource removal; cleanup errors remain visible. There is no resume or
recovery subsystem.

## Validate Existing Source

To validate an already generated workspace without another Builder invocation,
explicitly supply it and choose a NEW run directory:

```sh
python3.11 -B -m factory.runner /path/to/requirements.md --provider codex \
  --existing-source /path/to/customer-source --output runs/my-validation
```

This copies that source into `<output>/source`, excluding dependencies/build output,
then uses the normal dependency installation, test discovery/coverage, builds,
owned runtime, API/browser smoke, optional Fixer and final full smoke. The input
source is never built or repaired in place. Keep the new run outside the input
source and any historical evidence directory; source symlinks are rejected.

The original requirements are read again and the checklist is regenerated. No old
coverage, result, provider receipt or runtime is trusted or imported. Nothing is
searched automatically. Builder is not even constructed by this CLI mode.
`--provider codex` enables only the usual Fixer by default, at most two rounds for executed
customer smoke failures or concrete source errors described in `CONTRACTS.md`.
Tooling/environment failures and unexplained timeouts stop without Fixer. Without
that flag, validation runs without automated repair. Final complete
API/browser smoke is still mandatory for PASS. Choose matching source/requirements
explicitly; no compatibility inference or persisted workflow mechanism exists.

## Flow

`requirements.md -> deterministic checklist.json -> preflight -> starter copy -> Builder + smoke tests
-> coverage -> builds -> one owned runtime -> API smoke -> browser smoke
-> functional completeness -> optional Fixer/targeted reruns (at most two)
-> final full smoke + completeness -> cleanup
-> result.json`

The runner is a Python function with a bounded loop. Files in a fresh output
directory are logs/results, not workflow states. There is no persisted resume or
historical reuse. Existing output directories are rejected.

With `--existing-source`, an explicit source copy replaces only the starter/Builder
step. The validation/repair body is the same procedural code.

## Responsibilities

- **Checklist** identifies every numbered source item as `REQ-001`, `REQ-002`, etc.
  It is one flat list of IDs, source line numbers and original numbered items,
  not a model call or a semantic plan. All IDs need executable test declarations.
- **Builder** receives the original requirements, checklist, and a writable copy
  of `starter/`. It implements domain code, migrations, useful demo seeds, routes,
  navigation, and implementation-aware tests together. It preserves common
  infrastructure where possible. See `CONTRACTS.md`.
- **Runner** discovers real tests, checks declared coverage, builds, starts one
  runtime, executes tests and retains debugging evidence. Coverage is a safeguard,
  not proof that Builder's interpretation is correct.
- **Fixer** receives source, requirements, checklist and failing test summaries with
  artifact paths. It edits source; the runner rebuilds before rerunning failed
  tests. Missing test reports/tooling failures fail visibly instead of consuming
  an automated repair attempt. Final success requires the complete smoke suite.
- **Human** checks usefulness, interpretation, presentation and delivery suitability.

## Requirements Format

Number each functional requirement using `1. Text` or `1) Text`. Chinese text,
bold/italic, inline code, punctuation and the Chinese enumeration comma (U+3001)
are supported. Indented description lines stay with the item. Restarting numbering under roles
is fine; IDs follow whole-document order, without role translation or inference:

```text
Project title
User
1. Sign in and view account details.
2. Submit a request and see its saved status.
Administrator
1. Review submitted requests.
```

Titles, role names, continuation lines and scope notes stay in the original text
given to Builder. Every independently testable requirement must be numbered.
Numbered functional items require coverage; there is no inferred optional flag.
Headings/prose do not create IDs. Fenced examples and explicitly labeled scope or
implementation-notes sections remain original context, not checklist items. The
small reserved heading vocabulary (English/Chinese) is documented in `CONTRACTS.md`
and `factory/checklist.py`; arbitrary role headings are never interpreted.
Empty formatted items, malformed list markers, unclosed fences and documents with
no numbered functional work fail before inference. See `CONTRACTS.md` for exact
format limits. No normalization, schema migration, or semantic retry is involved.

## Starter

`starter/` is a selective extraction of this repository's existing root templates,
not a newly invented infrastructure stack. `STARTER_ORIGIN.json` records original
source paths/hashes and the initial extraction hashes. Subsequent adaptations are
described in `FINAL_REPORT.md`; the manifest is not a compatibility mechanism.

The current Starter retains identity login/account/user administration examples,
functional low-level controls, charts and safe media helpers. There is no installed
product shell, dashboard, composition catalog or visual variation selector.
`STARTER_ORIGIN.json` records historical extraction, not a regeneration command.
The old visual catalog under `visual/canonical-compositions/` is inert historical
reference material: no active Builder input, renderer or selection machinery uses it.

## Local Verification

Use Python 3.11+, Node 24+, Maven 3.9+ and a Java 21-compatible JDK. Python code
uses only the standard library. Install starter frontend dependencies and a
Playwright Chromium browser before running real browser fixtures. The dependency
installation may need network; the checks themselves do not call a provider.

The authoritative acceptance toolchain is `starter/frontend/node_modules`, pinned
by its package/lock files. Customer Playwright dependencies do not select the
acceptance runner. Smoke files are copied byte-for-byte into run-local `.runner`
directories with only the Factory dependency ancestry, including configuration
and helper imports. Smoke inputs must be self-contained under `frontend/smoke`;
do not add nested package manifests, dependency directories or symlinks there.
This is dependency isolation, not a sandbox for arbitrary hostile JavaScript.

Browser installation is an explicit infrastructure setup operation, not a
customer-run step. Only if the pinned dependencies/browsers are missing:

```sh
npm --prefix starter/frontend ci --no-audit --no-fund
cd starter/frontend
PLAYWRIGHT_SKIP_BROWSER_GC=1 node node_modules/playwright/cli.js install chromium
```

Run setup under your normal bounded installation policy; benchmark preflight
never executes it automatically. The standard persistent OS Playwright cache is
reused (macOS: `~/Library/Caches/ms-playwright`). An operator-specified absolute
`PLAYWRIGHT_BROWSERS_PATH` is supported; `0`/relative per-customer caches are not.
Readiness receipts preserve the actual package paths, browser revision, cache,
executable and bounded launch result. Browser infrastructure failures stop without
spending customer Fixer budget; ordinary page assertions keep bounded recovery.

From this directory:

```sh
python3.11 -B -m unittest discover -s tests -v
python3.11 -B tools/check_skeleton.py
```

`check_skeleton.py` uses cached Maven dependencies (`-o`), builds the extracted
frontend, checks static login rendering, and validates Compose configuration
without starting Docker. It is not a V1 gate. It writes `validation/` receipts.
Real HTTP/Playwright test fixtures retain both passing and intentional-failure
evidence there; their FAIL results are expected test data, not customer runs.

Omitting `--provider codex` retains the provider-free disconnected failure check
for development; it is not the normal operator command. CLI regression tests use
test-only substitutions, never a production fake-agent mode. See `PROVIDER.md`
for provider sandbox, receipt and test details.

The real runner requires Docker Compose and uses one isolated local
three-service project with ephemeral loopback ports. It does not run a shared
customer database or a runtime per test. SQL reset occurs once before each batch,
not each read-only test. Rebuilds after repairs are counted separately by receipts.

## Deliberate Limits

No V1 artifact dependency graph, BindingAuthor, binding freeze, acceptance adapters,
proof/ownership/repair authority, workflow state machine, historical compatibility,
resume planner or delivery proof chain is imported or recreated. Ordinary
Playwright tests are the executable coordinates; there is no navigation DSL.

No general Internet search engine, production deployment, sophisticated selection AI
or formal acceptance proof is implemented. The optional Product Finisher has bounded
Wikimedia Commons catalog search, selected-URL download/localization and real isolated
Playwright screenshot fallback, not a Media Agent or V1 asset proof system. Media is
optional and host-owned; see `PRODUCT_FINISHER.md` for bounds and `NO_MEDIA` behavior.
The functional Builder/Fixer
contracts and their unused AssetLocalizer protocol remain unchanged.
Generated code and tests are trusted local code, not sandboxed adversarial input.
The starter's local demo credentials are not production credentials.

Fixer handles executed smoke assertions, source-located compiler errors, and an
exited backend with Hibernate schema-validation evidence and healthy MySQL.
These all share the same two-round limit. Other build/start/tooling failures stop
visibly; a timeout alone never triggers Fixer. Readiness receipts retain probes,
container states and logs before cleanup. No timeout was extended.
A new failure in the final full suite also fails the run; this
skeleton does not restart the repair loop after that final check.

After a successful targeted confirmation, normal repair runs the remaining smoke
tests in that batch so a different failure can use the next round. Every invocation
receives current evidence. No human continuation is needed between the two rounds;
the last full smoke is still a separate terminal regression check, not more repair.
