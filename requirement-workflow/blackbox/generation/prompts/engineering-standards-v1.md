# Engineering Standards V1

Implement production-shaped behavior for required workflows.

- Use real persistence for stateful customer workflows.
- Ensure frontend actions call real backend behavior.
- Validate important inputs and state transitions.
- Implement authentication when requirements imply account identity.
- Implement authorization when requirements imply actor-specific permissions.
- Keep source structure maintainable and understandable.
- Handle loading, empty, error, disabled, and unauthorized states.
- Keep runtime configuration production-like, with environment templates where needed.
- Do not commit secrets or machine-local credentials.
- Provide buildable backend and frontend projects when those surfaces exist.
- Provide container or startup instructions sufficient for independent runtime verification.
- Keep logs and errors useful enough for follow-up repair.

These standards intentionally do not require Java package names, DTO names, controller layouts, response wrappers, database table names, frontend source organization, or component names.
