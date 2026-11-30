"""Persist bounded source excerpts and references; never import production modules."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
POINTS = [
    ('C01', 'frontend/src/styles.css', 1, 95, 'Tokens, type hierarchy, widths, density and spacing'),
    ('C02', 'frontend/src/styles.css', 108, 156, 'Canvas, header activation and mega navigation geometry'),
    ('C03', 'frontend/src/styles.css', 158, 226, 'Page headings, cards, Hero and section rhythm'),
    ('C04', 'frontend/src/styles.css', 232, 262, 'Browse, detail and dashboard layouts'),
    ('C05', 'frontend/src/styles.css', 275, 367, 'Workspace, forms, states, login and breakpoints'),
    ('C06', 'frontend/src/config/uiDna.ts', 115, 209, 'Concrete presets and runtime selection/application'),
    ('C07', 'frontend/src/layouts/PublicLayout.vue', 1, 20, 'Shared routed canvas'),
    ('C08', 'frontend/src/components/ui/AppHeader.vue', 1, 72, 'Role-aware grouped navigation and full identity'),
    ('C09', 'frontend/src/components/ui/MegaMenu.vue', 1, 72, 'Overlay, focus, ESC, outside click and groups'),
    ('C10', 'frontend/src/views/HomeView.vue', 1, 175, 'Complete landing composition'),
    ('C11', 'frontend/src/views/user/ResourcesView.vue', 1, 83, 'Browse filters, media rows, category rail and preview'),
    ('C12', 'frontend/src/views/user/ResourceDetailView.vue', 90, 180, 'Detail media, metadata and contextual transactions'),
    ('C13', 'frontend/src/views/user/FeedbackView.vue', 45, 76, 'Form plus reply/history composition'),
    ('C14', 'frontend/src/views/user/TaskWorkspaceView.vue', 38, 66, 'Selected task and lifecycle actions'),
    ('C15', 'frontend/src/views/admin/DashboardView.vue', 1, 215, 'Role/variant metrics, charts, queues and account sections'),
    ('C16', 'frontend/src/views/admin/ReviewAdminView.vue', 52, 130, 'Styled two-pane operational queue and detail'),
    ('C17', 'frontend/src/views/admin/AdminTableView.vue', 162, 230, 'Management table, actions and edit form'),
    ('C18', 'frontend/src/views/LoginView.vue', 1, 80, 'Login variants and media slot'),
    ('C19', 'frontend/src/components/ui/HeroSection.vue', 1, 16, 'Hero copy/media geometry'),
    ('V01', 'requirement-workflow/tools/run_canonical_workflow_v2.py', 213, 241, 'Historical wrapper delegates orchestration'),
    ('V02', 'requirement-workflow/orchestrator/workflow_orchestrator.py', 344, 386, 'P1/P2/P3/P4 actual command and root source'),
    ('V03', 'requirement-workflow/planner/product_planner.py', 21, 59, 'Planner output and validation, not source copying'),
    ('V04', 'requirement-workflow/planner/models.py', 91, 213, 'UI/profile/page/navigation/media decisions'),
    ('V05', 'requirement-workflow/planner/policy_loader.py', 1, 54, 'Policy documents and allowed UI vocabulary'),
    ('V06', 'requirement-workflow/planner/planning_validator.py', 52, 88, 'UI artifact validation, not rendered aesthetic validation'),
    ('V07', 'requirement-workflow/mapper/canonical_mapper.py', 1, 73, 'P2 business/module mapping'),
    ('V08', 'requirement-workflow/semantic-blueprint/semantic_blueprint_agent.py', 1, 64, 'Alternative semantic entrypoint'),
    ('V09', 'requirement-workflow/semantic-blueprint/adapter.py', 7, 151, 'Fixed compatibility UI preset and P4 build specification'),
    ('V10', 'requirement-workflow/executor/conversion_executor.py', 2234, 2285, 'Copy is first operation; subsequent configuration/materialization'),
    ('V11', 'requirement-workflow/executor/conversion_executor.py', 3178, 3194, 'Physical full-source copy and exclusion list'),
    ('V12', 'requirement-workflow/executor/conversion_executor.py', 3442, 3507, 'Identity, locale, terminology, modules and roles'),
    ('V13', 'requirement-workflow/executor/conversion_executor.py', 3042, 3131, 'Regenerated generic extension Vue markup'),
    ('V14', 'requirement-workflow/executor/conversion_executor.py', 3531, 3607, 'Frontend writes versus YAML-only UI configuration'),
    ('V15', 'requirement-workflow/executor/conversion_executor.py', 2816, 2917, 'Runtime role policy and Blueprint route insertion'),
    ('V16', 'canonical-modules/catalog/module.yaml', 1, 30, 'Business module metadata; not composition source'),
    ('V17', 'frontend/src/views/BlueprintPageView.vue', 1, 35, 'Generic Blueprint route surface'),
    ('V18', 'requirement-workflow/tools/validate_conversion.py', 607, 645, 'Static runtime UI/chart wiring checks after conversion'),
    ('V19', 'requirement-workflow/tools/validate_workflow_artifacts.py', 417, 441, 'Workflow artifact UI enum/media validation'),
    ('V20', 'requirement-workflow/visual-validator/visual_qa_agent.py', 1810, 1854, 'Actual browser geometry/centering/card/media checks'),
    ('B01', 'requirement-workflow/blackbox/generation/executor.py', 16, 85, 'Later V1 compiled prompt generation entrypoint'),
    ('B02', 'requirement-workflow/blackbox/generation/prompt_compiler.py', 100, 155, 'Embedded prompt policies and UI brief, not copied frontend'),
    ('B03', 'requirement-workflow/blackbox/generation/provider/boundary.py', 150, 163, 'Creates fresh empty customer workspace'),
    ('B04', 'requirement-workflow/blackbox/generation/provider/boundary.py', 933, 958, 'Invokes provider after preparation, no template-copy step'),
    ('F01', 'factory-v2/tools/extract_starter.py', 40, 57, 'Selective physical extraction and pared UI DNA'),
    ('F02', 'factory-v2/factory/runner.py', 25, 35, 'Fresh physical starter copy'),
    ('F03', 'factory-v2/factory/runner.py', 165, 180, 'Builder runs in copied starter'),
    ('F04', 'factory-v2/starter/docs/UI_PATTERNS.md', 1, 83, 'Live patterns plus twelve reference-only canonical source examples'),
    ('F05', 'factory-v2/prompts/builder.md', 1, 58, 'Existing complete-page adaptation instructions'),
    ('F06', 'factory-v2/factory/codex_agents.py', 48, 56, 'Inlines page map, single Builder invocation, structural floor'),
    ('F07', 'factory-v2/factory/ui_floor.py', 23, 78, 'Foundation presence checks, not full composition preservation'),
    ('F08', 'factory-v2/starter/frontend/src/config/uiDna.ts', 24, 36, 'Palette only plus compact/small/flat; no header/composition activation'),
    ('F09', 'factory-v2/starter/frontend/src/components/ui/AppHeader.vue', 16, 24, 'Simplified identity and one flat navigation group'),
    ('F10', 'factory-v2/factory/finishing.py', 78, 166, 'Accepted frontend copy, references/media/screenshots, promotion/regression'),
    ('F11', 'factory-v2/factory/finishing.py', 18, 75, 'Executed functional prerequisite and at most six passing-test screenshots'),
    ('F12', 'factory-v2/prompts/product-finisher.md', 1, 70, 'Broad presentation freedom and frozen config/routes/contracts'),
    ('F13', 'factory-v2/factory/codex_agents.py', 90, 109, 'One Finisher call in frontend-only workspace'),
    ('F14', 'factory-v2/visual/product-references/manifest.json', 1, 40, 'Six curated source compositions and ten screenshot references'),
    ('H01', 'requirement-workflow/runs/pet-clinic-materialization-v1/p4-v1.5-attempt8-real-execution/execution-result.yaml', 1, 26, 'Historical real execution includes COPY_TEMPLATE'),
    ('H02', 'requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-clean-benchmark-acceptance/P7_V1_6_CLEAN_BENCHMARK_ACCEPTANCE_REPORT.md', 1, 76, 'Historical pet snapshot lifecycle and remaining findings'),
    ('H03', 'requirement-workflow/runs/java-spring-boot-stable-track-benchmark-a8-20260905T072800Z/benchmark-result.json', 1, 24, 'Accepted later V1 black-box benchmark'),
    ('H04', 'requirement-workflow/runs/java-spring-boot-stable-track-benchmark-b14-rich-demo-chinese-20260906T083258Z/BLACK_BOX_AGENTIC_V1_RICH_CHINESE_JAVA_SPRING_BOOT_B14_FINAL_REPORT.md', 1, 56, 'B14 is generated, not accepted; environment blocked'),
    ('H05', 'factory-v2/runs/product-finisher-charging-v3-20261001T045233Z/PRODUCT_FINISHER_BENCHMARK_V3_REPORT.md', 1, 76, 'No validated AFTER V3 rendering; environmental OOM'),
    ('D01', 'TEMPLATE_GUIDE.md', 1, 62, 'Manual adaptation guidance is not executable generation'),
    ('D02', 'UI_CONVERSION_RULES.md', 1, 72, 'Preserve/adapt/extend intention and freedom layers'),
    ('D03', 'UI_SYSTEM.md', 1, 96, 'Foundation/variants/branding intention'),
]
rows = []
lines = ['# Evidence Index', '', 'Source code is authoritative; documents describe intent. Historical reports are labeled explicitly.', '']
for key, name, start, end, description in POINTS:
    path = ROOT / name
    contents = path.read_text()
    selected = contents.splitlines()[start - 1:end]
    rows.append({'id': key, 'path': str(path), 'start': start, 'end': min(end, len(contents.splitlines())),
                 'description': description, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                 'excerpt': '\n'.join(f'{start + i}: {line}' for i, line in enumerate(selected))})
    lines.append(f'- **{key}**: {description}. [{name}]({path}:{start}); inspected lines {start}-{rows[-1]["end"]}.')
(OUT / 'EVIDENCE_INDEX.md').write_text('\n'.join(lines) + '\n')
(OUT / 'source-evidence.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'sourceExcerpts': len(rows), 'outputs': ['EVIDENCE_INDEX.md', 'source-evidence.json']}))
