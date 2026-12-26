"""Check that verify-themes.py finds the name of a private repository. Written out here, a real one would be public."""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
from pathlib import Path
import runpy
import tempfile
import unittest
from unittest.mock import patch

verify = runpy.run_path(str(Path(__file__).with_name("verify-themes.py")))
check_hygiene = verify["check_hygiene"]
NAMES = {hashlib.sha256(name.encode()).hexdigest() for name in ("teapot", "paper-lantern")}


class PrivateNamesTest(unittest.TestCase):
    def errors(self, text):
        """What the check reports when a file with this text joins the repository."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "docs").mkdir()
            (root / "docs/app.js").write_bytes((Path(verify["ROOT"]) / "docs/app.js").read_bytes())
            (root / "notes.md").write_text(text, encoding="utf-8")
            with patch.dict(check_hygiene.__globals__, ROOT=folder, PRIVATE_NAMES=NAMES, errors=[]), redirect_stdout(StringIO()):
                check_hygiene()
                return check_hygiene.__globals__["errors"]

    def test_a_name_is_reported(self):
        for text in ("See teapot.", "tools/teapot/setup.md", "Moved from paper-lantern-old", "github.com/me/paper-lantern"):
            with self.subTest(text):
                self.assertEqual(self.errors(text), ["private repo reference in notes.md"])

    def test_other_words_are_not(self):
        self.assertEqual(self.errors("Teapots, a paper lantern and paper-lanterns."), [])


if __name__ == "__main__":
    unittest.main(warnings="ignore")
