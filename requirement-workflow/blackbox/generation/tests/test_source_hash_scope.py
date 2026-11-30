import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from generation.provider.boundary import tree_hash, list_source_files
from acceptance_revalidation import fingerprints
from repair.bounded_repair import source_file_hashes
from backend_acceptance import backend_acceptance as api
from browser_acceptance import browser_acceptance as browser


class SourceHashScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def test_explicit_root_beneath_ignored_ancestor_is_not_empty(self):
        for ancestor in ['runs', 'target', 'node_modules', 'build']:
            with self.subTest(ancestor=ancestor):
                root = self.root / ancestor / 'explicit-source'
                root.mkdir(parents=True)
                source = root / 'bindings.cjs'
                source.write_text('module.exports={value:1};')
                before = tree_hash(root)
                self.assertNotEqual(hashlib.sha256().hexdigest(), before)
                self.assertEqual([source], list_source_files(root))
                source.write_text('module.exports={value:2};')
                self.assertNotEqual(before, tree_hash(root))

    def test_build_outputs_inside_selected_root_remain_excluded(self):
        root = self.root / 'runs' / 'customer'
        root.mkdir(parents=True)
        (root / 'source.txt').write_text('source')
        before = tree_hash(root)
        for child in ['target', 'node_modules', 'runs']:
            (root / child).mkdir()
            (root / child / 'generated.txt').write_text('generated')
        self.assertEqual(before, tree_hash(root))

    def test_source_hash_is_independent_of_parent_directory_name(self):
        roots = [self.root / 'runs' / 'one', self.root / 'ordinary' / 'two']
        for root in roots:
            root.mkdir(parents=True)
            (root / 'same.txt').write_text('same content')
        self.assertEqual(tree_hash(roots[0]), tree_hash(roots[1]))

    def test_binding_directory_fingerprint_detects_auxiliary_oracle_changes(self):
        root = self.root / 'runs' / 'lineage' / 'bindings'
        root.mkdir(parents=True)
        (root / 'manifest.json').write_text('{}')
        helper = root / 'oracle.py'
        helper.write_text('expected = 1\n')
        before = fingerprints([root])
        helper.write_text('expected = 2\n')
        self.assertNotEqual(before, fingerprints([root]))

    def test_maven_cache_is_not_source_but_project_maven_configuration_is(self):
        source = self.root / 'Application.java'
        source.write_text('class Application {}')
        configuration = self.root / '.mvn/maven.config'
        configuration.parent.mkdir()
        configuration.write_text('-Dproject.mode=demo')
        before = tree_hash(self.root)
        accounting = source_file_hashes(self.root)
        cache = self.root / '.m2/repository/example/library/1/library-1.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'disposable downloaded dependency')
        self.assertEqual(before, tree_hash(self.root))
        self.assertEqual(accounting, source_file_hashes(self.root))
        self.assertNotIn(cache, list_source_files(self.root))
        self.assertIn(configuration, list_source_files(self.root))
        configuration.write_text('-Dproject.mode=changed')
        self.assertNotEqual(before, tree_hash(self.root))

    def test_cache_name_in_explicit_root_does_not_hide_project_files(self):
        root = self.root / '.m2/explicit-project'
        root.mkdir(parents=True)
        source = root / 'Source.java'
        source.write_text('class Source {}')
        self.assertEqual([source], list_source_files(root))

    def test_acceptance_hashes_share_cache_and_project_configuration_policy(self):
        config = self.root / '.mvn/maven.config'
        config.parent.mkdir()
        config.write_text('-Dfixture=true')
        cache = self.root / '.m2/repository/library.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'dependency')
        for module in (api, browser):
            with self.subTest(module=module.__name__):
                self.assertEqual(tree_hash(self.root), module.tree_hash(self.root))

    def test_acceptance_hashes_detect_source_under_ignored_ancestor(self):
        root = self.root / 'target/explicit-project'
        root.mkdir(parents=True)
        source = root / 'Application.java'
        source.write_text('class Application {}')
        for module in (api, browser):
            with self.subTest(module=module.__name__):
                self.assertEqual(tree_hash(root), module.tree_hash(root))


if __name__ == '__main__':
    unittest.main()
