# CUSTOMER_SPEC

## System Overview

| Field | Value | Status | Evidence / Source |
| --- | --- | --- | --- |
| System name | Ski Resort Equipment Rental Management System | REQUIRED | Source title |
| Category | Ski resort operations, equipment rental, ticketing, coach booking, community/support | REQUIRED | Overall and role requirements |
| Business purpose | Digitize core ski resort operations: venue content, tickets, equipment rentals, coach appointments, wallet, forum, feedback, and operations analytics | REQUIRED | System overview and role modules |
| Primary users | MEMBER, CUSTOMER_SERVICE, COACH, ADMIN | REQUIRED | Four-role requirement |
| Deployment model | Frontend/backend separated system; Docker local delivery using Golden Master Docker Compose | ASSUMED_BY_POLICY | Customer specifies architecture; Default Decision Policy supplies local Docker mode |
| Explicit technical constraints | Spring Boot REST API, Spring MVC, MySQL, Vue 3.x, Vue Router, Pinia, response time <= 2s, 100+ concurrent online users | REQUIRED | System architecture and non-functional text |
| Technical stack deviation | Raw requirement names MyBatis-Plus descriptively; Golden Master uses JPA/Flyway | IMPLEMENTATION_DEVIATION_BY_POLICY | Treated as soft technical preference, not blocker, unless customer makes MyBatis-Plus mandatory |

## Execution Policy

| Policy | Value | Status | Notes |
| --- | --- | --- | --- |
| systemMode | DEMO_SHOWCASE | ASSUMED_BY_POLICY | Ski requirement is academic/demo/local-delivery style, not explicit production delivery. |
| paymentMode | DEMO_INTERNAL_WALLET | ASSUMED_BY_POLICY | Covers recharge, payment, deposit, refund, and ledger without external provider. |
| credentialMode | DISPLAY_ONLY_CREDENTIAL | ASSUMED_BY_POLICY | QR/barcode is generated/displayed; no scanner/check-in module required by source. |
| storageMode | LOCAL_DOCKER_PERSISTENT_UPLOAD | ASSUMED_BY_POLICY | Use Golden Master MediaAsset and persistent uploads volume. |
| notificationMode | IN_APP_NOTIFICATION_OR_STATUS | ASSUMED_BY_POLICY | Forum/feedback/order visibility satisfies status/result needs unless real notification requested. |
| authMode | GOLDEN_MASTER_AUTH | ASSUMED_BY_POLICY | Username/password, BCrypt, JWT, database RBAC. |
| deploymentMode | LOCAL_DOCKER_COMPOSE | ASSUMED_BY_POLICY | Source code + Docker Compose + MySQL + persistent volumes. |
| refundMode | FULL_DEMO_REFUND / STAFF_MANUAL_DEPOSIT_REFUND | ASSUMED_BY_POLICY | Coach cancellation refunds appointment deposit; rental deposit refund is staff-entered per source. |

## Terminology Dictionary

| Canonical Term | Aliases | Meaning | Status |
| --- | --- | --- | --- |
| MEMBER | user, customer, consumer, 滑雪场消费用户, 用户, 会员 | Registered ski resort customer | REQUIRED |
| CUSTOMER_SERVICE | customer service, service staff, 客服, 服务支持人员 | Operational staff handling content, products, tickets, rentals, coach services, and feedback | REQUIRED |
| COACH | instructor, 教练, 教学服务人员 | Ski instructor providing scheduled lessons | REQUIRED |
| ADMIN | administrator, 管理员, 运维与运营人员 | System operator managing people and analytics | REQUIRED |
| SKI_EQUIPMENT | equipment, rental equipment, 雪具, 装备, 滑雪装备 | Rentable ski equipment | REQUIRED |
| RENTAL_ORDER | rental record, rental order, 租赁订单, 租赁记录 | Member equipment rental transaction and lifecycle | REQUIRED |
| COACH_BOOKING | coach appointment, course order, 教练预约订单, 课程订单 | Booking for a coach schedule slot | REQUIRED |
| TICKET_PRODUCT | venue ticket, ticket information, 售票信息, 场地门票 | Sellable venue admission product/capacity | REQUIRED |
| TICKET_ORDER | ticket order, purchase order, 购票订单 | Member ticket purchase and e-ticket/QR record | REQUIRED |
| FEEDBACK | message, support request, 在线留言, 留言反馈 | Member question/suggestion and service/admin reply | REQUIRED |
| ANNOUNCEMENT | notification, activity notice, 通知, 活动通知 | Public content notice | REQUIRED |
| BANNER | carousel, 场地轮播图 | Public carousel/banner image | REQUIRED |

