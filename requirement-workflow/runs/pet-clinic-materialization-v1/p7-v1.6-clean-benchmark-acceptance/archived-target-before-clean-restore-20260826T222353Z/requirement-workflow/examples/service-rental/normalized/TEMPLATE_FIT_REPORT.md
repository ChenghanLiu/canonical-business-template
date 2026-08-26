# TEMPLATE_FIT_REPORT

| Requirement ID | Requirement | Fit | Existing Module / File Area | Risk | Notes |
| --- | --- | --- | --- | --- | --- |
| REQ-AUTH-001 | Login | REUSE_UNCHANGED | Auth | LOW | Golden Master auth exists |
| REQ-AUTH-002 | Member registration | REUSE_WITH_CONFIGURATION | Auth/User | LOW | Confirm registration flow fits target copy |
| REQ-MEDIA-001 | Upload and persist images | REUSE_WITH_CONFIGURATION | MediaAsset, uploads volume | MEDIUM | Verify entity binding during implementation |
| REQ-EQUIPMENT-001 | Browse equipment catalog | REUSE_WITH_DOMAIN_ADAPTATION | Resources | MEDIUM | Adapt resource concept to equipment |
| REQ-BOOKING-001 | Create booking | REUSE_WITH_DOMAIN_ADAPTATION | Booking | MEDIUM | Add quantity/stock semantics if absent |
| REQ-BOOKING-003 | Prevent oversell/double booking | REQUIRES_NEW_CUSTOMER_LOGIC | Booking service | HIGH | Needs concurrency validation |
| REQ-CONTENT-001 | Announcements | REUSE_WITH_CONFIGURATION | Announcements | LOW | Use existing content management |
| REQ-CONTENT-002 | Banners | REUSE_WITH_CONFIGURATION | Banners | LOW | Use existing content management/media if available |

## Overall Risk

| Area | Risk | Reason | Mitigation |
| --- | --- | --- | --- |
| Booking concurrency | HIGH | Oversell prevention is business-critical | Add transaction/locking acceptance checks in implementation |
| Refund rules | HIGH | Source unresolved | Resolve before coding payment cancellation |
| Media binding | MEDIUM | Needs cover/gallery attached to Equipment | Verify MediaAsset relationship in implementation |
