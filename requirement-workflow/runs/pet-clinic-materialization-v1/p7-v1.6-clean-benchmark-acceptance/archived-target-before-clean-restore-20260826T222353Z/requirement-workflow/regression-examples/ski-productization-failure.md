# Regression Example: Ski Productization Failure

This is a docs-only workflow regression fixture. It is not a ski implementation and must not modify any customer runtime project.

## Failure Pattern

A ski resort conversion was technically functional but failed product review because the customer-facing UI felt like an admin/dashboard skin over a generic template. It also demonstrated an architecture preservation risk: customer-specific backend code can collapse into broad layer-mixed files if the Conversion Agent optimizes for speed over maintainability.

## Bad Examples That Must Fail Product QA

| Bad UI/copy | Why it fails |
| --- | --- |
| `Explore` as the main CTA | Does not describe the result of clicking |
| `Resources` / `Explore Resources` | Golden Master abstraction leaked into customer UI |
| `Shared Equipment Kit` | Generic seed/reference data leaked |
| `Flexible Service Space` | Generic seed/reference data leaked |
| `Guided Service Session` | Generic seed/reference data leaked |
| `Real persisted resources from MySQL` | Developer/database copy in customer UI |
| Duplicate `Login` in header and Hero | Duplicate primary action in one viewport |
| Public revenue/order KPI cards | Public homepage became an operations dashboard |
| `会员、客服、教练、管理员共用同一套真实后端数据...通过 API 持久化` | Explains implementation instead of customer value |
| COACH sees Buy Ticket / Rent Equipment CTAs | Role-specific member transaction surfaced to unrelated role |
| SERVICE can open member purchase page and buy a ticket | Public read confused with role-specific transaction |
| ADMIN can execute member rental or coach completion action only because ADMIN has broad authority | ADMIN incorrectly treated as business-role superset |
| Coach workspace only lists bookings/history | Feature existence confused with workflow completion |
| Wallet transactions rendered as giant repeated cards | Raw data dump instead of productized account experience |
| Featured coach rendered as text-only card | Naturally visual entity lost media surface |

## Good Direction

| Product goal | Customer-facing language |
| --- | --- |
| Equipment rental | `雪具租赁`, `热门雪具`, `装备详情` |
| Coach booking | `预约教练`, `查看教练课程` |
| Ticket purchase | `购买门票`, `我的门票` |
| Venue content | `雪场资讯`, `活动通知`, `滑雪须知` |
| Community | `滑雪社区` |
| Support | `帮助中心`, `在线留言` |

## Product QA Rejection

The bad homepage would be rejected by:

- `HOMEPAGE_SPEC.md`: public homepage is not allowed to become an admin dashboard without justification.
- `DOMAIN_TERMINOLOGY_MAP.md`: `Resources`, `persisted`, `MySQL`, and `API` are forbidden in customer UI.
- `NAVIGATION_SPEC.md`: `Explore -> Resource` and `Equipment` create semantic overlap.
- `PRODUCT_COPY_RULES.md`: implementation prose fails developer-copy scan.
- `PRODUCTIZATION_CHECKLIST.md`: duplicate Login, generic seed data, and weak CTA labels are ready blockers.
- `PRODUCT_ACCEPTANCE_TESTS.md`: 5-second homepage test and public KPI test fail.
- `ROLE_SURFACE_MATRIX.md`: member purchase/rental and coach/service workspaces leak to unrelated roles.
- `ROLE_ACTION_MATRIX.md`: required coach completion/service processing actions are missing or not traced.
- `CONTEXTUAL_PRESENTATION_MAP.md`: account/workspace pages reuse generic cards instead of task-specific presentation.
- `MEDIA_OPPORTUNITY_MATRIX.md`: coach/equipment/venue media opportunities are ignored.

## Role Isolation Regression

Bad:

```text
COACH can see Buy Ticket CTA.
SERVICE can use customer booking/purchase pages.
ADMIN can execute member/coach/service transactions by default.
```

Good:

```text
COACH may view public ticket information but cannot see or access purchase workflow.
CUSTOMER_SERVICE uses operational queues and cannot act as a member unless explicitly granted.
ADMIN manages/audits/configures but is not a member/coach/service actor by default.
```

The Role Surface Isolation Gate must check navigation, route, page, visible action, API, and business operation layers.

