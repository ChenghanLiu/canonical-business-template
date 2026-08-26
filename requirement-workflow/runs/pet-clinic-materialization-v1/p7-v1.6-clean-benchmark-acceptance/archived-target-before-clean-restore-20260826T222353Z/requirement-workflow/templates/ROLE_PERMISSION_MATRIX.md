# ROLE_PERMISSION_MATRIX

Use capability permissions, not prose-only role descriptions.

## Scope Values

| Scope | Meaning |
| --- | --- |
| `OWN` | User can access only their own records. |
| `ASSIGNED` | User can access records assigned to them. |
| `DEPARTMENT` | User can access records in their organizational group. |
| `ALL` | User can access all records in the system. |

## Capability Matrix

| Capability | Description | ADMIN | Role 2 | Role 3 | Data Scope | Workflow Action? | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUTH_LOGIN | Sign in | yes | yes | yes | OWN | no | REQ-AUTH-001 |  |
| RESOURCE_READ | View resources | yes |  |  |  | no |  |  |
| RESOURCE_MANAGE | Create, edit, delete resources | yes | no | no | ALL | yes |  |  |

## Role Navigation Access

Navigation access is not enough for role isolation. Also complete `ROLE_SURFACE_MATRIX.md`.

| Navigation Group | Page / Route Concept | ADMIN | Role 2 | Role 3 | Public Read? | Transaction Actions Visible? | Requirement IDs | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OPERATIONS |  | yes |  |  |  |  |  |  |

## Admin Role Rule

ADMIN is not automatically a superset of business roles. Grant ADMIN management/audit/configuration capabilities, not customer/provider/service transaction actions, unless the normalized requirement explicitly says ADMIN performs that business workflow.

## Permission Conflicts Or Open Questions

| ID | Capability | Issue | Affected Roles | Status |
| --- | --- | --- | --- | --- |
| UNR-PERM-001 |  |  |  | UNRESOLVED |
