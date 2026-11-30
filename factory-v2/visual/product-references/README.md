# Product References

Six read-only visual examples. Start with the matching desktop PNG and short
annotation in `manifest.json`, then inspect its Vue source and `fixture.css`.
Adapt composition, not the sample product, data, permissions, actions or text.
These examples have no backend, authentication, old APIs or UI-DNA machinery.

Golden ProductHero/OperationalHero/ContextHero, PageHeader, SectionHeader and
StatusBadge provide structure; Element Plus supplies controls; canonical tokens
provide color/type. `App.vue` is only a local fixture host, not a runtime DSL.
Interactions update fixture-local selections/forms; they claim no business acceptance.

Discovery uses stable resource IDs and frontend-only `entity-media.ts` associations.
Two fixture places intentionally reuse the attributed local photo as representative
imagery; the document demonstrates a no-image fallback. EntityImage keeps a stable crop
and graceful missing/broken fallback. Containers carry `data-entity-id`; repeated
`inspect-resource` action hooks are located inside the selected container, not globally
unique. These fixture IDs/text/paths are not customer data to copy. Adapt only the pattern.
Current work stays dominant over personal history; management keeps compact tables.

ProductHero accepts optional `identity` and `tone="light|dark|media"`. Existing
props, slots and events are unchanged. Tone pairs actual surface, text and CTA
colors inside the component; do not paint a competing background with external
selectors. With local media, the default is media tone; without media, light.
Stats are optional: use meaningful existing context or omit them. The media
region remains exposed; on mobile, identity/task comes before the 180px image.

`assets/provenance.json` describes the single explicitly selected real photograph,
including original/source-page URL, creator, license, acquisition method and hash.
It is validation/reference media, not a photograph of a customer's seeded entity.
No AI images, remote hotlinks or bundled domain behavior.
Do not copy this validation photograph into customer pages unless it is independently
supplied as suitable customer media; adapt the relationship, not the scene or sample text.

Render/verify without inference (owned local Vite + Chromium, closed afterward):

```sh
cd factory-v2
node tools/render_product_references.mjs validation/product-references
```

The checked-in screenshots are teaching material, not aesthetic scores. Regenerate
them explicitly after approved reference/component changes. Provider-free tests
render new evidence into temporary validation directories, not historical runs.
