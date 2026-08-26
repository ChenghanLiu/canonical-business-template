# Localization, Auth, And Error UX Acceptance

The canonical template ships with English (`en-US`) and Simplified Chinese (`zh-CN`) UI infrastructure. Conversions must keep business terminology configurable through `frontend/src/config/terminology.ts` and customer-facing strings behind `t()` or `term()`.

## Configuration

- `VITE_APP_LOCALE=en-US` selects the default English UI.
- `VITE_APP_LOCALE=zh-CN` selects built-in Simplified Chinese copy and Element Plus locale behavior.
- `VITE_TERMINOLOGY_OVERRIDES` accepts a JSON object keyed by canonical term, such as `catalog`, `reservation`, `order`, `task`, `review`, `feedback`, `forum`, `notification`, or `dashboard`.

## Acceptance Checks

1. Build the default locale: `npm run build`.
2. Build the Chinese locale: `VITE_APP_LOCALE=zh-CN npm run build`.
3. Run `python3 requirement-workflow/tools/localization_scan.py .`.
4. Browser-check login, navigation, admin dashboard, admin CRUD, media upload, account center, public catalog, detail page, empty states, error states, and forbidden access.
5. Confirm a `403 Forbidden` response shows an access/error state without logging out the current user.
6. Confirm anonymous/public reads do not send stale bearer tokens and do not force logout when rejected.

Technical terms may remain in source code, developer documentation, permission codes, API paths, and diagnostic reports. Visible customer UI should use localized copy or explicit customer terminology.
