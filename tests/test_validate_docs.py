"""Unit tests for the repository documentation validator."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "validate_docs.py"
SPEC = importlib.util.spec_from_file_location("validate_docs", MODULE_PATH)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class LocalTargetTests(unittest.TestCase):
    def test_external_and_anchor_links_are_skipped(self):
        source = Path("/repo/docs/page.md")
        self.assertIsNone(validator.local_target(source, "https://example.com"))
        self.assertIsNone(validator.local_target(source, "#section"))

    def test_relative_path_and_query_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            target = root / "README.md"
            target.write_text("ok", encoding="utf-8")
            resolved = validator.local_target(docs / "page.md", "../README.md?view=1", root)
            self.assertEqual(resolved, target.resolve())

    def test_encoded_path_resolves(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            docs.mkdir()
            target = docs / "my file.md"
            target.write_text("ok", encoding="utf-8")
            resolved = validator.local_target(docs / "page.md", "my%20file.md", root)
            self.assertEqual(resolved, target.resolve())

    def test_repository_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            with self.assertRaisesRegex(ValueError, "escapes repository"):
                validator.local_target(root / "README.md", "../../outside.md", root)


if __name__ == "__main__":
    unittest.main()
