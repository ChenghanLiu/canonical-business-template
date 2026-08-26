# Media Guide

## Philosophy

The template is placeholder-first and media-ready. It should not depend on external stock photography or customer-specific assets.

## Standard Media Slots

| Slot | Ratio | Use |
| --- | --- | --- |
| hero | about 16:7 | first viewport visual area |
| banner | about 16:5 | announcements, campaign strips |
| marketplace card | 4:3 | visual item cards |
| avatar/profile | 1:1 | user or provider identity |
| gallery | 16:9 thumbnails | detail page galleries |
| content cover | 16:9 | article/information covers |
| venue/location | 16:6 | location and facility headers |

## Backend Architecture

`MediaAsset` stores metadata:

- file name
- original name
- storage path
- public URL
- MIME type
- file size
- alt text
- caption
- sort order
- owner type / owner id / slot name
- cover flag

Files are stored in the existing uploads directory and survive Docker restarts through the `uploads` volume.
Generated media URLs default to relative `/uploads/...` paths so Nginx-served apps work on any host; set `PUBLIC_BASE_URL` only when a deployment requires absolute links.

`MediaAsset` is the authoritative media source for new business workflows. Legacy `image_url` columns on resources, banners, forum posts, and feedback are retained only for backward compatibility and should not be surfaced as normal form inputs.

## Business Binding Convention

| Owner Type | Slot | Cardinality | Used By |
| --- | --- | --- | --- |
| `RESOURCE` | `COVER` | max 1 | Resource cards and detail hero |
| `RESOURCE` | `GALLERY` | multiple, ordered | Resource detail gallery |
| `BANNER` | `IMAGE` | max 1 | Public home banner/hero |
| `ANNOUNCEMENT` | `COVER` | max 1 | Public announcement cards |
| `FORUM_POST` | `ATTACHMENT` | multiple, ordered | Forum post images |
| `FEEDBACK` | `ATTACHMENT` | multiple, ordered | Support screenshots |
| `USER` | `AVATAR` | max 1 | Account/profile avatar |

Future conversions should reuse the same pattern for domain entities such as `SKI_EQUIPMENT`, `PET`, `LABORATORY`, `COURSE`, `PRODUCT`, or `VENUE`: choose a stable uppercase `ownerType`, create clear uppercase `slotName` values, and bind media by `ownerType + ownerId + slotName`.

## APIs

- `POST /api/files`: compatible legacy upload returning URL/path/id.
- `POST /api/media`: upload and create a media asset after owner/permission authorization.
- `GET /api/media`: administrative library list, optionally by owner.
- `GET /api/media/owned`: authenticated owner-scoped list for permitted business workflows.
- `GET /api/public/media`: public display list for public resources, banners, announcements, and forum posts.
- `PUT /api/media/{id}`: update metadata, order, owner, slot, cover flag.
- `DELETE /api/media/{id}`: delete metadata and file.

## Security

Upload validation includes:

- maximum file size
- MIME type allow-list for JPEG, PNG, WebP, GIF, and PDF where accepted
- extension allow-list and extension/MIME consistency
- generated safe filenames
- path traversal protection

Executable files are not allowed.

Generic media binding is permission checked:

- Resource media requires `RESOURCE_MANAGE`.
- Banner media requires `BANNER_MANAGE`.
- Announcement media requires `ANNOUNCEMENT_MANAGE`.
- Forum media requires the current user to own the post or have `FORUM_MODERATE`.
- Feedback media requires the current user to own the feedback request or have `FEEDBACK_MANAGE`.
- Avatar media requires the current user to own the account or have `USER_MANAGE`.
- Media Library access requires `MEDIA_MANAGE`.

`MEDIA_MANAGE` is for library administration. It is not required for a normal user to upload an avatar, forum image, or feedback screenshot through an authorized business workflow.

## Frontend Management

Reusable UI components:

- `MediaPlaceholder`
- `ImageUploader`
- `MediaGallery`
- `SortableMediaList`
- `EntityMediaEditor`

`EntityMediaEditor` is the business workflow pattern. Use it from normal entity pages/forms with an owner type, owner id, and slot name. It supports drag/drop upload, preview, replace for single slots, remove, and ordering for multiple slots. It can also queue selected files until a newly created entity receives an id.

The showcase route demonstrates the primitives, but normal business forms are the primary media workflow. Users should not copy `/uploads/...` URLs between pages.

## Deletion Behavior

Each upload creates one generated physical file for one `MediaAsset`. Deleting a `MediaAsset` removes the binding and deletes the file when no other `MediaAsset` references the same storage path. Deleting Resource, Banner, Announcement, or soft-deleting a Forum Post cleans up its associated media assets in the service layer.

## Customer Replacement Workflow

During conversion:

1. Keep placeholders until customer assets are available.
2. Replace media through upload components or seed URLs.
3. Preserve aspect ratios.
4. Add alt text.
5. Set cover image when an entity has a gallery.
6. Verify persistence after Docker restart.
