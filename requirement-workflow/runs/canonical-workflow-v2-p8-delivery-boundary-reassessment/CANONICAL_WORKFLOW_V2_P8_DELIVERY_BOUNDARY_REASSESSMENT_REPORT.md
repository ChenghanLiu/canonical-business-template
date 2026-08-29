# Canonical Workflow V2 P8 Delivery Boundary Reassessment Report

## Summary
Yes: current P8 conflates internal framework/operator evidence with portable customer delivery metadata. The repeated failures are structural, not a need for another field-level sanitizer patch. The recommended model is a split boundary: internal delivery evidence stays under the P8 run directory, while the customer payload contains only a minimal portable manifest.

## Required Exact Lines
Architecture Task = P8_DELIVERY_BOUNDARY_REASSESSMENT
Mode = READ_ONLY_DESIGN
P8 Modified = NO
Customer Functional Source Changes = 0
Additional P8 Replays Executed = 0
Additional Full Pipeline Runs Executed = 0
Current P8 Manifest Contains Internal Provenance = YES
Current P8 Manifest Contains Developer Absolute Paths = YES
Current P8 Manifest Is Dual-Purpose = YES
Internal Framework Evidence Belongs In Customer Delivery = NO
Customer Delivery Manifest Must Be Portable = YES
Final Payload Must Be Verified After All Delivery Metadata Generation = YES
Archive Input Must Equal Verified Final Payload = YES
Framework Absolute Paths Allowed In Portable Delivery Manifest = NO
Developer Absolute Paths Allowed In Portable Delivery Manifest = NO
Internal Run Evidence Delivered To Customer = NO
Recommended Delivery Model = A
Primary Root Cause = INTERNAL_AND_CUSTOMER_EVIDENCE_CONFLATION
Architectural Owner = MULTIPLE_P8_COMPONENTS
Current P8 Patch-Hell Risk = HIGH
Target Architecture Patch-Hell Risk = LOW
P8-Only Replay Valid After Bounded Implementation = YES
Recommended Next Action = IMPLEMENT_P8_PORTABLE_DELIVERY_BOUNDARY
Confidence = HIGH

## Recommended Model
Recommended Delivery Model = A / SPLIT_INTERNAL_EVIDENCE_AND_PORTABLE_DELIVERY_MANIFEST

Internal evidence belongs in `requirement-workflow/runs/<run>/p8/` and may contain local paths, full sanitizer findings, framework provenance, validation output, source roots, P5/P6 references, and archive paths. It is never shipped.

The portable customer manifest belongs inside the final delivery payload and contains only customer-safe relative/logical metadata: product identity, generator name/version, relative artifact inventory or digest, runtime/config policy, and safe setup metadata.

## Boundary
1. Accepted customer tree
2. Delivery staging
3. Customer-safe transformations
4. Portable manifest generation
5. Final payload scan over all intended archive contents, including manifest
6. Payload freeze by file-list/content digest
7. Archive exact verified payload
8. Archive verification

## Why Not One More Patch
One-manifest sanitization is structurally fragile because every new internal evidence field must be individually transformed before shipping. The V1.2 replay proved that fixing the SQL comment and some manifest fields simply revealed another internal metadata leak in the same shipped artifact.

## Future Task
Recommended Next Action = IMPLEMENT_P8_PORTABLE_DELIVERY_BOUNDARY

CANONICAL WORKFLOW V2 P8 DELIVERY BOUNDARY REASSESSMENT COMPLETE
