# TEMPLATE_FIT_REPORT

Classify how each normalized requirement fits the Golden Master.

## Fit Classifications

| Classification | Meaning |
| --- | --- |
| `REUSE_UNCHANGED` | Existing Golden Master behavior can be used as-is. |
| `REUSE_WITH_CONFIGURATION` | Existing behavior fits after settings/content/seed/profile changes. |
| `REUSE_WITH_DOMAIN_ADAPTATION` | Existing module pattern fits but needs customer-domain naming/data adaptation. |
| `REQUIRES_NEW_CUSTOMER_LOGIC` | Customer-specific logic must be added in implementation stage. |
| `REQUIRES_TEMPLATE_EXTENSION` | Golden Master should gain reusable capability. |
| `OUT_OF_SCOPE` | Requirement should not be implemented in this conversion. |

## Requirement Fit

| Requirement ID | Requirement | Fit | Existing Module / File Area | Risk | Notes |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  | LOW / MEDIUM / HIGH |  |

## Customer-Facing Abstraction Risk

Use this table when a Golden Master capability is reused internally but must be renamed or hidden in customer UI.

| Customer concept | Reused Golden capability | Internal mapping allowed? | Customer-facing term required | Leak risk | Productization artifact |
| --- | --- | --- | --- | --- | --- |
|  |  | yes/no |  | LOW / MEDIUM / HIGH | `productization/DOMAIN_TERMINOLOGY_MAP.md` |

## Overall Risk

| Area | Risk | Reason | Mitigation |
| --- | --- | --- | --- |
|  | LOW / MEDIUM / HIGH |  |  |
