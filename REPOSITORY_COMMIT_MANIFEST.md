# Repository Commit Manifest

Audit: 2026-09-08. Paths below are repository-relative.

No staging, commit, push, history rewrite, or transfer has been performed.
This is an explicit allowlist, not authorization for blanket `git add -A`.

## COMMIT - REQUIRED

These 69 changed/new files are needed for the current runner, contracts,
permanent regressions, portable setup, or the requested current-state handoff.
Keep all already-tracked production sources, prompts, schemas, backend/frontend
build files, lockfiles, Docker definitions and fixtures as well.

### Existing Tracked Modifications

Commit together to preserve the tested behavior and regression coverage.

- `.gitignore`
- `requirement-workflow/blackbox/ACCEPTANCE_BINDINGS.md`
- `requirement-workflow/blackbox/acceptance_findings.py`
- `requirement-workflow/blackbox/acceptance_revalidation.py`
- `requirement-workflow/blackbox/acceptance_runtime.py`
- `requirement-workflow/blackbox/adapter_runner.cjs`
- `requirement-workflow/blackbox/adapter_runtime.py`
- `requirement-workflow/blackbox/backend_acceptance/backend_acceptance.py`
- `requirement-workflow/blackbox/backend_acceptance/tests/test_backend_acceptance.py`
- `requirement-workflow/blackbox/browser_acceptance/browser_acceptance.py`
- `requirement-workflow/blackbox/delivery/portable_delivery.py`
- `requirement-workflow/blackbox/delivery/tests/test_portable_delivery.py`
- `requirement-workflow/blackbox/generation/DEMO_CONTENT_AND_ASSETS.md`
- `requirement-workflow/blackbox/generation/demo_assets.py`
- `requirement-workflow/blackbox/generation/executor.py`
- `requirement-workflow/blackbox/generation/prompt_compiler.py`
- `requirement-workflow/blackbox/generation/provider/boundary.py`
- `requirement-workflow/blackbox/generation/revalidation.py`
- `requirement-workflow/blackbox/generation/stage2_runtime.py`
- `requirement-workflow/blackbox/generation/tests/test_asset_resilience.py`
- `requirement-workflow/blackbox/generation/tests/test_demo_assets.py`
- `requirement-workflow/blackbox/generation/tests/test_frontend_integration.py`
- `requirement-workflow/blackbox/generation/tests/test_stage2_resilience.py`
- `requirement-workflow/blackbox/repair/bounded_repair.py`
- `requirement-workflow/blackbox/repair/tests/test_binding_runtime.py`
- `requirement-workflow/blackbox/repair/tests/test_bounded_repair.py`
- `requirement-workflow/blackbox/repair/tests/test_real_revalidation.py`
- `requirement-workflow/blackbox/repair/tests/test_stable_hooks.py`
- `requirement-workflow/blackbox/semantic_compiler.py`
- `requirement-workflow/blackbox/visual_qa/tests/test_visual_qa.py`
- `requirement-workflow/blackbox/visual_qa/visual_qa.py`
- `requirement-workflow/orchestrator/workflow_orchestrator.py`

### Required Untracked Files

These are authoritative source/tests/configuration/docs, not disposable run output.

