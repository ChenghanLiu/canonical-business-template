# Codex Workflow Model

`CODEX_MODEL` is the single operator-controlled workflow model override. When unset,
the shared command builder selects **GPT-5.6 Terra**, CLI identifier `gpt-5.6-terra`,
verified against the installed Codex 0.154.0 account model catalog.

```bash
# Manual override for the entire provider-backed lifecycle:
CODEX_MODEL=gpt-6-astra ./run-customer-demo.sh /absolute/path/to/requirements.md
# Return to the default Terra selection:
env -u CODEX_MODEL ./run-customer-demo.sh /absolute/path/to/requirements.md
```

There is no automatic escalation, task-based routing, cheap-first policy, or
fallback to Astra or any other model. These commands start real runs; configuration
tests do not execute them.

The builder always passes an explicit `codex exec --model` argument. Requirement
resolution, semantic compilation (including bounded coverage correction), customer
generation, run-local acceptance-adapter authoring, and customer repair all use
this builder. Attempt and aggregate receipts record the command-selected `model`;
no receipt reselects it after execution. A user-level model preference is not
inherited by these workflow calls. Global Codex settings are not modified.

Malformed identifiers and Spark selections are rejected. When the installed CLI model catalog exists at `$CODEX_HOME/models_cache.json` (default `~/.codex/models_cache.json`), the selected identifier must be a listed model. A malformed catalog fails clearly. If the catalog is absent, the explicit selection is still passed unchanged and the CLI remains the authority on account availability. A CLI rejection or provider failure is preserved; there is no alternate-model cascade or Spark fallback.

Managed ChatGPT authentication and exact workspace-write confinement remain unchanged. No API key is introduced. Model selection does not change requirements, prompts, acceptance criteria, repair budgets, or delivery gates.

Failed Stage-1 invocations retain `PROVIDER` ownership through downstream artifact
dependency reports. Invocation failure does not prove an internal compiler defect,
does not consume customer repair, and cannot produce invented semantics. Protected
input mutation remains a framework integrity failure even if the invocation also
times out. Timeout stdout/stderr are normalized to text at the shared provider
boundary so every consumer can preserve a JSON receipt.

## Bounded Availability Retry

The shared generation/resolution/adapter/repair provider boundary permits exactly
one retry after genuine stream, transport or timeout failure: at most two attempts.
Each attempt uses the same command, model, prompt bytes, source snapshot and semantic
contract. Failed partial output is preserved in a separate attempt directory before
the provider-writable root is restored to its entry snapshot. Every attempt has its
own receipt, prompt/source hashes, stdout/stderr, duration and ownership. Protected
input mutation or workspace escape stops immediately without retry.

Successful process output still passes the original deterministic validators.
Invalid JSON, schema/identity failures and semantic rejection are not availability
retries. Missing CLI/auth/model configuration is not retried as a stream failure.
No incomplete output is accepted. Exhausted availability remains PROVIDER or
ENVIRONMENT, with human intervention required; unrelated pipeline capabilities
may proceed only when their prerequisites remain valid. A failed provider attempt
does not consume a customer repair round. A failed transport attempt followed by
a successful retry and real revalidation uses one logical customer round, not two.

Stage-2 demo content and the bounded post-provider web-asset acquisition contract
are documented in [Demo Content And Web Assets](../DEMO_CONTENT_AND_ASSETS.md).

## Structured Final Responses

Requirement resolution uses the installed CLI's `--output-schema` and
`--output-last-message`. This constrains the final response, not tool-written files
or CLI JSONL events. The host requires that final response and strictly validates
it before materializing `requirements-resolution.json`; there is no file/stdout
fallback or implicit schema disabling. Every attempt records the schema SHA-256,
which is protected alongside the prompt across the existing one transport retry.

Semantic compilation/correction retains its existing file-producing contract:
sparse multi-source quote maps cannot be expressed directly in the supported strict
schema subset without changing their representation. It is not advertised as
schema-constrained. Whole-app generation, code bindings and customer repair likewise
retain their current file/code contracts. See [Structured Output](STRUCTURED_OUTPUT.md)
for capability evidence, scope, compatibility and schema inventory.
