# Factory V2 Skeleton Report

Scope: architecture and a minimal executable skeleton only. No connected provider,
customer generation, V1 acceptance/repair, or subsequent benchmark was started.

## Architecture And Starter

1. **V2 root:** `/Users/liuchenghan/Developer/canonical-business-template-blackbox/factory-v2`.

2. **Execution flow:** read requirements; copy starter into a new run; call Planner;
   validate/write plan; call Builder for code and tests together; discover tests and
   check coverage; build; start one owned runtime; reset baseline; API then browser
   smoke; optionally fix/rebuild/reset/rerun failed tests up to twice; final complete
   smoke; clean up owned runtime; write result. Exceptions fail visibly.

3. **V1 files modified:** none by this task. The repository already had extensive
   unrelated edits; they were neither reverted nor incorporated into a V2 refactor.
   The before/after guard covers 871 existing source/config/documentation files.
   `validation/v1-preservation.json` reports zero changes. Build/dependency/run and
   historical baseline directories are explicitly outside that hashing scope.

4. **Starter source:** current root `backend/`, `frontend/`, `UI_SYSTEM.md`,
   `UI_DNA.md`, and the existing Compose/Docker arrangement. The one-time extraction
   tool selected 43 assets; `STARTER_ORIGIN.json` records their source and initial
   extracted hashes. V2 adaptations were then made only to the isolated copies.

5. **Backend retained:** Spring Boot/Maven/Java 21 target, JWT, BCrypt, DB-backed
   roles/permissions, CORS, JPA identity models/repositories, validation, error/API
   response handling, user pagination/search, MySQL/Flyway and Docker integration.
   Package `com.example.ops` remains a generic inherited namespace.

6. **Frontend retained:** Vue/Vite, Element Plus/icons, Pinia, Router, Axios, auth,
   header/navigation shell, reusable tables/forms/dialogs/states/cards, Chart.js,
   responsive styles, en/zh localization plumbing and nginx packaging.

7. **Concrete Golden UI retained:** `src/components/ui/` includes DataTable,
   PaginationBar, FormSection, DrawerForm, ConfirmDialog, LoadingState, EmptyState,
   ErrorState, MetricCard, StatCard, PageHeader, DetailSection, MegaMenu, MenuTrigger,
   MobileMenu, WorkflowTimeline and others. `DashboardChart.vue`, `styles.css` and
   `config/uiDna.ts` are actual implementation. UI tokens/palettes are applied, not
   merely mentioned in a prompt. Origin UI documents remain reference material.

8. **Coupling removed/parameterized:** catalog/resource/category/reservation/order,
   wallet/forum/content business models, services, controllers, migrations, seeds,
   pages, routes and navigation are absent. Module toggles/capability routing and
   domain-specific UI archetype selection were removed. Name, locale, palette and
   currency are frontend build parameters; status badges take explicit label/tone.

9. **Intentional shared residue:** generic ADMIN/USER identity, login/account/user
   directory, local demo credentials, inherited package/storage-key names, cosmetic
   palette names, optional legacy CSS utility selectors and historical UI reference
   prose. These do not instantiate business entities or require a domain layout.
   There is no charging-station-specific production rule or model.

## Contracts And Tests

10. **Planner contract:** `schemas/plan.schema.json` plus the small stdlib validator
    in `factory/plan.py`. Only project/roles/entities/modules/requirements, with
    IDs, text and read/mutation intent. No implementation-coordinate fields.

11. **Example plan:** `tests/fixtures/plan.json` is an identity/account/user-directory
    example; the separate controlled HTTP fixture uses one neutral counter module.

12. **Requirement IDs:** unique stable `REQ-*` strings on requirements, with an
    explicit required boolean. Test titles declare whitespace-separated `@REQ-*`.

13. **Coverage:** Playwright discovers actual API/browser tests. Every required ID
    must appear, no unknown IDs or duplicate titles are accepted, and each visible
    module needs `@module-ID` plus `@ui-read` or `@ui-mutation` in a browser test.
    Both suites are required. This checks declarations, not semantic correctness.

14. **Builder input:** original requirements, parsed plan, writable copied starter,
    and a builder evidence directory (`factory/agents.py`, `CONTRACTS.md`).

