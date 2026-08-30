# Canonical Workflow V2 Baseline Architecture

Baseline ID = canonical-workflow-v2-generalization-baseline
Architecture = SOFT_SEMANTIC_FRONTEND_HARD_VERIFIED_BACKEND
Baseline Status = FROZEN

```text
RAW REQUIREMENTS
        ↓
SEMANTIC BLUEPRINT V1
        ↓
BLUEPRINT VALIDATOR
        ↓
ADAPTER V2
        ↓
P4 GENERIC BLUEPRINT MATERIALIZER
        ↓
P5 BLUEPRINT-AWARE VALIDATION
        ↓
P6 BLUEPRINT-AWARE BROWSER QA
        ↓
P7 V1.16 BOUNDED REPAIR IF ELIGIBLE
        ↓
P8 V2.0 PORTABLE DELIVERY
        ↓
VERIFIED ARCHIVE
```

## Invariants

- Raw requirements remain authoritative.
- Semantic Blueprint owns open-world semantic interpretation.
- No domain-specific framework rules are added during normal generation.
- P4 consumes generic Blueprint semantics for roles, navigation, workflows, relationships, dashboard, localization, demo data, and portable customer materialization.
- P5 validates implementation fidelity with capability-level, role-fidelity, workflow-fidelity, contract-normalized, fail-closed checks.
- P6 validates runtime/browser fidelity with required/optional context distinction and fail-closed malformed evidence handling.
- P7 performs bounded, ownership-aware CUSTOMER_CODE repair only; max repair rounds is 2 and a third round is forbidden.
- P8 keeps internal evidence separate from portable customer delivery.
- Legacy P1/P2/P3 is retained only as LEGACY_COMPATIBILITY_PATH, not the preferred V2 semantic path.

Agentic Materialization Required Now = NO
Deterministic P4 Viability = CONTINUE
Patch-Hell Threshold Reached = NO
P7 Max Repair Rounds = 2
P8 Portable Delivery Boundary = 2.0
Legacy P1/P2/P3 Preferred For New Generation = NO
Legacy P1/P2/P3 Removed = NO
