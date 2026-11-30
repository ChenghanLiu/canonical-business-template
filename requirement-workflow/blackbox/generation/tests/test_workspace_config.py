import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


BLACKBOX = Path(__file__).resolve().parents[2]


class WorkspaceConfigurationTests(unittest.TestCase):
    def invoke(self, home, overrides=None, code=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("BLACKBOX_")}
        env.update(HOME=str(home), PYTHONPATH=str(BLACKBOX), PYTHONDONTWRITEBYTECODE="1")
        env.update(overrides or {})
        return subprocess.run([sys.executable, "-B", "-c", code or
            "import json,workspace_config as c; print(json.dumps({k:str(getattr(c,k)) for k in "
            "('CUSTOMER_ROOT','DELIVERY_ROOT','RESTORE_ROOT','FORBIDDEN_DESKTOP_REPO')}))"],
            env=env, capture_output=True, text=True, timeout=20)

    def test_defaults_follow_new_home_without_creating_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "new-home"
            result = self.invoke(home)
            self.assertEqual(0, result.returncode, result.stderr)
            paths = json.loads(result.stdout)
            self.assertEqual(str(home / "Developer/canonical-workflow-blackbox-customers"), paths["CUSTOMER_ROOT"])
            self.assertTrue(all(Path(p).is_relative_to(home) for p in paths.values()))
            self.assertFalse(home.exists())

    def test_explicit_operator_roots_are_shared_by_consumers(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            overrides = {"BLACKBOX_" + key: str(home / key.lower()) for key in
                         ("CUSTOMER_ROOT", "DELIVERY_ROOT", "RESTORE_ROOT")}
            code = """from pathlib import Path
import os
from generation.provider import boundary as b
from generation import prompt_compiler as p
from delivery import portable_delivery as d
from canonical_services import NativeServices
assert b.CUSTOMER_ROOT == p.CUSTOMER_ROOT == d.CUSTOMER_ROOT == Path(os.environ['BLACKBOX_CUSTOMER_ROOT'])
assert d.DELIVERY_ROOT == Path(os.environ['BLACKBOX_DELIVERY_ROOT'])
assert d.RESTORE_ROOT == Path(os.environ['BLACKBOX_RESTORE_ROOT'])
assert b.provider_preflight()['customerRootSafe']
NativeServices().preflight({'customerRoot': str(b.CUSTOMER_ROOT)})
try:
    NativeServices().preflight({'customerRoot': str(b.CUSTOMER_ROOT.parent / 'unapproved')})
except Exception:
    pass
else:
    raise AssertionError('unapproved root accepted')
"""
            result = self.invoke(home, overrides, code)
            self.assertEqual(0, result.returncode, result.stderr)

    def test_empty_relative_traversal_and_broad_roots_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for value in ("", "relative", tmp + "/../escape", "/", tmp):
                with self.subTest(value=value):
                    result = self.invoke(tmp, {"BLACKBOX_CUSTOMER_ROOT": value})
                    self.assertNotEqual(0, result.returncode)

    def test_confinement_still_rejects_root_escape_and_legacy_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.invoke(tmp, code="""from generation.provider import boundary as b
root = b.CUSTOMER_ROOT
assert b.planned_customer_workspace('fresh', root) == root / 'fresh/customer'
for workspace, approved in [(root, root), (root.parent / 'outside', root),
                             (b.FORBIDDEN_DESKTOP_REPO / 'child', b.FORBIDDEN_DESKTOP_REPO)]:
    try:
        b.assert_safe_customer_workspace(workspace, approved)
    except b.BoundaryError:
        pass
    else:
        raise AssertionError('unsafe workspace accepted')
""")
            self.assertEqual(0, result.returncode, result.stderr)

    def test_preflight_rejects_repository_overlap(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.invoke(tmp, {"BLACKBOX_CUSTOMER_ROOT": str(BLACKBOX.parent.parent)},
                                 "import workspace_config as c; assert not c.customer_root_safe()")
            self.assertEqual(0, result.returncode, result.stderr)
