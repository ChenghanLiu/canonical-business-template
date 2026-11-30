# Codex Provider

`factory/provider.py` launches the installed `codex exec`. `codex_agents.py`
implements Builder, Fixer and the opt-in Product Finisher. The procedural runner alone controls
builds, smoke selection, repair count and final status. No V1 code is imported.

## Invocation

Default model: `gpt-6.1-sol`. `CODEX_MODEL` overrides it for all roles. The same
provider configuration is shared, with separate role receipt lists. There is no
automatic model choice/fallback, escalation, or model blacklist. CLI availability/auth/model errors fail visibly.
The native runner accepts `--codex-transport auto|https` (default `auto`).
`https` selects the existing run-local Responses HTTPS configuration, disabling
WebSockets for the shared Builder/Fixer/Screenshot-Guided/Product Finisher provider.
For example, append `--codex-transport https` to a `--provider codex` invocation.
Visual-First Builder passes all validated references through the same native repeated
`--image` mechanism used by explicit existing-source maintenance; image input is allowed
only for Builder and the presentation role, not a new agent.
This does not change model selection, saved authentication, receipt validation,
timeouts, retries, or global Codex configuration. Existing-source execution still
skips Builder and revalidates the copied source before optional UI stages.
Use saved ChatGPT CLI authentication; inherited API-key/secret environment
variables are not forwarded. No auth files are read/copied by V2.

Executable resolution is deterministic: an explicit `CodexProvider(executable=...)`
is authoritative; otherwise use an executable `codex` from PATH, then on macOS try
`/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex`, then the legacy
`/Applications/ChatGPT.app/Contents/Resources/codex`. Non-executable files are skipped.
The preferred bundled CLI wrapper delegates to its own app binary, so a separate
app-binary fallback is unnecessary. Paths are resolved absolutely in receipts.
Missing executables fail CLI preflight before Builder/run creation, or fail before
spawn with a clear receipt for a direct provider call. Existing-source Codex runs
use the same precheck for Fixer; provider-free runs do not require Codex.
There is no recursive filesystem search, PATH mutation, interactive shell dependency,
or silent fallback from a broken explicit executable selection.

Prompts go to stdin. CLI JSON events go to captured stdout. Both agents receive
the complete original requirements and deterministic flat source checklist.
There is no Planner, plan schema, generated semantic representation, or semantic
retry. Normal execution makes one Builder invocation, then zero to two Fixer
invocations only for failing executed tests. The low-level optional schema flag
is retained for the installed-CLI pre-inference compatibility test; neither
production agent uses it.
Builder/Fixer completion only means the CLI completed a turn, never app PASS.

Each Builder/Fixer logical invocation has at most two V2 CLI process attempts, with the same
model and workspace.
Only explicit provider error events/stderr indicating transient connection or
availability errors permit retry. Unsupported models, auth/quota/rate limits,
schema failures, agent prose and tool output do not. Do not configure
`model_providers.openai.*`: built-in provider IDs are reserved, and earlier CLI
compatibility checks rejected those overrides before inference. Current bundled
CLI 0.159.0 accepts V2's existing flags/configuration through its provider-free
missing-schema parser check. No retry config overrides are added. V2's attempt limit does not
claim to count/disable the built-in CLI's internal HTTP/stream reconnects; those
remain CLI-managed. No replacement provider or model router is introduced.
A fixed wall-clock timeout (Builder 3600 seconds, Fixer/Finisher 1800 seconds by default)
terminates/reaps the process group and fails without blind retry: it could be a
tool hang, not a provider transport failure. Interrupted attempts are recorded.

The opt-in Product Finisher is separate from functional repair: one CLI attempt,
including transport failures, with the same configured model and no retry/escalation.
It uses a frontend-only staging sandbox; backend and functional inputs stay outside
the writable scope. Network remains disabled. See PRODUCT_FINISHER.md.

## Workspace

Builder/Fixer use
`workspace-write` in the supplied copied starter, no additional writable roots,
no `/tmp`/TMPDIR write grant, network off, approvals never. User config/rules are
ignored; project config is untrusted, ancestor project discovery disabled and
project docs disabled. Run inputs and evidence are outside the writable workspace.
Do not add `--add-dir` for logs: the default read access already permits inspection.
The host CLI still manages its own authentication; tool sandboxing does not mean
the CLI host itself is jailed. Keep secrets out of requirements and run evidence.

The role wrappers reject the framework/starter as a destination and require the
existing infrastructure anchor files before/after execution. Inside this repo,
copies must be under V2 `runs/` or `validation/`; external copies are also allowed.
The sandbox enforces tool writes, while prompts and presence checks preserve the
starter structure pragmatically. These are not semantic equivalence proofs and
do not guarantee unchanged auth behavior. Deterministic builds and smoke decide
whether the resulting code works. Later host builds/tests execute trusted local
customer code; this is not a hostile-code execution service.

## Records And Integrity

Each attempt writes redacted stdout/stderr and receipt.json under its role folder.
Receipt fields: role, model, attempt, durationSeconds, tokens, exitCode, status,
availabilityFailure, timeout, interrupted, command, workspace, sandbox,
resolvedExecutable, spawnException, failureReason, stderr, stdoutExcerpt,
finalResponseExcerpt and captureTruncated. Launch exception messages are capped
at 2000 characters, receipt excerpts at 4000, diagnostic files at 65536 characters
each. Truncation retains the beginning/end and is marked. Full in-memory output
is parsed before diagnostic truncation; diagnostic limits do not truncate the
returned agent response.
The concise sanitized failureReason flows through the existing run/CLI error
path. Detailed captures may contain a truncation marker rather than complete
JSONL; they are diagnostics, not a requirements input. Tokens
sum reported turn.completed usage fields only; missing usage stays null. Cached
input tokens remain a separate subset, not additional tokens. Receipts never
contain prompts or environment dumps. Known secret environment values and common
credential forms are redacted from CLI captures; arbitrary secrets cannot be
recognized perfectly, so do not supply production credentials to this demo tool.

Existing runner timings include real provider wall time. Transport retries do
not increment repairRounds; Fixer calls still have the existing two-round limit.
After repair, rediscovery retains all old test titles in the same suite and checks
REQ checklist coverage. Final smoke rediscovers and runs all tests, including additions.
Skipped, missing, duplicate, unexpected and unexecuted results cannot pass.
Tests may be corrected, not deleted/skipped/weakened. Assertion quality remains a
pragmatic local-test/human-review concern, not a new semantic proof subsystem.

## Verification Scope

`tests/test_provider.py` uses a controlled executable, never a model. When the
bundled CLI exists it also checks the real command stops at an intentionally
missing local schema file, without inference. Existing
API/Playwright fixtures, checklist/coverage tests and two-round runner tests remain
provider-free. Historical wiring-task evidence remains unchanged. The separate
provider-compatibility task records its authorized tiny real Terra Planner probe
under `validation/provider-compatibility-20260929T214702Z/`. No Builder, Fixer or
customer generation is part of that probe. End-to-end real application generation
remains unmeasured until separately authorized.

CLI contracts checked against installed help plus official documentation:
[noninteractive execution](https://developers.openai.com/codex/noninteractive)
and [configuration](https://developers.openai.com/codex/config-reference).
