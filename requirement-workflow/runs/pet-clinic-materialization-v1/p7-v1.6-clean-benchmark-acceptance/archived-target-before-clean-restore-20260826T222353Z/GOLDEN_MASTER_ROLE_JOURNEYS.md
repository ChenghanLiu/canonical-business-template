# Golden Master Role Journeys

## USER

1. Register or log in with a local user account.
2. Browse `/resources`.
3. Open `/resources/:id`.
4. Create a booking, order, and rental using backend-supported forms.
5. Open `/account`.
6. Review booking status and cancel allowed bookings.
7. Review orders and mark an unpaid owned order paid through the local demo payment action.
8. Review rentals and their lifecycle state.
9. Use wallet recharge, debit, refund, and ledger history.
10. Create forum posts/comments/likes on `/forum`.
11. Submit feedback on `/feedback` and read staff replies in `/account`.
12. Change password from `/account`.

## STAFF

1. Log in with `staff / staff123`.
2. Use the header mega menu to open the management workspace.
3. Manage resources in `/admin/resources`.
4. Process booking requests in `/admin/bookings`.
5. Inspect orders and rentals in `/admin/orders` and `/admin/rentals`.
6. Reply to support requests in `/admin/feedback`.
7. Manage announcements, banners, and media when granted by seed permissions.
8. Moderate forum content when granted by seed permissions.

## ADMIN

1. Log in with `admin / admin123`.
2. Review real dashboard metrics in `/admin`.
3. Manage users in `/admin/users`.
4. Inspect the database-driven RBAC model in `/admin/roles`.
5. Manage resources, bookings, orders, rentals, feedback, content, banners, and media.
6. Verify public pages reflect persisted changes.
7. Confirm unauthorized actions return 403 without destroying the current session.

These journeys are the minimum acceptance paths for future template conversions.