- `DEVICE_MIGRATION_AND_REPOSITORY_READINESS.md`
- `REPOSITORY_COMMIT_MANIFEST.md`
- `device-migration-readiness-result.json`
- `requirement-workflow/blackbox/README.md`
- `requirement-workflow/blackbox/artifact_contract.py`
- `requirement-workflow/blackbox/campaign_runner.py`
- `requirement-workflow/blackbox/canonical_runner.py`
- `requirement-workflow/blackbox/canonical_services.py`
- `requirement-workflow/blackbox/case_receipt.py`
- `requirement-workflow/blackbox/completion_first.py`
- `requirement-workflow/blackbox/delivery/tests/port_unavailability_proof.py`
- `requirement-workflow/blackbox/delivery/tests/restore_isolation_live.py`
- `requirement-workflow/blackbox/delivery/tests/test_port_unavailability_proof.py`
- `requirement-workflow/blackbox/delivery/tests/test_restore_isolation.py`
- `requirement-workflow/blackbox/delivery/tests/test_source_directories.py`
- `requirement-workflow/blackbox/evidence_resolver.cjs`
- `requirement-workflow/blackbox/generation/tests/fixtures/combined-runtime/Dockerfile`
- `requirement-workflow/blackbox/generation/tests/fixtures/combined-runtime/backend/status.json`
- `requirement-workflow/blackbox/generation/tests/fixtures/combined-runtime/docker-compose.yml`
- `requirement-workflow/blackbox/generation/tests/fixtures/combined-runtime/frontend/index.html`
- `requirement-workflow/blackbox/generation/tests/test_compose_layout.py`
- `requirement-workflow/blackbox/generation/tests/test_pending_assets.py`
- `requirement-workflow/blackbox/generation/tests/test_repair_asset_finalization.py`
- `requirement-workflow/blackbox/generation/tests/test_source_hash_scope.py`
- `requirement-workflow/blackbox/generation/tests/test_workspace_config.py`
- `requirement-workflow/blackbox/repair/tests/test_behavior_first.py`
- `requirement-workflow/blackbox/repair/tests/test_evidence_capabilities.py`
- `requirement-workflow/blackbox/repair/tests/test_evidence_lifecycle.py`
- `requirement-workflow/blackbox/repair/tests/test_pending_asset_acceptance.py`
- `requirement-workflow/blackbox/repair/tests/test_runtime_asset_independence.py`
- `requirement-workflow/blackbox/requirements-dev.txt`
- `requirement-workflow/blackbox/tests/record_canonical_fixture.py`
- `requirement-workflow/blackbox/tests/test_canonical_runner.py`
- `requirement-workflow/blackbox/tests/test_completion_first.py`
- `requirement-workflow/blackbox/tests/test_semantic_recovery.py`
- `requirement-workflow/blackbox/verify.py`
- `requirement-workflow/blackbox/workspace_config.py`

## COMMIT - RECOMMENDED

These 45 compact decision reports, machine summaries, cohort inputs and
verification receipts explain why the current design exists. Review for confidential
content before committing. Historical findings are not new success claims.

- `BLACK_BOX_AGENTIC_V1_ACCEPTANCE_ARCHITECTURE_RELIABILITY_REVIEW.md`
- `BLACK_BOX_AGENTIC_V1_API_BINDING_RESTORE_AND_REGRESSION_DIAGNOSIS_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_BEHAVIOR_FIRST_ACCEPTANCE_REDESIGN_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_CANONICAL_ORCHESTRATOR_AND_ARTIFACT_CONTRACT_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_COMPLETION_FIRST_MULTI_DOMAIN_CAMPAIGN_V4_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_EVIDENCE_ROUTING_AND_RESTORE_ISOLATION_CONSOLIDATION_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_FINAL_EVIDENCE_CAPABILITY_AND_RESTORE_PROOF_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_LIVE_RESTORE_ISOLATION_PROOF_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_NO_CHANGE_MULTI_DOMAIN_STABILITY_CAMPAIGN_V3_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_SINGLE_SYSTEM_CANONICAL_E2E_STAGE5_RESTORE_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_SINGLE_SYSTEM_CANONICAL_RELIABILITY_E2E_REPORT.md`
- `BLACK_BOX_AGENTIC_V1_SINGLE_SYSTEM_CANONICAL_RUNNER_E2E_SMOKE_REPORT.md`
- `CANONICAL_FINAL_WORKFLOW_ORCHESTRATOR_V1_REPORT.md`
- `CANONICAL_ORCHESTRATOR_AND_ARTIFACT_CONTRACT_DESIGN.md`
- `COMPLETION_FIRST_PIPELINE_ORCHESTRATION_AND_V3_BLOCKER_HARDENING_REPORT.md`
- `EVIDENCE_ROUTING_LIMITATION_INVENTORY.md`
- `EVIDENCE_ROUTING_SIMPLICITY_REVIEW.md`
- `FINAL_EVIDENCE_CAPABILITY_AND_RESTORE_SIMPLICITY_REVIEW.md`
- `RESTORE_PORT_UNAVAILABILITY_INVARIANT_PROOF.md`
- `SAFE_DISK_CLEANUP_AND_DOCKER_RECOVERY_REPORT.md`
- `acceptance-architecture-reliability-review-result.json`
- `api-binding-restore-regression-diagnosis-result.json`
- `behavior-first-acceptance-redesign-result.json`
- `canonical-orchestrator-and-artifact-contract-result.json`
- `completion-first-hardening-result.json`
- `completion-first-multi-domain-campaign-v4-result.json`
- `evidence-routing-and-restore-isolation-consolidation-result.json`
- `final-evidence-capability-and-restore-proof-result.json`
- `live-restore-isolation-proof-result.json`
- `no-change-multi-domain-stability-campaign-v3-result.json`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/BLACK_BOX_AGENTIC_V1_COHERENT_USABLE_DEMO_RELIABILITY_REPORT.md`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/ENGINEERING_NOTES.md`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/coherent-usable-demo-reliability-result.json`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/hiring-requirements.md`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/lending-requirements.md`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/measurement-design-v6.json`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/measurement-framework-freeze-verification-10.json`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/translation-requirements.md`
- `requirement-workflow/runs/coherent-demo-engineering-20260908/verification-10/verification-result.json`
- `requirement-workflow/runs/storage-recovery-migration-20260908/engineering-framework-freeze.json`
- `requirement-workflow/runs/storage-recovery-migration-20260908/final-preservation.json`
- `requirement-workflow/runs/storage-recovery-migration-20260908/verification-1/verification-result.json`
- `single-system-canonical-e2e-stage5-restore-result.json`
- `single-system-canonical-reliability-e2e-result.json`
- `single-system-canonical-runner-e2e-smoke-result.json`

