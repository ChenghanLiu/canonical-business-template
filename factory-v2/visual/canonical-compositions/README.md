# Runnable Canonical Composition Fixtures

These fixtures exercise the actual seven components under
`starter/frontend/src/compositions/`. They do not implement a customer app,
authenticate a user, claim backend behavior, or call a provider. Example records
and local event handlers live here, not in production compositions or demo seeds.

Run from `factory-v2`:

```sh
node tools/render_canonical_compositions.mjs validation/runnable-compositions-v1/render
node tools/render_canonical_compositions.mjs validation/composition-preview --serve
```

The second command prints a loopback preview URL and stays running until stopped.
Use `?page=ProductEntry`, `ProductLanding`, `MediaBrowse`, `ActiveWorkspace`,
`TwoPaneWorkspace`, `OperationalDashboard`, or `ManagementSurface` to inspect
independently. `&state=empty`, `loading`, or `error` exercises supported states.
The grouped shell menu also selects fixtures. This query switch is test hosting,
not a customer routing mechanism or DSL.

The host serves the unchanged localized `product-references/public/assets/fieldwork.jpg`
with its existing CC BY 4.0 / Julian Herzog provenance. It is a representative real
street/charging scene, not a claim about any example collection, project or site.
No lab images, remote hotlinks, new downloads or AI-generated imagery are used.

Render receipts include source traits, computed geometry, console/network evidence,
desktop/mobile screenshots, and local interaction checks. Canonical-reference
screenshots render extracted root **template** source with fixture-only bindings;
they are structural comparisons, not V1 runtime or business acceptance evidence.
There is no pixel matching, aesthetic score, Visual Critic, or extra agent.
