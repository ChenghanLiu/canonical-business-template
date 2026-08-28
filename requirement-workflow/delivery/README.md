# P8 Delivery Agent

P8 prepares a sanitized customer source delivery copy from a validated customer
project. It does not mutate the source project and does not run customer repair.

The agent reuses `requirement-workflow/tools/prepare_customer_delivery.py` for
the existing Delivery Artifact Policy V1 classification gate, then adds P8
delivery manifest generation, customer-facing documentation, copy-time identity
sanitization, delivery-copy build/runtime validation, and archive scanning.

Typical usage:

```bash
python3 requirement-workflow/delivery/delivery_agent.py \
  --source-project /path/to/customer-source \
  --delivery-output /path/to/customer-delivery \
  --output-dir requirement-workflow/runs/<run-id>/p8-v1-delivery
```
