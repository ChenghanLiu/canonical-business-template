# Selector audit and bounded design

Recorded before production changes for this task.

Current flow: frozen plan IDs -> generated bindings.cjs callbacks ->
adapter_runtime.freeze_bindings inspect/validate -> adapter_runner.cjs target ->
real Playwright -> unchanged native Stage 4 evidence validation. Authoring guidance
is ACCEPTANCE_BINDINGS.md. The generation prompt currently carries the whole frozen
plan but no shared selector identity. locate has five independent strategies
(text, label, role/name, testId, CSS), target permits explicit fallback lists and
an independent control witness. Generated bindings own all three choices. Host
owns sessions, browser, evidence and lifecycle. Keep that architecture.

Assign a deterministic compact root to each positive typed BROWSER ACTION after
plan freeze, before generation. API-only, pure VISUAL, PROPERTY/aggregate and
negative absence observations retain existing observation mechanics. Do not infer
applicability by language or business verbs. Roots use frozen obligation identity;
collisions are resolved in sorted identity order. No plan or denominator mutation.

The generation prompt manifest carries the root contract. Generation materializes
the primary action hook and publishes a small acceptance-hooks.json implementation
declaration for supporting named fields/actions/observables and page/actor context.
Supporting names are customer implementation keys, not invented selector IDs:
the host derives their IDs by one prescribed UTF-8 encoding. This small declaration
is needed because frozen WHAT-to-prove obligations intentionally do not enumerate
customer form fields, routes or component structure. It has no executable steps.
Repeated rows use runtime business-key composition, never indices.

Binding freeze imports/validates this declaration into existing frozen manifests;
there is no second browser engine or selector interpreter. The same SDK returns
hook selectors to generated callbacks. Wrong or undeclared binding hooks block as
ACCEPTANCE_BINDING; a declared missing/duplicate/noninteractive hook is CUSTOMER;
a host locator disagreeing with independent exact DOM identity is FRAMEWORK.
No fallback from a required hook to text or CSS. Supporting context navigation,
login and assertions remain ordinary generated callbacks. Host witnesses inspect
the actual served page, not generated synthetic selector-discovery HTML.

Legacy frozen manifests retain their existing semantics. New hook-aware manifests
bind the plan hash, hook contract and declarations; repairs reuse frozen metadata.
Stage 2 repair, Stage 3, Stage 5, Stage 6 budget and Stage 7 semantics remain intact.
Tests use isolated generated-style fixtures, real HTTP and the existing host
Playwright runtime. No historical source or campaign will be changed or executed.