15. **Builder output:** domain source/migrations/seeds/pages/routes/API wiring,
    stable hooks, reset baseline and ordinary implementation-aware smoke tests.

16. **Code/test co-design:** Builder writes assertions and coordinates during
    implementation. The runner does not ask another agent to map the result later.

17. **Post-generation BindingAuthor equivalent:** NO.

18. **API smoke:** ordinary `playwright/test` request tests in `*.api.spec.mjs`,
    executed by `PlaywrightSmoke`. The helper records request, status, concise
    response/error and redacts secret-like JSON fields. Result rows retain title,
    requirement IDs, execution status, errors and attachments. API tests do not
    launch a browser merely to send HTTP requests.

19. **Browser smoke:** ordinary Playwright `*.browser.spec.mjs` tests. The browser
    support fixture observes console/page errors and failed requests/responses.
    Tests perform actual page interactions and assert real HTTP/UI results.
    No custom route/navigation/login manifest interpreter exists.

20. **Failure evidence:** assertion messages, current URL, PNG screenshot, console
    errors, failed network requests, HTTP error responses, Playwright JSON and
    retain-on-failure trace. Controlled API/browser assertion failures were actually
    executed, and tests verified the attachments including PNG/ZIP signatures.

21. **Stable hooks:** Builder chooses `data-testid` values with the implementation.
    The starter includes login/account/navigation hooks. A real rendered login
    check caught and corrected the initial wrapper-vs-input locator assumption:
    Element Plus forwards the ID to the native input. No Planner selector fields.

22. **Demo data:** deterministic generic admin/user accounts are seeded initially.
    Builder owns meaningful domain records, relationships and states; no universal
    domain seed schema is imposed. Packaged password hashes are tested against the
    documented local passwords.

23. **Reset:** customer-local `smoke/reset.sql`, executed explicitly against the
    owned Compose MySQL service. It deletes/reinserts known identity rows in a
    transaction; Builder extends it for its domain. No public reset endpoint and
    no reset script in backend/frontend image contexts. Sequences need not restart;
    tests use actual returned IDs for newly created records.

24. **Runtime recreation per individual test:** NO. Browser context isolation does
    not recreate the application or database.

25. **Normal lifecycle:** one owned local Compose project starts once for the
    complete suite, using ephemeral loopback ports. Reset before initial/final
    batches, not individual reads. Repairs rebuild in that same project. Cleanup
    uses the last validated local Compose configuration and removes only that
    project's containers/volume; no global prune.

26. **Fixer boundary:** source, plan, requirements and failing test summaries with
    log/attachment paths in; source edits out. Input is saved as ordinary
    `repair-N/failures.json`. No classification/repair authority mechanism exists.

27. **Repair budget:** maximum two invocations, enforced now; real Fixer provider
    remains disconnected. Budget counting occurs when an attempt starts.

28. **Targeted rerun:** rebuild Maven/frontend and Compose, reset baseline, then
    rerun previously failed titles. No dependency graph or selective proof reuse.

29. **Final full smoke:** before PASS, reset and execute all discovered API/browser
    tests. Skipped/missing/duplicate/unexecuted results, unexpected selected tests,
    test-process failure or cleanup failure prevent PASS. A new final-suite failure
    ends this skeleton run as FAIL rather than restarting its repair loop.

30. **Result contract:** `schemas/result.schema.json`: PASS/FAIL, duration, provider
    receipt list, build, API/browser summaries, repair count, runtime start count,
    output and timing; optional coverage/error/cleanupError. No evidence graph.

31. **Timings:** plannerSeconds, builderSeconds, buildSeconds,
    runtimeStartupSeconds, apiSmokeSeconds, browserSmokeSeconds, repairSeconds,
    finalSmokeSeconds, totalSeconds. Final time overlaps API/browser totals;
    build includes dependencies. Logs include each command's wall-clock duration.

## Reuse And Verification

32. **As-is reusable V1 leaf:** `ApiResponse.java`, copied without shared V1 imports.
    No orchestrator/provider/generation module was imported wholesale.

33. **Adapted/copied components:** the audited B-category starter infrastructure,
    identity subset, generic UI components/CSS/palettes/chart, auth/router/API
    plumbing, dependency configuration, migrations and container pattern. Some
    component bytes remain unchanged; they are isolated copied starter code, not
    a new shared V1 framework dependency. Process/runtime/Playwright orchestration
    is deliberately small local code using stdlib, Compose and Playwright.

