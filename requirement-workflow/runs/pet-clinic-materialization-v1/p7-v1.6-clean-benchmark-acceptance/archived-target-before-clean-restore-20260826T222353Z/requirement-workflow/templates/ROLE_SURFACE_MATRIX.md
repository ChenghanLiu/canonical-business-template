# ROLE_SURFACE_MATRIX

Purpose: prevent role-specific business surfaces from leaking to unrelated roles.

Important rule:

```text
ADMIN != BUSINESS ROLE SUPERSET
NO CAPABILITY -> NO SURFACE
```

An administrator may manage, inspect, configure, and audit the system without being a customer/member, provider/coach, or service actor. Do not grant business-role transaction surfaces to ADMIN unless the normalized requirement explicitly says ADMIN performs that business action.

If a role has no capability for a surface, the route, navigation item, page section, tab, CTA, and form must be absent or blocked. Leaving a visible but unusable control is a `DEAD_SURFACE` defect.

## Surface Matrix

Use actual normalized roles as columns.

| Surface / Module / Action | Public Read? | Role 1 | Role 2 | Role 3 | ADMIN | Navigation Visibility | Route Access | Page Access | Action Visibility | API Permission | Data Scope | Business Operation Permission | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `[catalog browse]` | yes | YES | PUBLIC_ONLY | PUBLIC_ONLY | PUBLIC_ONLY |  |  |  | no transaction CTA outside actor role |  |  |  |  |  |
| `[role-specific transaction]` | no | YES | NO | NO | NO unless explicit |  |  |  |  |  | OWN/ASSIGNED/ALL |  |  |  |

## Six-Layer Role Isolation

A role restriction must be enforced consistently across six layers:

1. Navigation
2. Route
3. Page
4. Visible action / CTA
5. API
6. Business operation/service validation

A role-isolated feature is incomplete if only one layer is protected.

## Public Read Vs Role-Specific Transaction

Public read access means a role may view general information. It does not imply access to transaction controls.

Example:

| Surface | MEMBER | COACH | CUSTOMER_SERVICE | ADMIN |
| --- | --- | --- | --- | --- |
| Equipment browse | YES | PUBLIC_ONLY | PUBLIC_ONLY | PUBLIC_ONLY |
| Rent equipment | YES | NO | NO | NO unless explicit |
| Coach workspace | NO | YES | NO | NO |
| Rental processing | NO | NO | CUSTOMER_SERVICE | NO unless explicit |

## Role-Specific Landing Behavior

| Role | Landing Experience |
| --- | --- |
| Anonymous | Customer discovery |
| Customer/member | Discovery plus personal activity |
| Provider/coach | Personal workspace / schedule / tasks |
| Service/operations staff | Operational workspace |
| Admin | Management or executive dashboard |

Do not send all authenticated roles to the same generic account/dashboard.

## Role Surface Isolation Gate

Fail readiness if:

- unrelated roles see business-role-specific navigation
- unrelated roles can open role-specific pages by URL
- role-specific CTAs appear to the wrong role
- APIs accept the wrong business actor
- ADMIN can execute unrelated consumer/provider/service actions without explicit requirement
- `DEAD_SURFACE`: controls, tabs, route links, or forms are visible to a role that cannot complete the business action
- UI permissions, route meta, API permissions, and business service validation disagree
