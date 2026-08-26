# TEMPLATE_FIT_REPORT

## Requirement Fit

| Requirement ID | Requirement | Fit | Existing Module / File Area | Risk | Notes |
| --- | --- | --- | --- | --- | --- |
| REQ-AUTH-001 | Four roles can log in | REUSE_WITH_CONFIGURATION | Auth/RBAC | LOW | Role seeds and permissions need conversion |
| REQ-AUTH-002 | Member self-registration with personal info | REUSE_WITH_CONFIGURATION | Auth/User | LOW | Add required profile fields name/phone |
| REQ-ADMIN-001 | Admin CRUD for coaches | REUSE_WITH_DOMAIN_ADAPTATION | User/Admin users | MEDIUM | Needs CoachProfile and role-specific form |
| REQ-ADMIN-002 | Admin CRUD for customer service | REUSE_WITH_CONFIGURATION | User/Admin users | LOW | Role-specific employee number/password |
| REQ-ADMIN-003 | Admin CRUD for members | REUSE_WITH_CONFIGURATION | User/Admin users | LOW | MemberProfile fields |
| REQ-ADMIN-004 | Ski operations charts | REQUIRES_NEW_CUSTOMER_LOGIC | Dashboard | MEDIUM | Custom statistics queries |
| REQ-VENUE-001 | View venue carousel/environment/notices/safety notes | REUSE_WITH_CONFIGURATION | Home, Banners, Announcements, Media | MEDIUM | Venue environment may need new content type |
| REQ-VENUE-002 | Customer service manages venue info/content | REUSE_WITH_DOMAIN_ADAPTATION | Announcements/Banners/Media | MEDIUM | Need CUSTOMER_SERVICE permissions |
| REQ-TICKET-001 | Ticket product with capacity/opening hours | REQUIRES_NEW_CUSTOMER_LOGIC | Order partially | HIGH | Capacity and venue date product are not generic order only |
| REQ-TICKET-002 | Member ticket purchase/payment/voucher/QR | REQUIRES_NEW_CUSTOMER_LOGIC | Order/Wallet partially | MEDIUM | Capacity concurrency needed; QR is display-only credential by policy |
| REQ-TICKET-004 | Service manages ticket orders | REUSE_WITH_DOMAIN_ADAPTATION | Orders admin | MEDIUM | Process states need definition |
| REQ-COACH-001 | Upload/manage coach info and schedule | REQUIRES_NEW_CUSTOMER_LOGIC | User/Profile/Booking partially | HIGH | CoachScheduleSlot is explicit domain model |
| REQ-COACH-003 | Book coach time slot without double booking | REQUIRES_NEW_CUSTOMER_LOGIC | Booking partially | HIGH | Needs slot locking/unique constraint |
| REQ-COACH-004 | Cancel coach booking and refund | REQUIRES_NEW_CUSTOMER_LOGIC | Booking/Wallet | MEDIUM | Full demo refund of appointment deposit by policy |
| REQ-COACH-007 | Coach marks course complete | REUSE_WITH_DOMAIN_ADAPTATION | Booking status | MEDIUM | COACH assignment scope required |
| REQ-EQUIPMENT-001 | Manage ski equipment with price, stock, deposit, image, status | REUSE_WITH_DOMAIN_ADAPTATION | ManagedResource/Media/Rental | HIGH | Needs inventory/deposit fields and stock rules |
| REQ-RENTAL-001 | Member hourly equipment rental inside venue hours | REQUIRES_NEW_CUSTOMER_LOGIC | Rental | HIGH | Opening-hours validation and hourly duration required |
| REQ-RENTAL-004 | Service pickup/return/extension/deposit refund | REQUIRES_NEW_CUSTOMER_LOGIC | Rental/Wallet | MEDIUM | Actual start at pickup; refundable deposit amount/remark manually entered by service |
| REQ-WALLET-001 | Recharge, payment, ledger/refund records | REUSE_WITH_CONFIGURATION | Wallet | LOW | Demo internal wallet by policy |
| REQ-FORUM-001 | Forum post with text/images | REUSE_WITH_CONFIGURATION | Forum/Media | LOW | Existing forum image slot fits |
| REQ-FORUM-002 | Comments, replies, received replies, likes | REUSE_WITH_DOMAIN_ADAPTATION | Forum | MEDIUM | Nested reply/notification semantics may need extension |
| REQ-FEEDBACK-001 | Submit issue/suggestion | REUSE_UNCHANGED | Feedback | LOW | Category/status customization |
| REQ-FEEDBACK-003 | Reply feedback with text/image | REUSE_WITH_DOMAIN_ADAPTATION | Feedback/Media | MEDIUM | Multiple replies/threading unresolved |
| REQ-MEDIA-001 | Business/media uploads | REUSE_WITH_CONFIGURATION | MediaAsset `/api/media` | LOW | Use owner/slot binding |
| REQ-NFR-001 | Response time <= 2s | REQUIRES_TEMPLATE_EXTENSION | Testing/performance | MEDIUM | Need perf tests/indexes in implementation |
| REQ-NFR-002 | 100+ concurrent online users | REQUIRES_TEMPLATE_EXTENSION | Testing/deployment | MEDIUM | Need load validation |
| REQ-TECH-001 | MyBatis-Plus persistence mention | OUT_OF_SCOPE | Golden Master persistence | MEDIUM | Soft technical preference; record implementation deviation by policy |

## Overall Risk

| Area | Risk | Reason | Mitigation |
| --- | --- | --- | --- |
| Coach scheduling | HIGH | Requires exact slot uniqueness, payment, cancellation, completion | Define entities/locks/refund rules before coding |
| Equipment rental | HIGH | Hourly rental, pickup-based actual start, deposit, overtime deductions, inventory | Resolve overtime formula and return responsibility |
| Ticketing | MEDIUM | Capacity still needs customer logic; QR/barcode is display-only by policy | Implement capacity safely, no scan/check-in module |
| Technical stack | MEDIUM | Customer text says MyBatis-Plus descriptively; Golden Master uses JPA | Record implementation deviation by policy |
| Media | LOW | Golden Master MediaAsset fits slots | Bind all image fields to MediaAsset |
| UI | LOW | Existing outdoor/marketplace/operations variants fit | Use Golden UI system, no redesign |
