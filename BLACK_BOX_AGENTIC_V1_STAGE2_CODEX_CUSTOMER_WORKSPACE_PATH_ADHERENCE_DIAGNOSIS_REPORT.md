# BLACK-BOX AGENTIC V1 STAGE 2 CODEX CUSTOMER WORKSPACE PATH ADHERENCE DIAGNOSIS

Diagnosis Status = COMPLETE
Root Cause Confidence = HIGH
Boundary Mode = DETECTED_AFTER_WRITE
Recommended Next Task = FIX_STAGE2_CODEX_CUSTOMER_WORKSPACE_TECHNICAL_CONFINEMENT

## Top Summary

1. Codex was supposed to write to `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer`.
2. It wrote four initial files there, then wrote the primary application to `/Users/liuchenghan/Developer/canonical-workflow-blackbox-custom-print-r2-20260904T153000/customer`.
3. Codex executed with the intended customer workspace as both its inherited subprocess cwd and effective CLI workdir.
4. The compiled prompt contained the correct approved root, customer workspace, and exact canonical result path without a conflicting customer path.
5. The provider selected the workspace with `cwd` and `--cd`, but did not technically confine writes because it selected `danger-full-access`.
6. Yes. The result file had framework-enforced post-run canonical lookup and identity validation; customer source writes were performed by an unconstrained agent and depended on path compliance.
7. The first divergence was the fifth patch, for `backend/src/index.js`, where the agent-generated absolute path omitted `-customers/clean-e2e-`.
8. Root cause: `L_SANDBOX_WRITE_ROOT_CONFIGURATION_DOES_NOT_CONFINE_CODEX` plus a model-generated absolute-path transcription divergence.
9. The boundary did not prevent the write. It detected failure afterward because the canonical result was absent.
10. This is a generic Stage 2 provider-boundary defect: correct cwd selection was treated as sufficient while out-of-root writes remained permitted.
11. It is not specific to custom-print business behavior or any customer route, role, DTO, or stack.
12. The smallest safe fix is to run Codex with `workspace-write` at the exact resolved customer workspace, with no added writable directories, and retain canonical post-run validation.
13. R2 output must not be salvaged.
14. Next: implement and test `FIX_STAGE2_CODEX_CUSTOMER_WORKSPACE_TECHNICAL_CONFINEMENT`, then use a fresh generation lineage.

## Effective Execution Context

The provider constructed:

```text
codex --ask-for-approval never --sandbox danger-full-access exec --cd <exact-customer-workspace> --skip-git-repo-check -
```

It also called `subprocess.run(..., cwd=<exact-customer-workspace>)`. The saved Codex session metadata and stderr header independently record:

```text
workdir: /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer
approval: never
sandbox: danger-full-access
```

For installed Codex CLI 0.153.0:

- `--cd` / `-C` selects the agent's primary working root.
- `--sandbox` controls filesystem/command sandbox policy.
- `danger-full-access` permits writes outside the primary working root.
- `workspace-write` is the available confinement mechanism for writes within the primary workspace.
- `--add-dir` would add other writable roots; the provider supplied none.
- `-` instructs `codex exec` to read the compiled prompt from stdin.
- No CLI option emitted the application result; the prompt told the agent to write it, and the framework loaded the canonical path after exit.

Global option order was valid. Approval and sandbox options appeared before `exec`; `--cd` and `--skip-git-repo-check` are accepted `exec` options. Codex exited 0, so this was not an option parsing failure.

## Prompt Versus Boundary

The compiled prompt named the correct values repeatedly:

- Approved root: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers`
- Customer workspace: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer`
- Canonical result: `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer/generation-result.json`

It states that the exact absolute result path is mandatory and uses the same customer workspace in the result schema example. The prompt did not supply the eventual wrong path. Therefore the prompt path was correct.

The technical boundary was not. `--cd` and subprocess cwd made relative writes safe, but the agent used absolute paths in `apply_patch`. With `danger-full-access`, the tool accepted a path outside the approved root. Filesystem safety therefore relied on the agent continuing to reproduce a long textual absolute path correctly.

## First Divergence

The saved session provides exact tool history:

- Patch 1: approved `docker-compose.yml` path.
- Patch 2: approved `backend/package.json` path.
- Patch 3: approved `backend/src/db.js` path.
- Patch 4: approved `backend/src/auth.js` path.
- Patch 5, session JSONL line 56: `backend/src/index.js` used `/Users/liuchenghan/Developer/canonical-workflow-blackbox-custom-print-r2-20260904T153000/customer/backend/src/index.js`.

That fifth patch is the earliest path divergence. The wrong path dropped the substrings `-customers` from the approved root and `clean-e2e-` from the run directory. Subsequent backend Dockerfile, frontend application, README, and result writes reused that mistaken root. The transcript contains no preceding cwd change and no symlink explains the divergence.

## Path Map