## Roles

| Role Code | Display Name | Purpose | Account Creation Model | Main Capabilities | Data Scope | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MEMBER | 会员 | Consumer user | Self-registration with username/password, name, phone | profile, password reset, venue info, ticket purchase, coach booking/cancel, equipment rental, forum, feedback, wallet recharge/history | OWN for orders/profile/wallet/posts; public for catalog/content/forum read | REQUIRED | Member section |
| CUSTOMER_SERVICE | 客服 | Service support and operations staff | Admin-assigned employee number/password | reply feedback, manage banners/notices/venue info, manage ticket products, equipment, coach services, process ticket/coach/rental orders, pickup/return/refunds | ALL operational records | REQUIRED | Customer service section |
| COACH | 教练 | Teaching service provider | Admin-assigned employee number/password | profile/password, view venue notices, view schedule, view booked member info, mark course complete, workload query | ASSIGNED coach schedule/bookings; public venue notices | REQUIRED | Coach section |
| ADMIN | 管理员 | System operations and management | Admin account/password; can create/manage other users | password change, coach/customer-service/member CRUD, analytics dashboard | ALL | REQUIRED | Admin section |

## Modules

| Module | Required / Optional / Disabled | Involved Roles | Major Actions | Dependencies | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Auth/RBAC | Required | all | login, register member, employee login, password change, role permissions | User/Role/Permission | REQUIRED | all role sections |
| Profile/User Center | Required | all | profile edit, order history, wallet summary | Auth, Wallet, Orders | REQUIRED | member/service/coach/admin center sections |
| Venue Content | Required | MEMBER, CUSTOMER_SERVICE, COACH | banners, environment, notices, safety notes | Media, Announcement, VenueInfo | REQUIRED | venue info/info management |
| Ticketing | Required | MEMBER, CUSTOMER_SERVICE, ADMIN | ticket product, capacity, online purchase, payment, QR/barcode voucher, order processing, statistics | Wallet/Payment, VenueInfo | REQUIRED | ticket sections |
| Coach Scheduling | Required | MEMBER, CUSTOMER_SERVICE, COACH, ADMIN | coach profile, level filter, schedule slot, booking, cancel/refund, completion | CoachProfile, Wallet | REQUIRED | coach appointment/service/course sections |
| Equipment Rental | Required | MEMBER, CUSTOMER_SERVICE, ADMIN | equipment catalog, hourly rental, deposit, pickup, return, overtime/deposit refund, inventory | SkiEquipment, Wallet, Venue hours | REQUIRED | rental sections |
| Wallet/Ledger | Required | MEMBER, CUSTOMER_SERVICE | recharge, amount balance, payment, refund, deposit return records/remarks | WalletTransaction | REQUIRED | account recharge/order management |
| Forum | Required | MEMBER | posts with images, comments, replies, likes, own history | Media, User | REQUIRED | forum section |
| Feedback | Required | MEMBER, CUSTOMER_SERVICE, ADMIN | submit issue/suggestion, text/image reply, status/result | Media, Auth | REQUIRED | online message/reply sections |
| Analytics Dashboard | Required | ADMIN | rental/ticket/equipment/revenue charts | Orders, Equipment, Ticket | REQUIRED | admin data summary |
| Testing/Optimization | Required | implementation team | unit, integration, UAT, performance tuning | all modules | REQUIRED | testing section |

## Non-Functional Requirements

