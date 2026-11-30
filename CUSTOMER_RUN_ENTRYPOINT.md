# Customer Run Entry Point

The supported operator command is:

```bash
./run-customer-demo.sh /absolute/path/to/customer-requirements.md
```

The shell entry point uses the validated managed Python 3.12+ runtime when it
is installed. `BLACKBOX_PYTHON` may explicitly select another interpreter, but
the wrapper fails before framework imports unless it is Python 3.12 or newer;
it never silently runs the incompatible macOS system Python.

The requirements file is the only required user input. Markdown and plain text
are accepted. The document should state the customer domain, actors, workflows,
business rules, data expectations, and any consequential constraints. Ordinary
demo-grade ambiguity is resolved by the native autonomy-first requirement flow;
material missing business truth may remain a human-required result.

The wrapper performs cheap checks for a readable, non-empty requirements file, a
safe fresh evidence directory, the approved customer root, the native graph, and
at least 10 GiB free disk space. It then invokes `canonical_runner.run`; it does
not reproduce requirement resolution, acceptance planning, generation, adapter,
acceptance, repair, delivery, or restore logic.

Optional operator controls:

The default production model is **GPT-5.6 Terra** (`gpt-5.6-terra`), verified in
the installed Codex model catalog. `CODEX_MODEL` is the single model override for
requirement resolution, semantic compilation, generation, adapter authoring, and
repair. For example, manually select Astra or return to the Terra default:

```bash
CODEX_MODEL=gpt-6-astra ./run-customer-demo.sh /absolute/path/to/customer-requirements.md
env -u CODEX_MODEL ./run-customer-demo.sh /absolute/path/to/customer-requirements.md
```

Selection is operator-controlled: no automatic escalation, routing, or fallback
to Astra or another model. Bounded retries retain the selected model, which is
recorded in provider receipts. Invalid/unavailable models fail closed; changing
models does not change acceptance standards or the two-round customer repair cap.

```bash
./run-customer-demo.sh /absolute/path/to/customer-requirements.md --name my-demo
./run-customer-demo.sh /absolute/path/to/customer-requirements.md --output /absolute/path/to/fresh-evidence --preflight-only
```

Normal runs create evidence at:
`requirement-workflow/runs/<name>-<UTC-timestamp>/`.
The generated customer project is created by the native pipeline at:
`$BLACKBOX_CUSTOMER_ROOT/<run-id>/customer`, defaulting to
`~/Developer/canonical-workflow-blackbox-customers/<run-id>/customer`.
Delivery and restore locations follow the existing configured roots and are
reported in `canonical-result.json` and the normal delivery receipts.

When complete, the wrapper prints the terminal status, customer workspace,
canonical result, and delivery receipt. The detailed Stage 2–7 evidence remains
in the run directory. The generated project's own README and native runtime
receipts provide its startup command, frontend/backend URLs, and demo accounts;
no credentials are stored in this repository.

Provider availability uses the native initial-attempt-plus-one-retry policy.
Transport failures preserve both receipts and stop that provider-dependent
capability after the bounded retry; semantic validation failures are not retried.
Such failures do not consume customer repair rounds. The current native runner
has no resume/import command for a partially materialized run: preserve its
evidence, verify frozen identities, and rerun the supported incomplete native
stage or start a fresh run as directed by the resulting receipt. Do not rerun
the whole pipeline blindly or splice old runtime evidence into a new aggregate.

This command is an operator convenience, not reliability-campaign evidence.
Historical campaign runs and the frozen reliability campaign remain untouched.