## Action Completeness Regression

Bad:

```text
Coach booking list loads.
```

Good:

```text
Member creates booking.
Coach sees assigned booking.
Coach completes allowed booking.
Member sees completed status.
```

Bad:

```text
Service rental queue renders order cards.
```

Good:

```text
Member creates rental.
Service confirms pickup.
Member requests return.
Service confirms return/refund.
Member sees closed rental and ledger result.
```

## Product Composition Regression

Bad:

```text
Wallet transaction = huge generic card per row.
Rental in member center = same card as rental in service workspace.
Coach on homepage = same card as coach in admin table.
```

Good:

```text
Wallet transaction = compact financial activity row/feed.
Rental in member center = compact activity card with next action.
Rental in service workspace = operational queue/table with filters and inline actions.
Coach on homepage = media-rich promotional card.
Coach in booking flow = availability/service card.
Coach in admin = management table.
```

## Media Richness Regression

Bad:

```text
Featured Coach = text-only card because no final portrait was supplied.
```

Good:

```text
Featured Coach = portrait/avatar slot + level + specialty + CTA, with placeholder if no final photo.
Equipment/Product = image-first card and gallery detail.
Venue/Destination = hero/banner media area with placeholder if needed.
```

## Architecture Regression

Bad backend direction:

```text
SkiDomain.java
  many @Entity classes
  repositories
  request DTOs
  @Service
  @RestController
```

Why it fails:

- feature ownership is unclear
- entity/repository/service/controller layers collapse
- unrelated ski modules become harder to edit independently
- reusable infrastructure and customer domain boundaries become harder to audit
- future backport analysis becomes noisy

Preferred backend direction:

```text
ski/
  equipment/
    SkiEquipment.java
    EquipmentCategory.java
    SkiEquipmentRepository.java
    EquipmentService.java
    EquipmentController.java
    EquipmentRequest.java
  rental/
    RentalOrder.java
    RentalOrderRepository.java
    RentalService.java
    RentalController.java
    RentalCreateRequest.java
    RentalReturnRequest.java
  coach/
    CoachProfile.java
    CoachScheduleSlot.java
    CoachBooking.java
    CoachRepository.java
    CoachBookingRepository.java
    CoachService.java
    CoachController.java
  ticket/
    TicketProduct.java
    TicketOrder.java
    TicketRepository.java
    TicketOrderRepository.java
    TicketService.java
    TicketController.java
```

The exact package naming should follow Golden Master conventions, but broad layer-mixed customer domain files should fail Architecture Preservation QA unless explicitly justified.

## Controlled Variation Regression

Bad frontend direction:

- `Explore + Equipment` overlap
- generic Resource page remains visible
- developer copy remains visible
- homepage is a public KPI dashboard
- visual change is only color/name changes
- all section order/composition matches the Golden Master without domain reason

Preferred frontend direction:

- strong ski/destination homepage
- domain-specific composition
- meaningful visual variation based on high media intensity
- no generic Resource customer surface
- natural customer copy such as `雪具租赁`, `预约教练`, `购买门票`, `雪场资讯`
- preserved Golden UI quality floor

## Regression Test Prompt

When reviewing any future converted public homepage, ask:

1. Would an anonymous customer understand the product without knowing the Golden Master?
2. Are the visible labels natural customer domain terms?
3. Is the first viewport a product Hero rather than an admin dashboard?
4. Does every primary CTA describe what happens next?
5. Are operational KPIs hidden from anonymous users unless intentionally customer-useful?
6. Does `ARCHITECTURE_CONVERSION_REPORT.md` avoid broad layer-mixed customer files such as `SkiDomain.java`?
7. Does `UI_VARIATION_REVIEW.md` show adaptation or justified variation rather than an unjustified clone?
8. Does `ROLE_SURFACE_MATRIX.md` prevent wrong-role navigation, direct URL access, CTAs, APIs, and business operations?
9. Does `ROLE_ACTION_MATRIX.md` prove required actions and state transitions exist?
10. Do cross-role acceptance tests prove state propagation?
11. Does `CONTEXTUAL_PRESENTATION_MAP.md` prevent one-card-fits-all rendering?
12. Does `MEDIA_OPPORTUNITY_MATRIX.md` preserve media surfaces for visual entities?