| Requirement ID | Area | Requirement | Target | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| REQ-NFR-001 | Performance | Common operations respond within 2 seconds | <= 2s | REQUIRED | system demand analysis |
| REQ-NFR-002 | Concurrency | Support 100+ concurrent online users | 100+ | REQUIRED | system demand analysis |
| REQ-NFR-003 | Architecture | Frontend/backend separated REST architecture | Spring Boot REST + Vue 3 | REQUIRED | architecture section |
| REQ-NFR-004 | Database | MySQL relational schema in third normal form | MySQL, efficient queries/statistics | REQUIRED | database section |
| REQ-NFR-005 | Persistence | Uploaded media and business records persist across restart | Docker uploads volume and DB | ASSUMED_BY_POLICY | Golden Master media/default deployment policy |
| REQ-NFR-006 | Security | Role-based access boundaries for four roles | RBAC | REQUIRED | role boundary statement |
| REQ-NFR-007 | Browser/Platform | Web application usable by four role interfaces | modern browser | ASSUMED | frontend requirement does not name browsers |

## Assumptions

| ID | Assumption | Reason | Impact | Needs Approval |
| --- | --- | --- | --- | --- |
| ASM-001 | Use Golden Master internal wallet/demo payment abstraction unless real gateway is later required | Default payment policy | Avoids inventing Stripe/Alipay/WeChat/etc. | no |
| ASM-002 | Docker local deployment and uploads volume are required for template conversion | Default deployment/media policy | Implementation will preserve existing Docker topology | no |
| ASM-003 | CUSTOMER_SERVICE can manage all ticket/rental/coach operational records | Source says customer service handles these orders, no department split | Data scope is ALL for operations | yes |
| ASM-004 | COACH sees only own assigned schedule/bookings | Source says coach views own schedule and booked member info | Data scope is ASSIGNED | yes |
| ASM-005 | Ticket QR/barcode is generated/displayed as a demo credential; scanning/check-in validation is not implemented | Default QR/barcode policy | No scanner/check-in module required | no |
| ASM-006 | Coach booking cancellation performs full demo refund of appointment deposit unless a later explicit rule overrides it | Default refund policy; source says cancellation directly refunds appointment money | Removes refund-policy blocker | no |
| ASM-007 | Rental overdue handling uses actual duration/overdue display plus CUSTOMER_SERVICE manual refundable deposit amount and remark | Source explicitly says service manually fills refund amount and remark | No automatic overtime formula needed | no |
| ASM-008 | Member may indicate/initiate return, but CUSTOMER_SERVICE final confirmation controls final return, duration, overdue handling, and deposit refund | Default return responsibility policy | Supports member-facing workflow without weakening operations control | no |

## Unresolved Items

| ID | Question | Affected Area | Blocking? | Notes |
| --- | --- | --- | --- | --- |
| UNR-001 | Is coach booking payment a full lesson fee or only a deposit? | Coach Booking, Wallet | no | Policy treats source "预约金" as appointment deposit for demo implementation |
| UNR-002 | Is there a cancellation deadline for coach bookings? | Coach Booking, Wallet | no | Policy uses full demo refund unless later overridden |
| UNR-003 | What exact commercial overtime fee formula should be used if production billing is later required? | Equipment Rental | no | Current implementation uses staff-entered refund amount/remark per source |
| UNR-004 | Should member return initiation be shown as a separate button or only described through order status? | Equipment Rental UI | no | Customer service remains authoritative |
| UNR-005 | Should QR/barcode be scanned/validated by a future access-control workflow? | Ticketing | no | Current implementation is display-only credential by policy |
| UNR-006 | Are equipment likes, favorites, or both required? | Equipment | no | Database section says likes/favorites fields; UI behavior not described |
| UNR-007 | Does feedback support one reply, multiple replies, or full conversation thread? | Feedback | no | Source says receive feedback/reply and text/image reply |
| UNR-008 | Are activity notices distinct from general announcements? | Venue Content | no | Source names uploaded notices and activity notices |
| UNR-009 | What real payment provider is required if production settlement is later requested? | Wallet/Payment | no | Current implementation uses demo internal wallet by policy |

## Human Decisions Required

| ID | Decision Needed | Why It Blocks | Options | Status |
| --- | --- | --- | --- | --- |
| None | No material human decision remains for demo/showcase implementation | n/a | n/a | ASSUMED_BY_POLICY |

## Conflicts

| ID | Statement A | Statement B | Affected Area | Resolution Status |
| --- | --- | --- | --- | --- |
| CON-001 | Raw requirement mentions MyBatis-Plus in descriptive architecture text | Golden Master stack uses JPA/Flyway persistence | Technical stack | IMPLEMENTATION_DEVIATION_BY_POLICY |
