# MODULE_SELECTION

| Module | Selection Status | Reason | Visible To Roles | Related Requirements | Implementation Notes |
| --- | --- | --- | --- | --- | --- |
| Auth | enabled / unchanged | login/register required | ADMIN, STAFF, MEMBER | REQ-AUTH-001 | Keep foundation |
| Users / Roles / Permissions | enabled / configured | staff/member/admin access | ADMIN | REQ-ADMIN-001 | Configure roles |
| Media | enabled / configured | equipment cover/gallery persistence | ADMIN | REQ-MEDIA-001 | Bind to equipment slots |
| Resources | modified | reuse as equipment catalog pattern | all | REQ-EQUIPMENT-001 | Rename/domain adapt |
| Bookings | modified | booking lifecycle required | MEMBER, STAFF, ADMIN | REQ-BOOKING-001 | Add inventory constraints as needed |
| Wallet | enabled / configured | payment assumed | MEMBER, ADMIN | REQ-WALLET-001 | Confirm payment rules |
| Forum | disabled | not requested | none | n/a | Hide from navigation |
| Feedback | enabled / configured | member feedback required | MEMBER, ADMIN | REQ-FEEDBACK-001 | Keep basic flow |
| Announcements | enabled / configured | admin content required | all/admin | REQ-CONTENT-001 | Keep content module |
| Banners | enabled / configured | admin banner required | all/admin | REQ-CONTENT-002 | Use media-aware banner if available |
| Analytics | enabled / configured | admin operations overview | ADMIN | REQ-ADMIN-001 | Basic dashboard |
| Customer-specific modules | new | EquipmentCategory/Equipment semantics | ADMIN, MEMBER | REQ-EQUIPMENT-001 | Implement after spec approval |
