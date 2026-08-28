import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AGENT_PATH = ROOT / "delivery" / "delivery_agent.py"
spec = importlib.util.spec_from_file_location("delivery_agent", str(AGENT_PATH))
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


class DeliveryAgentTests(unittest.TestCase):
    def temp_project(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "project"
        (root / "backend" / "src" / "main" / "resources").mkdir(parents=True)
        (root / "frontend" / "src").mkdir(parents=True)
        (root / "demo-assets").mkdir()
        (root / "requirement-workflow" / "runs").mkdir(parents=True)
        (root / "backend" / "target").mkdir(parents=True)
        (root / "frontend" / "node_modules").mkdir(parents=True)
        (root / "README.md").write_text("# Clean Product\n", encoding="utf-8")
        (root / ".env.example").write_text("JWT_SECRET=ChangeMeToAtLeast32CharactersForLocalDemo\n", encoding="utf-8")
        (root / ".env").write_text("API_KEY=sk-realishsecretvalue000000000000\n", encoding="utf-8")
        (root / "docker-compose.yml").write_text("services: {}\n", encoding="utf-8")
        (root / "backend" / "pom.xml").write_text("<project>canonical-business-template</project>\n", encoding="utf-8")
        (root / "backend" / "src" / "main" / "resources" / "application.yml").write_text("spring:\n  application:\n    name: canonical-business-template\n", encoding="utf-8")
        (root / "frontend" / "package.json").write_text('{"name":"canonical-business-template-frontend"}\n', encoding="utf-8")
        (root / "frontend" / "package-lock.json").write_text('{"lockfileVersion":3}\n', encoding="utf-8")
        (root / "frontend" / "src" / "main.ts").write_text("console.log('ok')\n", encoding="utf-8")
        (root / "demo-assets" / "pet.jpg").write_bytes(b"\xff\xd8\xff\xe0" + b"0" * 20)
        (root / "P7_REPAIR_REPORT.md").write_text("internal\n", encoding="utf-8")
        (root / "repair-result.yaml").write_text("status: internal\n", encoding="utf-8")
        (root / "requirement-workflow" / "runs" / "browser-evidence.json").write_text("{}\n", encoding="utf-8")
        (root / "backend" / "target" / "app.jar").write_text("jar\n", encoding="utf-8")
        (root / "frontend" / "node_modules" / "cache.txt").write_text("cache\n", encoding="utf-8")
        return root

    def test_classifies_internal_md_and_yaml(self):
        self.assertEqual(("INTERNAL_REPORT", False, "Internal canonical report or reference."), agent.classify_path("CANONICAL_X_REPORT.md"))
        klass, include, _ = agent.classify_path("repair-result.yaml")
        self.assertEqual("INTERNAL_VALIDATION_EVIDENCE", klass)
        self.assertFalse(include)

    def test_manifest_reflects_include_and_exclude_decisions(self):
        project = self.temp_project()
        run = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(str(run), ignore_errors=True))
        manifest, decisions = agent.build_manifest(project, run)
        by_path = {d["path"]: d for d in decisions}
        self.assertTrue(by_path["backend/pom.xml"]["include"])
        self.assertFalse(by_path["requirement-workflow/runs/browser-evidence.json"]["include"])
        self.assertFalse(by_path[".env"]["include"])
        self.assertTrue((run / "source-delivery-manifest.yaml").exists())
        self.assertEqual(len(decisions), len(manifest["artifacts"]))

    def test_source_hashes_unchanged_by_manifest_build(self):
        project = self.temp_project()
        before = agent.capture_source_hashes(project)
        run = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(str(run), ignore_errors=True))
        agent.build_manifest(project, run)
        self.assertEqual(before, agent.capture_source_hashes(project))

    def test_delivery_text_sanitization_removes_internal_identity(self):
        project = self.temp_project()
        changed = agent.sanitize_delivery_text(project)
        self.assertIn("backend/pom.xml", changed)
        text = (project / "backend" / "pom.xml").read_text(encoding="utf-8")
        self.assertNotIn("canonical-business-template", text)


if __name__ == "__main__":
    unittest.main()