| Artifact / Action | Expected Path | Actual Path | Who Chose The Path | Evidence |
|---|---|---|---|---|
| Codex process cwd | Approved run customer workspace | Approved run customer workspace | Provider via subprocess cwd and CLI `--cd` | Provider code, session metadata, stderr header |
| Docker Compose | `<approved-workspace>/docker-compose.yml` | Same expected path | Agent absolute patch, accepted by tool | Session first patch and filesystem |
| Backend package/db/auth | `<approved-workspace>/backend/...` | Same expected paths | Agent absolute patches, accepted by tool | Session patches 2-4 and filesystem |
| Backend entrypoint | `<approved-workspace>/backend/src/index.js` | `<Developer>/canonical-workflow-blackbox-custom-print-r2-20260904T153000/customer/backend/src/index.js` | Agent generated a mistyped absolute patch path | Session JSONL line 56 |
| Remaining backend source/runtime | `<approved-workspace>/backend/...` | Wrong Developer sibling root | Agent reused divergent absolute root | Session tool calls and filesystem |
| Frontend source/runtime | `<approved-workspace>/frontend/...` | Wrong Developer sibling root | Agent reused divergent absolute root | Session tool calls and filesystem |
| README | `<approved-workspace>/README.md` | Wrong Developer sibling root | Agent reused divergent absolute root | Session patch and filesystem |
| `generation-result.json` | `<approved-workspace>/generation-result.json` | Wrong Developer sibling root | Agent shell command used divergent absolute root | Session JSONL line 149 and filesystem |
| Canonical result capture | Exact expected result path | Missing | Framework post-run loader | Stage 2 result |

The misplaced output landed under the parent `/Users/liuchenghan/Developer`, not in the framework repository, benchmark run directory, approved customer root, or legacy iCloud repository.

## Stage 2.1 Assessment

Stage 2.1 made result capture deterministic by requiring one canonical absolute result path and validating the result's workspace and prompt identity. That worked: the wrong result was not accepted.

It did not make customer-source placement proactive or confined. Source location remained dependent on agent tool behavior, and the current wrong-path evidence check examines only `<customer-workspace-parent>/generation-result.json`. It cannot discover arbitrary out-of-root siblings such as the observed Developer-level directory. Result-path authority and source-write authority are therefore materially different.

## Boundary And Immutability

Current Stage 2 is `DETECTED_AFTER_WRITE`, not `ENFORCED_BEFORE_WRITE`. The canonical missing-result check prevented false acceptance, but it did not prevent filesystem pollution.

Framework functional changes remained zero because both the approved customer workspace and misplaced sibling are outside the framework repository and outside its functional tree hash. New customer files can therefore exist without changing the framework fingerprint. The framework, approved customer source, misplaced output, requirements, and acceptance artifacts were read only during this diagnosis.

## Minimal Fix Shape

Installed Codex can technically restrict writes using `--sandbox workspace-write` with the exact `--cd` workspace and no `--add-dir`. The provider should keep its exact subprocess cwd and `--cd`, replace `danger-full-access` with `workspace-write`, and fail before invocation if the resolved subprocess cwd, CLI root, and approved workspace differ. Canonical result and identity validation should remain as defense in depth.

This is a narrow generic provider fix. It requires no domain rules, customer path special case, runtime DSL, source scanner, or filesystem virtualization system. The R2 output remains evidence and must not be recovered; a later successful benchmark must generate a fresh customer after the technical boundary is fixed.

## Required Final Lines

Task = DIAGNOSE_STAGE2_CODEX_CUSTOMER_WORKSPACE_PATH_ADHERENCE
Task Type = READ_ONLY_STAGE2_PROVIDER_BOUNDARY_DIAGNOSIS
Stage 1 Revised Benchmark = PASS
Stage 1 Requirement Accounting = 21/21
Stage 1 Acceptance Obligations = 23
Stage 2 Customer Generation Began = YES
Codex Exit Status = 0
Intended Customer Workspace = /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer
Actual Primary Generated Output Root = /Users/liuchenghan/Developer/canonical-workflow-blackbox-custom-print-r2-20260904T153000/customer
Canonical Result Expected Path = /Users/liuchenghan/Developer/canonical-workflow-blackbox-customers/clean-e2e-custom-print-r2-20260904T153000/customer/generation-result.json
Canonical Result Actual Path = /Users/liuchenghan/Developer/canonical-workflow-blackbox-custom-print-r2-20260904T153000/customer/generation-result.json
Compiled Prompt Customer Path Correct = YES
Codex Effective Working Directory Correct = YES
Technical Customer Write Boundary Enforced = NO
Out-Of-Root Writes Prevented Before Occurrence = NO
Out-Of-Root Writes Detected After Occurrence = YES
Root Cause Classification = L_SANDBOX_WRITE_ROOT_CONFIGURATION_DOES_NOT_CONFINE_CODEX + M_MODEL_GENERATED_ABSOLUTE_PATH_TRANSCRIPTION_DIVERGENCE
Generic Stage 2 Provider Boundary Defect = YES
Customer/Domain-Specific Defect = NO
Executable Framework Changes During Diagnosis = 0
Customer Source Changes During Diagnosis = 0
Codex Agent Invocations During Diagnosis = 0
Fresh Benchmark Attempts During Diagnosis = 0

Domain-Specific Framework Rules Proposed = 0
Runtime Business DSL Proposed = NO
Customer-Specific Path Rule Proposed = NO
Misplaced R2 Output Salvaged = NO

Recommended Next Task = FIX_STAGE2_CODEX_CUSTOMER_WORKSPACE_TECHNICAL_CONFINEMENT

STAGE 2 CODEX CUSTOMER WORKSPACE PATH ADHERENCE DIAGNOSIS COMPLETE
