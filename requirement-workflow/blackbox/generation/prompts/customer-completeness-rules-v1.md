# Customer Completeness Rules V1

The generated application must feel like a finished customer system.

- Required records can be created, read, updated, deleted, submitted, approved, rejected, assigned, booked, paid, uploaded, or otherwise acted on when the requirements say so.
- Stateful changes survive refresh and are observable through another read path.
- Actor-specific surfaces show only appropriate actions.
- Negative cases reject invalid, unauthorized, duplicate, unavailable, or insufficient-resource operations.
- Core workflows have confirmation, failure, and recovery paths.
- Customer-facing text uses domain language from the requirements.
- Demo or seed data may support testing, but must not replace required production behavior.
