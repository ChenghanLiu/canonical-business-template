# Productization Checklist

Mark conversion productization `PASS` only when all blocking items pass.

## Information Architecture

- [ ] Customer-facing structure is based on user tasks, not backend tables.
- [ ] Public, member/customer, staff, coach/provider, and admin areas are separated as required.
- [ ] Major user journeys are reachable without guessing.

## Terminology

- [ ] Domain terminology map complete.
- [ ] Generic Golden Master terms are hidden or translated.
- [ ] Generic seed/reference data is replaced with domain-specific data.

## Homepage

- [ ] Homepage uses an appropriate Golden Hero/media archetype.
- [ ] Public homepage is not an admin dashboard unless explicitly required.
- [ ] No inappropriate operational KPIs appear in the first viewport.
- [ ] One clear primary CTA.
- [ ] Duplicate Login/primary actions checked and resolved.
- [ ] 5-second test passes.

## Navigation

- [ ] Navigation is task-oriented and role-aware.
- [ ] No ambiguous generic labels.
- [ ] No unresolved semantic duplicates.
- [ ] Role-specific business navigation is hidden from unrelated roles.
- [ ] Public read surfaces are separated from role-specific transaction surfaces.
- [ ] ADMIN is not treated as automatic business-role superset.

## Role Surfaces And Landing

- [ ] `ROLE_SURFACE_MATRIX.md` completed.
- [ ] Navigation, route, page, visible action, API, and business operation permissions agree.
- [ ] Anonymous, customer/member, provider/coach, service/operations, and admin landing behavior is role-specific.
- [ ] Unrelated roles cannot open role-specific pages by direct URL.

## Workflow Actions

- [ ] `ROLE_ACTION_MATRIX.md` completed.
- [ ] Required mutations/actions are available in UI and API.
- [ ] Action-state contracts exist for important workflow transitions.
- [ ] Cross-role workflow propagation is acceptance-tested.
- [ ] No feature is marked complete based only on route/page/list/API existence.

## Copy

- [ ] No developer copy in customer-facing pages.
- [ ] No API/database/framework explanations.
- [ ] CTAs describe the destination/result.
- [ ] `CUSTOMER_FACING_SCAN.md` completed with every finding removed, translated, or justified.

## Golden UI Preservation

- [ ] Every major page mapped to a Golden UI archetype.
- [ ] New layouts/components justified.
- [ ] Protected Golden UI defaults preserved or adapted.
- [ ] `VISUAL_DIRECTION.md` completed.
- [ ] `PAGE_COMPOSITION_SPEC.md` completed.
- [ ] Variation budget includes at least 3-5 meaningful customer-specific choices or explicitly justifies stability.
- [ ] `REUSE -> COMPOSE -> VARY -> INVENT` followed before inventing new UI.
- [ ] No arbitrary variation that weakens design quality.

## Contextual Presentation

- [ ] `CONTEXTUAL_PRESENTATION_MAP.md` completed.
- [ ] Same entity is presented differently where role/page/task differ.
- [ ] Account center uses scan-friendly summaries, sections, compact history, and quick actions.
- [ ] Operational workspaces use queues/tables/status filters/actionable lists rather than passive history pages.
- [ ] Executive/admin dashboard, operational dashboard, personal workspace, and account center types are not confused.

## Media Richness

- [ ] `MEDIA_OPPORTUNITY_MATRIX.md` completed.
- [ ] Naturally visual entities have cover/avatar/gallery/hero/thumbnail slots or explicit justification.
- [ ] Placeholders and aspect ratios remain when final customer assets are unavailable.
- [ ] Defined media slots appear in relevant customer-facing presentation.

## Controlled Variation

- [ ] Converted UI is not merely a recolored/renamed Golden Master clone.
- [ ] `UI_VARIATION_REVIEW.md` completed for homepage, listing, detail, account, and admin/staff dashboard.
- [ ] No `UNJUSTIFIED_CLONE`.
- [ ] No `UNJUSTIFIED_REDESIGN`.
- [ ] Golden UI quality floor preserved.

## Architecture Preservation

- [ ] `ARCHITECTURE_CONVERSION_REPORT.md` completed.
- [ ] Customer-specific domain modules are identifiable.
- [ ] Reusable infrastructure remains isolated.
- [ ] No customer-domain file collapses entity, repository, service, and controller layers without justification.
- [ ] Superseded generic customer surfaces are disabled or retained as internal infrastructure only.

## Visual QA

- [ ] Browser inspected at 1440x900.
- [ ] Browser inspected at 1280x720.
- [ ] Browser inspected at 390px width.
- [ ] First viewport, navigation, hero, listing, detail, account, and admin dashboard inspected.
- [ ] Screenshots reviewed, not merely generated.

## Ready Blockers

A converted system is NOT ready if any are true:

- Golden Master generic terminology leaks into customer UI.
- Generic Golden Master seed records remain.
- Developer-facing implementation prose appears in customer pages.
- Public homepage resembles an admin dashboard without requirement justification.
- Primary navigation contains ambiguous duplicates.
- Major CTA labels are unclear.
- Duplicate Login/primary actions exist without intentional reason.
- Customer must understand Golden Master abstractions to use the system.
- A visually strong Golden UI archetype was replaced with an inferior layout without justification.
- Required image/media areas were removed merely because real customer images are unavailable.
- Only build/API/Docker tests were performed without visual/product QA.
- Customer backend/frontend feature architecture collapsed into monolithic files.
- Controlled variation is missing or arbitrary.
- Role-specific module is visible to unrelated roles.
- Route/API/page/action permission models disagree.
- ADMIN is treated as automatic super-role for business workflows.
- A required role can only view but not perform required actions.
- Workflow state changes do not propagate to affected roles.
- Pages default to giant repeated generic cards or raw record dumps.
- Account center behaves like raw data output.
- Service/provider workspace is passive instead of operational.
- Naturally visual entities are text-only without justification.
- Defined media slots are ignored.
- Feature is marked complete based only on page/API existence.
