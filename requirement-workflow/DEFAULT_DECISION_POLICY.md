# Default Decision Policy

Requirement Compiler v1.1 assumes Golden Master conversions are `DEMO_SHOWCASE` systems unless an explicit customer requirement or project override says otherwise.

These systems are demo, showcase, academic, and local-delivery systems by default. They should favor complete demonstrable business logic, visually convincing workflows, persistent local data, internally consistent state transitions, and realistic UI behavior over production infrastructure that the customer did not explicitly request.

## Decision Precedence

Use this order. A lower layer must never override a higher layer.

```text
Explicit Customer Requirement
        ↓
Explicit Project Override
        ↓
Default Decision Policy
        ↓
Golden Master Existing Capability
        ↓
Simple Safe Assumption
        ↓
Human Decision Required
```

## Status Vocabulary

| Status | Meaning |
| --- | --- |
| `REQUIRED` | Direct customer fact or unavoidable requirement. |
| `ASSUMED` | Explicit assumption not covered by a reusable policy. |
| `ASSUMED_BY_POLICY` | Ambiguity safely resolved by this policy. |
| `OPTIONAL` | Non-mandatory capability. |
| `UNRESOLVED` | Missing detail that remains open but may not block implementation. |
| `HUMAN_DECISION_REQUIRED` | Missing or conflicting decision that materially affects implementation readiness. |
| `CONFLICT` | Contradictory source statements. |
| `IMPLEMENTATION_DEVIATION_BY_POLICY` | Documented deviation from a soft technical preference in favor of Golden Master capability. |

## System Mode

Default:

```yaml
systemMode: DEMO_SHOWCASE
```

Do not infer production mode from words such as payment, recharge, QR code, SMS, email, concurrency, security, or deployment.

A future project may explicitly request:

```yaml
systemMode: PRODUCTION
```

or override one capability:

```yaml
paymentMode: REAL
```

## Payment

Default:

```yaml
paymentMode: DEMO_INTERNAL_WALLET
```

Use this when requirements mention payment, online payment, recharge, refund, deposit, or account balance without naming a real provider.

Expected behavior:

- persistent wallet balance
- recharge simulation
- debit
- refund
- deposit charge/refund
- transaction ledger
- business references
- timestamps
- transaction types and statuses

Do not integrate Stripe, PayPal, Alipay, WeChat Pay, banking APIs, or real card processing unless explicitly required.

## QR / Barcode

Default:

```yaml
credentialMode: DISPLAY_ONLY_CREDENTIAL
```

Use this when QR or barcode is requested without scanner/check-in requirements.

Expected behavior:

- generate a valid QR/barcode representation
- display it on the relevant order/ticket page
- encode an internal ticket/order identifier or safe demo payload
- allow demonstration of the credential

Do not implement scanner hardware, camera scanning, gate integration, validation terminals, or anti-fraud infrastructure unless explicitly required.

## Media

Default:

```yaml
storageMode: LOCAL_DOCKER_PERSISTENT_UPLOAD
```

Use the Golden Master `MediaAsset` architecture for images/files.

Expected behavior:

- authorized upload
- preview
- replace/remove
- cover/gallery/attachment slots
- Docker persistent uploads volume
- placeholder-first UI

Do not require S3, CDN, cloud object storage, or external DAM unless explicitly requested.

## Email / SMS / Notifications

Default:

```yaml
notificationMode: IN_APP_NOTIFICATION_OR_STATUS
```

If the requirement vaguely says notification, reminder, message, or notify user, satisfy it through page/account-center status visibility or in-app notification patterns unless a real provider is explicitly required.

Do not introduce real SMS, email, or push providers by default.

## Authentication

Default:

```yaml
authMode: GOLDEN_MASTER_AUTH
```

Reuse Golden Master username/password authentication, BCrypt, JWT, capability-based RBAC, and database-backed roles/permissions.

Do not introduce OAuth, SSO, MFA, social login, or external identity providers without explicit requirement.

## Roles

Customer business roles remain distinct when their workflows differ. Reuse the Golden Master RBAC engine, but configure customer-specific roles and permissions.

Do not collapse roles such as `CUSTOMER_SERVICE` and `COACH` into a generic staff role when their responsibilities differ.

## Deployment

Default:

```yaml
deploymentMode: LOCAL_DOCKER_COMPOSE
```

Expected delivery:

- source code included
- Docker Compose
- MySQL
- backend container
- frontend/Nginx container
- persistent DB volume
- persistent uploads volume
- local machine startup

Do not introduce Kubernetes, cloud infrastructure, or load balancers unless explicitly requested.

## Performance

Academic/demo requirements such as response time <= 2 seconds or 100 concurrent users should be satisfied proportionally through:

- sensible indexes
- pagination
- bounded queries
- basic validation
- avoiding obvious N+1 query problems
- reasonable frontend loading behavior

Do not introduce Redis, Kafka, distributed caches, load balancers, microservices, or message queues solely because of generic performance wording.

## Business Complexity

When advanced business rules are omitted, choose the simplest logic that:

1. satisfies the explicit requirement
2. produces a complete demonstrable workflow
3. does not contradict customer wording
4. maximizes Golden Master reuse
5. remains easy to explain in a demo or academic presentation

Do not invent sophisticated commercial rules.

## Refunds

If a requirement explicitly says cancel -> refund but gives no partial refund or fee rules, default to:

```yaml
refundMode: FULL_DEMO_REFUND
```

Record this as `ASSUMED_BY_POLICY`, unless another source statement contradicts it.

If the requirement explicitly says staff manually determines the refund amount, preserve that behavior instead.

## Technical Stack Preferences

Classify alternative stack mentions carefully.

| Classification | Meaning | Result |
| --- | --- | --- |
| `HARD_TECHNICAL_CONSTRAINT` | Customer explicitly requires the named technology and will inspect delivery against it | `HUMAN_DECISION_REQUIRED` or `TEMPLATE_VARIANT_REQUIRED` |
| `SOFT_TECHNICAL_PREFERENCE` | Technology appears descriptively, and Golden Master capability satisfies the same purpose | Prefer Golden Master and record `IMPLEMENTATION_DEVIATION_BY_POLICY` |

Do not rewrite the Golden Master merely because a generic academic requirement names an alternative implementation technology.

## Human Decision Budget

The compiler should minimize questions without hiding ambiguity.

For a normal demo/customer system, aim for:

```text
0-3 genuinely necessary human decisions
```

Escalate only unresolved decisions that materially affect fundamental domain model, incompatible role ownership, mutually exclusive workflow behavior, major database architecture, explicitly mandatory technology, customer-visible functionality that cannot safely be inferred, or contradictory requirements with materially different implementation outcomes.
