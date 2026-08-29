# Canonical P8 Delivery Boundary Architecture

## Decision
Use a split model: internal P8 evidence is separate from the portable customer delivery manifest. The customer archive must contain no framework/operator provenance, local filesystem paths, run evidence, or internal sanitizer diagnostics.

## Final Payload Boundary
The final payload root is the customer delivery directory. It contains customer source, customer runtime config, customer docs, customer assets, safe `.env.example`, and a portable manifest. It does not contain `requirement-workflow`, P8 result artifacts, raw sanitizer reports, validation output tails, source roots, or local archive paths.

## Internal Evidence Boundary
P8 run evidence lives under `requirement-workflow/runs/<run>/p8/`. It can retain absolute paths, framework root, source customer root, raw classifications, sanitizer findings, validation commands, output tails, payload identity, and archive path for audit and replay authorization.

## Portable Manifest V2 Shape
- `deliveryManifestVersion`
- `product` with customer-safe identity and optional primary language
- `generator` with portable name/version only
- `artifactInventory` with relative paths and hashes, or compact count/digest
- `runtime` requirements and portable commands
- `configuration` including `.env.example` policy and `realEnvIncluded=false`
- `integrity` with payload digest and file count

## Scan And Archive Order
Generate all customer-delivery metadata before final scanning. Scan the exact payload that will be archived. Freeze the payload identity. Archive that exact verified tree. Verify the archive contains no `.env`, internal workflow artifacts, developer paths, or prohibited internal terminology.

## Version Recommendation
Prefer P8 V2.0 because the delivered manifest contract changes from dual-purpose evidence to customer-safe package metadata. If the repository insists on incremental phase versions, implement as P8 V1.3 but treat the manifest boundary as a contract change.

## Next Action
IMPLEMENT_P8_PORTABLE_DELIVERY_BOUNDARY

CANONICAL WORKFLOW V2 P8 DELIVERY BOUNDARY REASSESSMENT COMPLETE
