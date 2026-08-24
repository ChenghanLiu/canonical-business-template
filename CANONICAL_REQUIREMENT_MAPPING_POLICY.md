# Canonical Requirement Mapping Policy

Customer status differs: keep the canonical backend status and map customer-facing labels.

Customer wording differs: preserve customer-facing wording in navigation, forms, CTAs, messages, and public copy.

Workflow is slightly more complex: simplify only when demo semantics remain honest.

Canonical module nearly fits: use a typed domain extension.

Canonical module cannot represent essential behavior: mark `CANONICAL_ESCAPE_REQUIRED` and choose one of: small customer-specific module, typed extension, canonical module extension, or human decision.

Customer requests production integration but the project remains demo-showcase: implement display/demo behavior unless the requirement explicitly overrides demo mode.

Do not silently ignore explicit requirements because they do not fit the canonical model.