34. **Not carried forward:** artifact/state/proof graphs, bindings/adapters, semantic
    compiler/evidence authority, per-obligation runtime, failure ownership taxonomy,
    repair authority, resume/historical compatibility/reuse and delivery proof.

35. **V1 machinery imports:** NO. Production orchestration comprises six small
    modules plus a package marker (472 lines across the six modules at review).

36. **Verification:** 24 provider-free Python tests pass, including actual controlled
    HTTP/Playwright execution and failure evidence. Offline Maven test/package
    passes with three H2/MockMvc/password-seed tests. Vue typecheck/Vite build,
    desktop/mobile static login rendering, Compose configuration and git whitespace
    checks pass. See `validation/checks/summary.json` and its command receipts.
    No V1 full gate was run. Maven used local Java 25.0.2 targeting release 21;
    cached Node 24.19.0/Playwright dependencies were used. No dependency upgrade.

37. **Real provider calls:** 0. Provider usage fields remain empty for fixtures.

38. **Real customer generations:** 0. Fixture Planner/Builder implementations only
    exercise the skeleton against a controlled neutral HTTP server.

39. **Docker/customer runtime executions:** 0 Docker starts/builds/customer runs.
    `docker compose config` only validates configuration. Temporary Python HTTP
    servers, Playwright browsers, Spring H2 test contexts and a static login server
    ran for tests and were closed. Maven/Vite produced only V2-local build outputs.

40. **Existing customer applications modified:** NO.

41. **Historical evidence modified:** NO. Tests/logs were written only under the
    new `factory-v2/` tree; no prior customer/benchmark was resumed or rewritten.

42. **V1 operational behavior changed:** NO task changes. The source preservation
    guard passes; no claim is made that V1 regressions were rerun.

43. **Files added:** all new source/config/docs/tests are inside `factory-v2/`.
    `validation/checks/source-files.json` is the exact generated inventory, excluding
    node_modules/build outputs/validation logs. Groups: seven Python package files,
    two schemas, extraction/preservation/check tools, docs/origin manifest, neutral
    backend/frontend/Compose/reset starter, and deterministic tests/fixtures.

44. **Files modified outside V2:** none by this task. Root node_modules was copied
    into V2 using a local filesystem clone, not installed into or linked for writes
    back into V1. Maven used the existing cache offline.

## Limits And Authorization Boundary

45. **Known limitations:** Docker/MySQL/Flyway runtime integration and real starter
    identity browser-to-backend tests remain unexecuted. Controlled HTTP fixtures
    and static login screenshots do not substitute for that test. Coverage tags
    cannot prove business meaning; code/tests are trusted local code. English-first
    generic pages need Builder localization. No production credential/security
    hardening is claimed. Vite reports a large bundle warning; no premature
    optimization was attempted. Local Java 25 prints future JVM compatibility
    warnings while Java-21-targeted compilation/tests pass.

46. **Intentionally absent:** real agent provider wiring, advanced asset acquisition,
    UI Finisher, production deployment/delivery packaging, automatic build-error
    repair, semantic proof, crash resume/history compatibility, and V1 stages.
    Asset localization is only an interface. Build/start/tooling errors fail visibly.

47. **Ready for the next separately authorized task:** YES, as a tested skeleton
    with explicit limits. Connecting real Planner/Builder providers and running the
    first controlled V2 customer generation still require separate authorization.
    This task stops here; no such integration or generation is started.

## Architectural Self-Check

`validation/checks/architecture-search.json` records the requested concept search
over production Python. Its only match is the runner docstring explicitly saying
that durable files are not a workflow state engine. Unit tests also inspect source
imports/names and verify that business-domain entities/pages were not extracted.

Manual review: control flow is a function, exception handling and a two-round loop.
`ComposeRuntime.started` only tracks resource cleanup; it is not persisted workflow
state. The copied Compose JSON is the owned resource configuration for safe cleanup,
not a binding or artifact registry. `WorkflowTimeline.vue` is a presentation
primitive, not orchestration. Requirement tags select ordinary tests, not proof
nodes. There is no post-generation AI test mapping, historical reuse, ownership
inference or dependency-aware revalidation. No prohibited mechanism was found.
