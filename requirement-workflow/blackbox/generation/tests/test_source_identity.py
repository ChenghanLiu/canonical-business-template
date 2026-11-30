import tempfile
import unittest
from pathlib import Path

from generation.provider.boundary import list_source_files, tree_hash


class SourceIdentityTests(unittest.TestCase):
    def test_ide_session_changes_do_not_change_executable_identity(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for directory in (root, root / 'backend'):
                (directory / '.idea').mkdir(parents=True)
                session = directory / '.idea/workspace.xml'
                before = tree_hash(root)
                session.write_text('<project><component name="RecentFiles"/></project>')
                self.assertEqual(before, tree_hash(root))
                session.write_text('<project><component name="ChangeListManager"/></project>')
                self.assertEqual(before, tree_hash(root))
                self.assertNotIn(session, list_source_files(root))

    def test_source_build_configuration_and_other_workspace_files_remain_protected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            for relative in ('src/main.java', 'pom.xml', '.idea/compiler.xml',
                             '.idea/runConfigurations/Build.xml', 'workspace.xml',
                             'fixtures/workspace.xml', 'acceptance-plan.json'):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                before = tree_hash(root)
                path.write_text('original')
                created = tree_hash(root)
                self.assertNotEqual(before, created, relative)
                path.write_text('changed')
                self.assertNotEqual(created, tree_hash(root), relative)
                self.assertIn(path, list_source_files(root))
