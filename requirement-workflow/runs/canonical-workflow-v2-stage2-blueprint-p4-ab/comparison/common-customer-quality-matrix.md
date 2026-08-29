| Dimension | Raw Requirement | Legacy Result | Blueprint Result | Winner | Evidence |
| --- | --- | --- | --- | --- | --- |
| Product Language | zh-CN customer-facing product language | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Legacy stopped at P2; Blueprint P4 wrote 0 runtime files. |
| Roles | 客户, 运营员工, 经理, 管理员 | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint semantic roles exist but P4 role materialization failed; legacy no P4. |
| Equipment Module | equipment inventory/details/status/image | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No customer source materialized in either path. |
| Rental Application | customer rental request submission and review | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains source semantics; P4 failed before writing files. |
| Rental Order | approved applications form rental orders | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated order model/page/source available. |
| Return Workflow | customer return request and operations handling | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains return-like details; P4 did not materialize them. |
| Maintenance | maintenance entity, fields, statuses, actions, relationship | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint contains maintenance-like details; P4 did not materialize them. |
| Customer Management | customer profile and management | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated customer management source available. |
| Dashboard | manager/admin overview and metrics | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint selected dashboard hints; no runtime files written. |
| Notification/Announcement | notifications and announcements | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint source contains notification-like details; no P4 output. |
| Role-Based Navigation | role scoped navigation | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint has navigation records; P4 role materialization failed. |
| Search/Filter UX | keyword/status/category filters | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | No generated UI available. |
| Chinese Demo Data | Chinese demo/showcase data | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | P4 failed before seed/demo materialization. |
| Demo/Non-Production Policy | demo-only payment/settlement policy | NOT_MATERIALIZED | NOT_MATERIALIZED | TIE | Blueprint cross-cutting preserved; no P4 runtime output. |
