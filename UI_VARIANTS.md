# UI Variants

This document defines a controlled archetype taxonomy. It does not mean every listed archetype already exists as runtime code.

Use existing runtime variants first. Proposed variants are candidates for future reusable implementation when a customer conversion genuinely needs them.

## Brand Presets

| Preset | Intended Use | Personality |
| --- | --- | --- |
| `professional` | laboratory, institutional, enterprise | restrained, precise, blue/neutral, compact |
| `outdoor` | ski, travel, sports, recreation | image-forward, confident, larger type, comfortable |
| `warm` | pet, community, family/lifestyle | softer, friendlier, rounded |
| `natural` | agriculture, environmental, rural systems | calm, natural, content-oriented |
| `premium` | wine, premium goods, boutique services | high whitespace, restrained luxury, editorial |
| `minimal` | SaaS, technical services, neutral platforms | clean, modern, adaptable |

## Navigation Variants

| Variant | Use |
| --- | --- |
| `mega_overlay` | Default. Clean header with hidden structured navigation. |
| `sidebar_legacy` | Reserved for customers who explicitly need a permanent operational sidebar. |

## Home Variants

| Variant | Status | Best For |
| --- | --- | --- |
| `hero_marketplace` | exists | rentals, commerce, tourism, equipment |
| `service_hub` | exists | campus, dormitory, booking, community services |
| `content_discovery` | exists | agriculture, pets, information/community |
| `portal_dashboard` | exists | laboratory, institutional, semi-internal |
| `split_hero` | proposed | balanced copy/media product entry |
| `full_bleed_hero` | proposed | visually immersive destinations/events |
| `marketplace_hero` | proposed | commerce/rental discovery with featured items |
| `search_hero` | proposed | search-first catalogs and directories |
| `editorial_hero` | proposed | content-rich or premium storytelling domains |
| `destination_home` | proposed | tourism, resorts, venues, campus destinations |

## Listing Variants

| Variant | Status | Best For |
| --- | --- | --- |
| `marketplace_grid` | exists | visual items with price/rate, availability, CTA |
| `compact_cards` | exists | service or information-heavy systems |
| `data_list` | exists | institutional/professional records |
| `visual_catalog` | proposed | image-led browsable catalogs |
| `dense_catalog` | proposed | high-SKU operational catalogs |
| `editorial_feed` | proposed | story/content/community feeds |
| `search_first` | proposed | directories where search is the primary behavior |

Every listing must keep search, filters, loading, empty, error, and pagination.

## Detail Variants

| Variant | Status | Best For |
| --- | --- | --- |
| `commerce_detail` | exists | products, rentals, tickets, paid resources |
| `service_detail` | exists | coaches, appointments, rooms, facilities |
| `information_detail` | exists | announcements, agricultural info, lab info |
| `commerce_gallery` | proposed | gallery-first product/equipment/rental detail |
| `booking_detail` | proposed | availability-first booking workflows |
| `service_profile` | proposed | providers, coaches, staff, profiles |
| `content_detail` | proposed | articles, notices, knowledge pages |
| `facility_detail` | proposed | rooms, venues, fields, facilities |

## User Center Variants

| Variant | Use |
| --- | --- |
| `account_hub` | card-based identity, wallet, activity, shortcuts |
| `sidebar_account` | contextual account navigation for profile/security/activity |
| `activity_hub` | proposed: activity/order-first account center |
| `contextual_sidebar` | proposed: deeper account areas with local navigation |

## Dashboard Variants

| Variant | Status | Focus |
| --- | --- | --- |
| `analytics` | exists | KPI cards, trends, distributions, revenue/activity |
| `operations` | exists | pending work, alerts, status, overdue/problem items |
| `workload` | proposed | staff/provider schedules, completion, queues |
| `monitoring` | proposed | live health/status/sensor or availability states |

## Density

| Density | Use |
| --- | --- |
| `comfortable` | public/customer flows, image-forward experiences |
| `compact` | institutional management, dense operational screens |

## Controlled Variation Guidance

Use four UI freedom layers:

| Layer | Scope | Freedom |
| --- | --- | --- |
| A. Design System Foundation | spacing, typography hierarchy, controls, forms, modals, states, accessibility, responsiveness | LOW |
| B. Component / Archetype Selection | homepage/listing/detail/account/dashboard choices | MEDIUM |
| C. Page Composition | section order, prominence, rhythm, media/card/information density | MEDIUM-HIGH |
| D. Brand / Domain Expression | palette, imagery, copy, visual personality, ratios, whitespace personality | HIGH |

Do not create redundant variants differing only by tiny spacing. Variation should be domain-driven and recorded in `productization/VISUAL_DIRECTION.md`, `productization/PAGE_COMPOSITION_SPEC.md`, and `productization/UI_VARIATION_REVIEW.md`.
