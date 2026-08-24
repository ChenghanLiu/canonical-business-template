# Canonical Template vs Golden Master

The old Golden Master is template-first: understand a customer domain, adapt a validated baseline, and generate customer-specific workflows and code. It is flexible, but it asks the generation process to invent more.

The new canonical template is language-first: map customer requirements into a fixed business vocabulary, select modules from a full superset, relabel and configure the system, add small typed extensions only where needed, then disable or optionally prune unused modules.

Advantages of the canonical approach:

- Faster demo/showcase generation.
- More predictable backend architecture and permissions.
- Reusable workflow and media behavior.
- Less AI invention for common business modules.
- More consistent QA and validator coverage.

Tradeoffs:

- Some customer concepts must adapt to canonical semantics.
- The template is larger than any single customer project.
- Highly unusual workflows may require an explicit escape hatch.
- Visual and terminology adaptation still matter so outputs do not look identical.

This approach is experimental and should be validated through customer regression systems before being treated as superior.

