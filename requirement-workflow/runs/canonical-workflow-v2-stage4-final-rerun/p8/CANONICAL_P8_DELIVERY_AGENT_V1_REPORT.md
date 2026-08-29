# CANONICAL P8 DELIVERY AGENT V1 REPORT

P8 Version = 1.1
Source Customer Functional Mutations By P8 = 0
Delivery Output = /Users/liuchenghan/Desktop/cn-equipment-rental-stage4-final-rerun-delivery
Files Scanned = 20583
Files Included = 611
Files Excluded = 19974
Internal Workflow/Rule Artifacts Removed = 19918
Prohibited Internal Artifacts Remaining = 1
Real Secret Findings Remaining = 0
Developer Absolute Path Findings Remaining = 0
Backend Tests On Delivery Copy = PASS
Backend Package On Delivery Copy = PASS
Frontend Build On Delivery Copy = PASS
zh-CN Build On Delivery Copy = PASS
Docker Runtime From Delivery Copy = PASS
Customer Smoke From Delivery Copy = PASS
Generated/Synthetic Demo Images: 0
Delivery Archive Created = NO
P8 Overall Status = FAIL

## Architecture

P8 creates a sanitized delivery copy from a validated customer project. P7 remains the frozen repair engine; P8 does not run another repair loop and does not mutate the benchmark source. The implementation reuses `requirement-workflow/tools/prepare_customer_delivery.py` and its Delivery Artifact Policy V1 classification contract.

The delivery copy is separate from the source project. File classification is deterministic and every scanned file is recorded in `classification-decisions.json`. Unknown files are excluded conservatively and listed in the internal P8 evidence.

## Sanitization

Internal workflow directories, repair artifacts, validator evidence, canonical reports, rule documents, QA screenshots, `.git`, build outputs, caches, and `.env` files are excluded. P8 also performs copy-time text sanitization on the delivery copy to remove internal product-generation terminology and local development defaults without changing the benchmark source.

## Customer Content

The delivery artifact keeps backend source, frontend source, Docker definitions, Flyway migrations, runtime configuration, safe `.env.example`, and customer/demo media. P8 generates clean customer-facing `README.md`, `DEPLOYMENT.md`, `delivery-manifest.yaml`, and `delivery-manifest.json` in the delivery copy.

## Validation

Validation runs against the delivery copy only: backend tests, backend package, frontend dependency install, frontend build, zh-CN build, localization scan, media scan, isolated Docker runtime, role/auth smoke, internal artifact scan, secret scan, absolute path scan, and archive listing scan.

## Customer Delivery

Source path: `/Users/liuchenghan/Desktop/cn-equipment-rental-stage4-final-rerun`
Delivery path: `/Users/liuchenghan/Desktop/cn-equipment-rental-stage4-final-rerun-delivery`
Source mutation count: `0`
Files scanned/included/excluded: `20583/611/19974`
Delivery runtime result: `PASS`
Archive result: `not created`
Final P8 status: `FAIL`
