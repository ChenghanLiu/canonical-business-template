import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE = Path(__file__).resolve().parents[1] / "portable_delivery.py"
SPEC = importlib.util.spec_from_file_location("credential_hygiene_delivery", MODULE)
delivery = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(delivery)


class CredentialHygieneTests(unittest.TestCase):
    def scan(self, name, content):
        with tempfile.TemporaryDirectory(prefix="credential-hygiene-") as folder:
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return delivery.scan_hygiene(folder)

    def test_source_expressions_are_not_stored_credentials(self):
        examples = {
            "Auth.java": 'String password = input.get("password") instanceof String s ? s : "";\n',
            "login.js": "const payload = {password: credentials.password};\n",
            "auth.py": 'password = request.values.get("password")\n',
        }
        for name, source in examples.items():
            with self.subTest(name=name):
                self.assertEqual("PASS", self.scan(name, source)["secretScanStatus"])

    def test_empty_property_does_not_capture_the_next_line(self):
        result = self.scan("application.properties", "db.password=\napp.schema.mode=create-drop\n")
        self.assertEqual("PASS", result["secretScanStatus"])

    def test_crlf_and_spaces_do_not_cross_assignment_lines(self):
        result = self.scan("settings.ini", "password = \t\r\napplication.mode = a-long-setting\r\n")
        self.assertEqual("PASS", result["secretScanStatus"])

    def test_configuration_references_are_not_literal_secrets(self):
        for reference in ["${DB_PASSWORD}", "${db.password:}", "${DB_PASSWORD:-}", "$DB_PASSWORD"]:
            with self.subTest(reference=reference):
                self.assertEqual("PASS", self.scan("application.properties", "db.password=" + reference + "\n")["secretScanStatus"])

    def test_quoted_source_credentials_still_fail(self):
        for name, source in [
            ("Auth.java", 'String password = "r4nd0mCredential989";\n'),
            ("login.js", "const payload = {password: 'r4nd0mCredential989'};\n"),
            ("auth.py", 'token = "r4nd0mCredential989"\n'),
            ("login.ts", "const password = `r4nd0mCredential989`;\n"),
        ]:
            with self.subTest(name=name):
                result = self.scan(name, source)
                self.assertEqual("FAIL", result["secretScanStatus"])
                self.assertEqual("credential-assignment", result["secretFindings"][0]["kind"])

    def test_numeric_source_credential_literal_still_fails(self):
        self.assertEqual("FAIL", self.scan("login.js", "const token = 823749123451;\n")["secretScanStatus"])

    def test_configuration_literal_and_nonempty_fallback_still_fail(self):
        for value in ["r4nd0mCredential989", '"r4nd0mCredential989"', "${DB_PASSWORD:r4nd0mCredential989}", "${DB_PASSWORD:-r4nd0mCredential989}"]:
            with self.subTest(value=value):
                self.assertEqual("FAIL", self.scan("application.properties", "db.password=" + value + "\n")["secretScanStatus"])

    def test_provider_and_private_keys_still_fail(self):
        for value in ["sk-abcdefghijklmnopqrstuvwxyz123456", "-----BEGIN PRIVATE KEY-----"]:
            with self.subTest(value=value):
                self.assertEqual("FAIL", self.scan("key.txt", value + "\n")["secretScanStatus"])

    def test_real_secret_after_empty_setting_keeps_its_own_line(self):
        result = self.scan("settings.properties", "password=\ntoken=r4nd0mCredential989\n")
        self.assertEqual([{"path": "settings.properties", "kind": "credential-assignment", "line": 2}], result["secretFindings"])


if __name__ == "__main__":
    unittest.main()
