"""Engineering and control semantics survive arbitrary customer layouts."""
import json
from pathlib import Path
import tempfile
import unittest

from factory.runner import ROOT, copy_starter
from factory.ui_floor import check_ui_floor


class UiFloorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / 'validation')
        self.addCleanup(self.temp.cleanup)
        self.source = copy_starter(Path(self.temp.name) / 'source')
        self.frontend = self.source / 'frontend'

    def test_neutral_starter_has_working_engineering_not_legacy_design(self):
        check_ui_floor(self.source)
        for name in ('config/uiDna.ts', 'config/uiProfiles.ts', 'layouts/PublicLayout.vue'):
            self.assertFalse((self.frontend / 'src' / name).exists())
        self.assertEqual(list((self.frontend / 'src/compositions').glob('*')), [])

    def test_customer_can_replace_layout_controls_and_styles(self):
        (self.frontend / 'src/App.vue').write_text('<template><main class="custom"><router-view /></main></template>')
        (self.frontend / 'src/styles.css').write_text('body { margin: 0; color: black; background: white; }')
        (self.frontend / 'src/components/ui/FormSection.vue').unlink()
        check_ui_floor(self.source)

    def test_missing_engineering_rejected(self):
        for name in ('src/api/http.ts', 'src/stores/auth.ts', 'src/router/index.ts', 'tsconfig.json'):
            path = self.frontend / name
            data = path.read_bytes()
            path.unlink()
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'engineering foundation'):
                check_ui_floor(self.source)
            path.write_bytes(data)

    def test_comment_only_css_rejected(self):
        (self.frontend / 'src/styles.css').write_text('/* not a stylesheet */')
        with self.assertRaisesRegex(ValueError, 'usable stylesheet'):
            check_ui_floor(self.source)

    def test_missing_stack_dependency_rejected(self):
        path = self.frontend / 'package.json'
        value = json.loads(path.read_text())
        del value['dependencies']['element-plus']
        path.write_text(json.dumps(value))
        with self.assertRaisesRegex(ValueError, 'dependency element-plus'):
            check_ui_floor(self.source)

    def test_disconnected_styles_or_library_rejected(self):
        path = self.frontend / 'src/main.ts'
        original = path.read_text()
        for value in (original.replace("import './styles.css'", "// import './styles.css'"),
                      original.replace('.use(ElementPlus,', '.use(NotTheLibrary,')):
            path.write_text(value)
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'UI floor regression'):
                check_ui_floor(self.source)
        path.write_text(original)

    def test_unstyled_native_controls_rejected(self):
        path = self.frontend / 'src/views/AccountView.vue'
        for tag in ('input', 'textarea', 'select', 'button', 'table'):
            path.write_text('<template><' + tag + ' /></template>')
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, 'unstyled native'):
                check_ui_floor(self.source)

    def test_styled_native_hidden_and_upload_controls_allowed(self):
        (self.frontend / 'src/views/AccountView.vue').write_text(
            '<template><button class="custom">Save</button><input type="hidden" /><input type="file" /></template>')
        check_ui_floor(self.source)

    def test_routes_pages_and_low_level_controls_not_frozen_design(self):
        path = self.frontend / 'src/views/UsersView.vue'
        path.rename(path.with_name('PeopleView.vue'))
        router = self.frontend / 'src/router/index.ts'
        router.write_text(router.read_text().replace('UsersView', 'PeopleView').replace("'/users'", "'/people'"))
        check_ui_floor(self.source)
