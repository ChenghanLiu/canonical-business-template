"""Read-only source/evidence inventory; output stays in this audit directory."""
import hashlib
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CUSTOMERS = ROOT.parent / "canonical-workflow-blackbox-customers"
PET = ROOT / "requirement-workflow/runs/pet-clinic-materialization-v1/p7-v1.6-clean-benchmark-acceptance/archived-target-before-clean-restore-20260826T222353Z"
A8_ID = "java-spring-boot-stable-track-benchmark-a8-20260905T072800Z"
ROOMS_ID = "coherent-demo-rooms-20260908T135629Z"
TREES = {"pet-clinic": PET / "frontend/src", "library": CUSTOMERS / A8_ID / "customer/frontend/src",
         "room-booking": CUSTOMERS / ROOMS_ID / "customer/frontend/src"}
PROBES = {
    "frontend/src/config/uiDna.ts": ["export type", "uiDnaPresets", "normalizePreset", "applyUiDna", "visualVariationRisk"],
    "frontend/src/styles.css": ["data-palette", "data-density", "data-whitespace", "data-brand", "data-nav=", "hero-section--", "listing-shell--", "detail-shell--", "dashboard-shell--", "@media"],
    "frontend/src/views/HomeView.vue": ["const sections", "const featured", "POPULAR_ITEMS", "TRUST_SIGNALS", "MEDIA_FEATURE"],
    "frontend/src/views/user/ResourcesView.vue": ["pageSize", "listing-shell", "CATEGORY_EXPLORER", "SPLIT_LIST_DETAIL"],
    "frontend/src/views/user/ResourceDetailView.vue": ["detail-shell", "GALLERY_FIRST", "SERVICE_DETAIL"],
    "frontend/src/views/admin/DashboardView.vue": ["archetype =", "sections =", "executiveCharts", "dashboard-shell"],
    "frontend/src/views/dev/UIShowcaseView.vue": ["Variants =", "switchPreset", "applyUiDna", "chart-placeholder"],
    "requirement-workflow/planner/models.py": ["class OpenAICompatible", "class Heuristic", "def choose_profile", "def base_profile"],
    "requirement-workflow/planner/product_planner.py": ["MAX_REPAIR_ATTEMPTS", "client.plan", "client.repair", "write_artifacts"],
    "requirement-workflow/planner/planning_validator.py": ["enum_checks", "UI_DNA_INVALID"],
    "requirement-workflow/executor/conversion_executor.py": ["APPLY_UI_DNA", "config/ui-dna.yaml"],
    "requirement-workflow/semantic-blueprint/adapter.py": ["P4_OPERATIONAL_UI_DNA", "uiDna"],
    "requirement-workflow/tools/validate_conversion.py": ["check_executive_chart_required", "executive_has_chart", "backend_has_grouping"],
    "requirement-workflow/visual-validator/visual_qa_agent.py": ["DETECTED_BY =", "def check_overflow", "def check_gutters", "def check_card_media", "BOUNDED_AI_ASSISTED"],
    "requirement-workflow/blackbox/generation/ui_brief.py": ["def generate_ui_design_brief", "compositionFingerprint", "write_ui_brief"],
    "requirement-workflow/blackbox/visual_qa/visual_qa.py": ["def evaluate_page", "def run_visual_qa", "obligationAccountingStage"],
    "requirement-workflow/blackbox/ui_diversity/ui_diversity.py": ["DOMAIN_WORDS", "def normalize_token", "def compare_pair", "collapse =", "def evaluate_diversity"],
    "requirement-workflow/blackbox/acceptance_revalidation.py": ["def inspect_visual", "diversityRequired", "evaluate_diversity"],
    "factory-v2/starter/frontend/src/config/uiDna.ts": ["export function applyUiDna", "dataset."],
    "factory-v2/factory/ui_floor.py": ["def check_ui_floor"],
    "factory-v2/factory/finishing.py": ["def presentation_path", "providerInvocations", "finisher.finish", "check_ui_floor"],
    "factory-v2/prompts/product-finisher.md": ["substantially restructure", "src/config", "One invocation"],
    "factory-v2/starter/frontend/src/compositions/HeroSection.vue": ["SPLIT_MEDIA"],
    "factory-v2/starter/frontend/src/compositions/MediaBrowse.vue": ["SEARCH_DIRECTORY"],
    "factory-v2/starter/frontend/src/compositions/ProductLanding.vue": ["sections:", "v-for=", "HeroSection"],
    "factory-v2/starter/frontend/src/compositions/OperationalDashboard.vue": ["OPERATIONAL"],
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree(path):
    return {p.relative_to(path).as_posix(): {"sha256": digest(p.read_bytes()), "bytes": p.stat().st_size}
            for p in sorted(path.rglob("*")) if p.is_file()}


def write(name, value):
    path = OUT / name
    if path.exists():
        raise RuntimeError("Refusing to overwrite audit evidence: " + str(path))
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def inventory():
    sources = {}
    for relative, probes in PROBES.items():
        path = ROOT / relative
        sources[relative] = {"path": str(path), "sha256": digest(path.read_bytes()), "anchors": [
            {"line": number, "text": line.strip()} for number, line in enumerate(path.read_text().splitlines(), 1)
            if any(probe in line for probe in probes)]}
    customers = {}
    base = tree(ROOT / "frontend/src")
    for name, path in TREES.items():
        files = tree(path)
        shared = sorted(base.keys() & files.keys())
        customers[name] = {"path": str(path), "files": files, "fileCount": len(files),
                           "manifestSha256": digest(json.dumps(files, sort_keys=True).encode()),
                           "sameRelativePathCount": len(shared),
                           "exactByteMatches": [r for r in shared if base[r] == files[r]]}
    selected = [
        "requirement-workflow/runs/pet-clinic-materialization-v1/p6-v1-post-p7-revalidation/screenshots/owner-resources-1440x900.png",
        f"requirement-workflow/runs/{A8_ID}/initial-validation/revalidation/stage5/desktop-librarian-approved-detail.png",
        f"requirement-workflow/runs/{ROOMS_ID}/execution/initial-acceptance/revalidation/stage5/roomsManager-desktop-0.png",
        f"requirement-workflow/runs/{ROOMS_ID}/execution/initial-acceptance/revalidation/stage5/rooms-medium-0.png",
        "factory-v2/validation/runnable-compositions-v1/render/ProductLanding-desktop.png",
        "factory-v2/validation/runnable-compositions-v1/render/MediaBrowse-desktop.png",
    ]
    screenshots = [{"path": str(ROOT / name), "sha256": digest((ROOT / name).read_bytes())} for name in selected]
    receipts = {}
    for name in [f"requirement-workflow/runs/{A8_ID}/benchmark-result.json",
                 f"requirement-workflow/runs/{A8_ID}/initial-validation/revalidation/stage5/visual-qa-result.json",
                 f"requirement-workflow/runs/{ROOMS_ID}/execution/initial-acceptance/revalidation/stage5/visual-qa-result.json"]:
        data = json.loads((ROOT / name).read_text())
        receipts[name] = {"sha256": digest((ROOT / name).read_bytes()), "status": data.get("status"),
                          "summary": data.get("summary"), "firstFinding": (data.get("findings") or [None])[0]}
    write("source-evidence.json", {"sources": sources, "customerComparisons": customers,
                                   "screenshotsViewed": screenshots, "historicalReceipts": receipts,
                                   "comparisonBaseline": "Current root source, not reconstructed historical root",
                                   "missingClaimedArtifacts": [p for p in ["reports/ui-dna/current-ui-dna.json", "reports/ui-dna"] if not (ROOT / p).exists()]})
    links = ["# Source Evidence Index", "", "Line anchors and hashes are captured in source-evidence.json.", ""]
    for relative, data in sources.items():
        links.append(f"## {relative}")
        for anchor in data["anchors"]:
            links.append(f"- [Line {anchor['line']}]({data['path']}:{anchor['line']}): `{anchor['text'].replace('`', '')}`")
        links.append("")
    (OUT / "EVIDENCE_INDEX.md").write_text("\n".join(links) + "\n")
    print(json.dumps({"sourceFiles": len(sources), "customers": {k: {"files": v["fileCount"], "shared": v["sameRelativePathCount"], "exact": len(v["exactByteMatches"])} for k, v in customers.items()}, "receipts": receipts}, ensure_ascii=False))


def verify():
    data = json.loads((OUT / "source-evidence.json").read_text())
    changed = [name for name, saved in data["customerComparisons"].items() if tree(Path(saved["path"])) != saved["files"]]
    write("customer-preservation-result.json", {"status": "FAIL" if changed else "PASS", "changedCustomers": changed})
    if changed:
        raise SystemExit(1)
    print("Selected historical frontend identities unchanged.")


if __name__ == "__main__":
    inventory() if sys.argv[1] == "inventory" else verify()
