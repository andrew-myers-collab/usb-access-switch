import glob
import os
import re
import shutil
import tempfile
import unittest

import helpers  # noqa: F401  (sets sys.path)
import doclint
import helpers
from helpers import ROOT


def ids(found):
    return sorted({f[1] for f in found})


class DocLintTests(unittest.TestCase):
    def make_tree(self):
        """Copy docs, parts, and enclosure into a temp folder. Return its path."""
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        for sub in ("docs", "parts", "enclosure"):
            shutil.copytree(os.path.join(ROOT, sub), os.path.join(d, sub))
        return d

    def edit(self, path, old, new):
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(old, text)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(old, new, 1))

    def test_real_docs_have_zero_errors(self):
        self.assertEqual(doclint.lint(os.path.join(ROOT, "docs")), [])
        code, out = helpers.run_cli("doclint.py", os.path.join(ROOT, "docs"))
        self.assertEqual((code, out.strip()), (0, "OK"))

    def test_each_bad_doc_gives_its_id(self):
        files = sorted(glob.glob(os.path.join(ROOT, "samples", "bad_docs", "*.md")))
        self.assertEqual(len(files), 6)
        for path in files:
            want = "DOC" + re.search(r"doc(\d{3})", path).group(1)
            self.assertEqual(ids(doclint.lint(path)), [want], path)

    def test_header_rules(self):
        d = self.make_tree()
        p = os.path.join(d, "docs", "02-parts.md")
        self.edit(p, "Revision: A\n", "")
        self.assertEqual(ids(doclint.lint(p)), ["DOC001"])
        self.edit(p, "Status: draft", "Status: reviewed")
        self.assertEqual(ids(doclint.lint(p)), ["DOC001", "DOC002"])
        self.edit(p, "Reviewed-By: -", "Reviewed-By: Test Person")
        self.edit(p, "Reviewed-Date: -", "Reviewed-Date: 2026-01-02")
        self.edit(p, "Title: Parts list\n", "Title: Parts list\nRevision: A\n")
        self.assertEqual(doclint.lint(p), [])

    def test_voltage_rule(self):
        d = self.make_tree()
        p = os.path.join(d, "docs", "01-wiring.md")
        self.edit(p, "each 15 cm long.", "each 15 cm long. Supply 12 V.")
        self.assertEqual(ids(doclint.lint(os.path.join(d, "docs"))), ["DOC010"])

    def test_uncited_part_rule(self):
        d = self.make_tree()
        self.edit(os.path.join(d, "docs", "02-parts.md"), "| [P-009] | Strain relief | 04 |\n", "")
        self.edit(os.path.join(d, "docs", "04-enclosure.md"), "- Strain relief [P-009]\n", "")
        self.edit(os.path.join(d, "docs", "04-enclosure.md"), "Fit the strain relief [P-009].", "Fit the strain relief.")
        self.assertEqual(ids(doclint.lint(os.path.join(d, "docs"))), ["DOC008"])

    def test_params_rule(self):
        d = self.make_tree()
        self.edit(os.path.join(d, "enclosure", "params.json"), '"wall_mm": 3', '"wall_mm": 4')
        self.assertEqual(ids(doclint.lint(os.path.join(d, "docs"))), ["DOC011"])

    def test_read_first_rule(self):
        d = self.make_tree()
        p = os.path.join(d, "docs", "00-read-first.md")
        with open(p, encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip() != "Status: bench test pending"]
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        found = doclint.lint(os.path.join(d, "docs"))
        self.assertIn("DOC012", ids(found))

    def test_real_docs_have_no_forbidden_text(self):
        pattern = re.compile(r"\b(mains|120\s?V|230\s?V|wall outlet|lithium|LiPo|battery)\b", re.I)
        names = glob.glob(os.path.join(ROOT, "docs", "*.md")) + [os.path.join(ROOT, "README.md")]
        for path in names:
            with open(path, encoding="utf-8") as f:
                self.assertIsNone(pattern.search(f.read()), path)

    def test_cli_exit_codes(self):
        code, _ = helpers.run_cli("doclint.py", os.path.join(ROOT, "samples", "bad_docs", "01-bad-doc003.md"))
        self.assertEqual(code, 1)
        code, _ = helpers.run_cli("doclint.py", os.path.join(ROOT, "no-such-folder"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