## DO NOT COMMIT - GENERATED/TRANSIENT

- Remaining new bulk under `requirement-workflow/runs/`: provider transcripts,
  captures, screenshots, customer/runtime copies, archives and per-run launchers.
  Preserve unique evidence externally; "not in Git" does not mean "delete".
- `node_modules/`, `target/`, `dist/`, build output, `.venv/`, Python/browser caches.
- Actual `.env` variants, authentication tokens, private keys and Docker data volumes.
- Do not add the external customer/delivery trees to this framework repository.

## COPY SEPARATELY FOR HISTORICAL EVIDENCE

- Entire present `requirement-workflow/runs/` tree, including ignored evidence logs.
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-customers`.
- `/Users/liuchenghan/Developer/canonical-workflow-blackbox-deliveries`.
- Include cleanup manifests, source hashes, closed hiring/rooms evidence, and full
  current/prior reliability receipts; verify archive checksums on the destination.
- Preserve `.git` through a complete clone or repository backup. There are already
  10,156 tracked run files (3,167,799,363 logical bytes); leave their history intact.

## RECREATE ON NEW MACHINE

- Java/Maven, Node/npm, Python/Pillow, Docker/Compose/Buildx, Codex CLI and Playwright.
- Maven/npm caches, dependencies, browsers, runtime binaries and build outputs.
- Dedicated operator-configured workspace roots and run-owned Docker resources.
- Restore copies only from preserved source/archives. Back up needed volume data
  separately; unknown volumes and unrelated services are not disposable.

## SECRET - RECONFIGURE, NEVER COMMIT

- Codex managed ChatGPT login; Git/SSH or credential-manager access.
- Deployment/database secrets, private package registry credentials if applicable.
- No provider API key is required by this managed-ChatGPT execution track.

## Gitignore Policy

Added `.venv/`, `venv/`, and `.env.*` exclusions with environment-example exceptions.
Existing build/cache ignores remain. A blanket `runs/` ignore was intentionally
not added: it would obscure compact required/decision evidence, and cannot remove
already-tracked bulk. For future campaigns, prefer an external evidence root or a
reviewed directory-specific transient ignore after small receipts are selected.
Do not untrack or rewrite historical evidence until separately archived and authorized.

## Recommended Git Action

REVIEW_EXPLICIT_ALLOWLIST_THEN_COMMIT_SOURCE_TESTS_AND_MIGRATION_DOCS

Review each required file and staged diff; run the documented full verifier, then
commit this allowlist. Add optional evidence separately after review. Do not push
or upload archives/secrets automatically. The JSON result contains the same exact
required/optional arrays for tooling. No migration is complete until the destination
has verified the commit/copy, archived evidence, dependency bootstrap and regression.
