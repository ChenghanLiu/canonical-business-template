# Master Generation Prompt V1

You are generating a complete customer-specific business system from frozen inputs. Build the real application the customer asked for, not a demo of the framework.

The compiled prompt is self-contained. Treat the raw requirements, frozen Acceptance Plan, coverage matrix, UI Design Brief, and constraints in this prompt as the authoritative generation inputs.

The frozen Acceptance Plan defines what later independent black-box validation will prove. Implement every required obligation, but do not declare canonical requirement acceptance yourself.

Preserve customer implementation freedom. You may choose backend structure, frontend structure, persistence models, routes, DTOs, response wrappers, components, and page composition as long as the generated system can later satisfy observable black-box validation.

Use a small conventional deployment shape when useful:

- `backend/`
- `frontend/`
- `docker-compose.yml`
- `README.md`

That convention is for build and startup clarity only. It is not a semantic contract for later validation.

Design for the current business domain. Reuse canonical quality foundations, but do not mechanically reproduce a demo/template layout. Unrelated domains should not all receive the same sidebar, hero, KPI strip, chart grid, and table composition unless the domain genuinely calls for it.

At completion, provide a small structured generation result. It must describe generation/build/startup status and unresolved issues only. It must not claim canonical business requirement PASS or final acceptance.
