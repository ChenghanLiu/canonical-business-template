# Automation Preparation

Current Architecture Preservation and Controlled Variation checks remain partly process-driven. Conversion Validator v1 now automates the highest-signal static checks and keeps visual/product judgment as an explicit manual gate.

Do not overbuild automation until the manual gates stabilize. Prefer small scripts that produce review findings rather than hard-failing without context.

## Implemented Validator

Run from the Golden Master root:

```bash
python3 requirement-workflow/tools/validate_conversion.py \
  --project /path/to/converted-project \
  --spec /path/to/converted-project/docs/productization \
  --output-dir /path/to/converted-project/reports/conversion-validator-v1
```

Optional flags:

- `--docker-ps`: record `docker compose ps` evidence.
- `--run-tests`: run backend tests when the environment is ready.
- `--run-build`: run frontend build when the environment is ready.
- `--strict`: escalate warning-only summaries to manual-review required.

Reports:

- `conversion-validation.json`
- `conversion-validation.md`
- console status summary

The validator currently covers customer-copy leakage, generic seed leakage, Java layer mixing, route/nav role evidence, role-action traceability, feature/media wiring, feature-completeness claim mismatches, spec artifact presence, optional build/test hooks, and visual QA reminders.

## Candidate Future Checks

| Check | Purpose | Possible signal | Review required? |
| --- | --- | --- | --- |
| Java layer-mixing scan | Detect monolithic customer-domain files | file contains `@Entity`, repository interface, `@Service`, and `@RestController` | yes |
| Source-tree structure check | Confirm customer features are identifiable | expected feature package folders exist; broad `*Domain.java` files flagged | yes |
| Customer-facing generic-term scan | Detect leaked template/developer language | scan Vue templates/config display strings for forbidden terms | yes |
| Generic seed data scan | Detect unchanged Golden Master reference records | scan migrations and frontend constants for known generic labels | yes |
| Route/navigation duplicate detection | Detect overlapping IA | compare route labels, nav labels, CTA text, destination paths | yes |
| Route meta role scan | Detect role-specific pages without matching route role restrictions | route requires generic auth or broad permission only | yes |
| Navigation permission scan | Compare nav visibility with Role Surface Matrix | nav item visible to role marked `NO` | yes |
| Forbidden-role browser test | Confirm wrong roles cannot see/open/use transaction surfaces | scripted login per role plus nav/URL/CTA check | yes |
| API authorization matrix | Confirm wrong roles get 403 for business actions | generated requests from Role Action Matrix | yes |
| Role landing verification | Confirm post-login route matches role surface model | all roles redirected to same account/dashboard | yes |
| Action endpoint trace | Check normalized actions have backend operations | role/action/entity triple lacks endpoint | yes |
| UI action trace | Check required transition has visible control | endpoint exists but no frontend invocation/control | yes |
| Cross-role transition trace | Check acceptance scenario covers propagation | action changes state but affected role view untested | yes |
| Oversized repeated-card detection | Flag raw rendering/card dumps | many sibling cards with large min-height and similar fields | yes |
| Media slot presence scan | Check visual entities preserve media areas | entity marked HIGH visual importance but no image/placeholder component | yes |
| Media end-to-end wiring scan | Detect uploads that bind/store media but never render publicly | ownerType/slotName upload exists without public API/page render evidence | yes |
| UI profile validation | Ensure visual direction and variation budget exist | check required productization files and YAML fields | low |
| Screenshot comparison | Detect clones or visual regressions | compare homepage/listing/detail/account/admin screenshots to Golden Master baselines | yes |
| Viewport QA harness | Ensure required browser sizes are captured | 1440x900, 1280x720, 390px screenshots exist | yes |

## Recommended Automation Style

- Output findings to a report.
- Link each finding to a workflow artifact.
- Let reviewers classify `PASS`, `REVIEW`, or `FAIL`.
- Avoid blindly failing on line count or term occurrence alone.
- Exclude developer docs, architecture reports, and Golden Master template pages from customer-facing term scans.

## Low-Risk First Script Ideas

1. Customer-facing text scan for Vue templates and frontend config.
2. Java layer-mixing detector for customer-specific packages.
3. Required productization artifact presence check.
4. Docker/browser viewport screenshot capture helper.
5. Role surface report from router/nav config plus `ROLE_SURFACE_MATRIX.md`.
6. Action completeness report from `ROLE_ACTION_MATRIX.md`, routes, and frontend invocations.
7. Contextual presentation/media review checklist generator from screenshots and productization artifacts.
