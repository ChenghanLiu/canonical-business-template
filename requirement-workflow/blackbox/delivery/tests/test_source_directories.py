"""Source structure must not disappear across portable delivery."""
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from delivery import portable_delivery as delivery


class SourceDirectoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        (self.source / 'build.mjs').write_text("import {cp} from 'node:fs/promises'; await cp('inputs','dist',{recursive:true});\n")

    def test_empty_source_directory_affects_hash_but_ignored_build_cache_does_not(self):
        initial = delivery.functional_source_hash(self.source)
        (self.source / 'dist/cache').mkdir(parents=True)
        self.assertEqual(initial, delivery.functional_source_hash(self.source))
        (self.source / 'inputs/nested').mkdir(parents=True)
        self.assertNotEqual(initial, delivery.functional_source_hash(self.source))

    def test_real_node_build_and_source_identity_survive_empty_directory_restore(self):
        (self.source / 'inputs/nested').mkdir(parents=True)
        before = delivery.functional_source_hash(self.source)
        original = subprocess.run(['node', 'build.mjs'], cwd=self.source, capture_output=True, text=True)
        self.assertEqual(0, original.returncode, original.stderr)
        first = delivery.build_deterministic_zip(self.source, self.root / 'first.zip')
        second = delivery.build_deterministic_zip(self.source, self.root / 'second.zip')
        self.assertEqual(first.read_bytes(), second.read_bytes())
        restored = delivery.safe_extract(first, self.root / 'restored')
        self.assertTrue((restored / 'inputs/nested').is_dir())
        self.assertFalse((restored / 'dist').exists())
        self.assertEqual(before, delivery.functional_source_hash(restored))
        result = subprocess.run(['node', 'build.mjs'], cwd=restored, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(before, delivery.functional_source_hash(restored))

    def test_directory_entries_reject_payloads_and_type_mismatch(self):
        for index, (name, mode, data) in enumerate([('input/', stat.S_IFDIR, b'payload'),
            ('input', stat.S_IFDIR, b''), ('input/', stat.S_IFREG, b''), ('input', stat.S_IFIFO, b'')]):
            archive = self.root / ('unsafe-%s.zip' % index)
            with zipfile.ZipFile(archive, 'w') as stream:
                info = zipfile.ZipInfo(name)
                info.external_attr = (mode | 0o755) << 16
                stream.writestr(info, data)
            with self.assertRaises(delivery.DeliveryBoundaryError):
                delivery.safe_extract(archive, self.root / ('output-%s' % index))

    def test_directory_symlinks_remain_forbidden(self):
        (self.source / 'link').symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(delivery.DeliveryBoundaryError):
            delivery.build_deterministic_zip(self.source, self.root / 'bad.zip')

    def test_portable_package_excludes_maven_cache_and_preserves_wrapper_inputs(self):
        wrapper = self.source / '.mvn/wrapper/maven-wrapper.properties'
        wrapper.parent.mkdir(parents=True)
        wrapper.write_text('distributionUrl=https://example.org/maven.zip\n')
        before = delivery.functional_source_hash(self.source)
        cache = self.source / '.m2/repository/example/library.jar'
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b'regenerable dependency')
        self.assertEqual(before, delivery.functional_source_hash(self.source))
        archive = delivery.build_deterministic_zip(self.source, self.root / 'portable.zip')
        restored = delivery.safe_extract(archive, self.root / 'restored')
        self.assertFalse((restored / '.m2').exists())
        self.assertEqual(wrapper.read_text(), (restored / '.mvn/wrapper/maven-wrapper.properties').read_text())
        self.assertEqual(before, delivery.functional_source_hash(restored))


if __name__ == '__main__':
    unittest.main()
