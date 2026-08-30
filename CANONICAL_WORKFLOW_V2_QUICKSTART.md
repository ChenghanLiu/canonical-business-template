# Canonical Workflow V2 Quickstart

Generate a customer demo system from a requirements file:

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py \
  --requirements ~/Desktop/my-system-requirements.md \
  --name "我的管理系统"
```

That is the normal path. You do not need the benchmark harness, phase prompts, role maps, capability maps, P5/P6 check lists, or P7 strategy names.

By default, generated systems go under:

```text
~/Desktop/canonical-workflow-benchmarks/<safe-project-slug>/
```

with:

```text
requirements/
customer/
delivery/
run-summary/
```

To choose the exact customer project path:

```bash
python3 requirement-workflow/tools/run_canonical_workflow_v2.py \
  --requirements ~/Desktop/my-system-requirements.md \
  --output ~/Desktop/my-system
```

Every normal run starts by verifying the frozen V2 baseline. If the framework has drifted, generation stops before customer source is created and writes a compact result explaining the changed files.

Independent baseline check:

```bash
python3 requirement-workflow/tools/verify_v2_baseline.py \
  --repo /Users/liuchenghan/Desktop/canonical-business-template
```
