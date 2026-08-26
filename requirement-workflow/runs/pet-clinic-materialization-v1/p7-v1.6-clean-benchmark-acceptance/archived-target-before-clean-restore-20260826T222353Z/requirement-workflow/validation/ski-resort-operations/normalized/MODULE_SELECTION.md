# MODULE_SELECTION

| Module | Selection Status | Reason | Visible To Roles | Related Requirements | Implementation Notes |
| --- | --- | --- | --- | --- | --- |
| Auth | ENABLED_CONFIGURED | Member self-register; employee/admin login | all | REQ-AUTH-001, REQ-AUTH-002 | Configure roles MEMBER, CUSTOMER_SERVICE, COACH, ADMIN |
| Users / Roles / Permissions | ENABLED_CONFIGURED | Admin manages members, customer service, coaches | ADMIN | REQ-ADMIN-001..003 | Do not flatten CUSTOMER_SERVICE and COACH into STAFF |
| Media | ENABLED_CONFIGURED | Banners, equipment, coach photos, forum and feedback images | ADMIN, CUSTOMER_SERVICE, MEMBER | REQ-MEDIA-001 | Use MediaAsset ownerType/ownerId/slot |
| Resources | DOMAIN_ADAPTED | ManagedResource pattern maps partly to SkiEquipment/Coach/Ticket listings | MEMBER, CUSTOMER_SERVICE | REQ-EQUIPMENT-001, REQ-COACH-002 | Replace/extend with customer domain entities |
| Bookings | DOMAIN_ADAPTED | Generic booking pattern useful for coach bookings | MEMBER, COACH, CUSTOMER_SERVICE | REQ-COACH-003 | Needs CoachScheduleSlot, no double-slot booking, completion status |
| Rental | DOMAIN_ADAPTED | Golden Rental maps to equipment rental lifecycle | MEMBER, CUSTOMER_SERVICE | REQ-RENTAL-001 | Needs hourly pricing, deposit, pickup-based actual start, overdue/deposit refund |
| Order | DOMAIN_ADAPTED | Ticket orders and possibly e-vouchers map to order pattern | MEMBER, CUSTOMER_SERVICE | REQ-TICKET-002 | Needs ticket capacity and QR/barcode payload |
| Wallet | ENABLED_CONFIGURED | Recharge, payment, refunds, deposit returns, ledger | MEMBER, CUSTOMER_SERVICE | REQ-WALLET-001 | Real gateway unresolved; use internal wallet abstraction |
| Forum | ENABLED_CONFIGURED | Posts, comments, replies, likes, images | MEMBER | REQ-FORUM-001 | May need nested replies/received replies enhancements |
| Feedback | ENABLED_CONFIGURED | Member messages and service/admin replies with images | MEMBER, CUSTOMER_SERVICE, ADMIN | REQ-FEEDBACK-001 | Reply threading depth unresolved |
| Announcements | ENABLED_CONFIGURED | Notices, activity notices, safety notes | MEMBER, COACH, CUSTOMER_SERVICE | REQ-VENUE-002 | Classify content types |
| Banners | ENABLED_CONFIGURED | Venue carousel | MEMBER, CUSTOMER_SERVICE | REQ-VENUE-002 | Use `BANNER/IMAGE` slot |
| Dashboard | DOMAIN_ADAPTED | Ski resort statistics and charts | ADMIN | REQ-ADMIN-004 | Replace neutral metrics with rental/ticket/equipment/revenue charts |
| Ticketing | NEW_CUSTOMER_MODULE | TicketProduct/TicketOrder capacity, QR/barcode, entry voucher | MEMBER, CUSTOMER_SERVICE, ADMIN | REQ-TICKET-001..004 | Golden Order helps but ticket capacity is new domain logic |
| Coach Schedule Slot | NEW_CUSTOMER_MODULE | Explicit coach date/time availability and double booking prevention | MEMBER, CUSTOMER_SERVICE, COACH | REQ-COACH-003 | Requires schedule-slot entity and locking/unique constraints |
| VenueInfo | NEW_CUSTOMER_MODULE | Venue environment/opening hours/safety notes | MEMBER, COACH, CUSTOMER_SERVICE | REQ-VENUE-001 | May reuse announcement/banner/media patterns |
