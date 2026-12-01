import ast
import os
import re
import sys
import unittest

from helpers import ROOT

ALLOWED = {"board", "digitalio", "time", "usb_hid", "adafruit_hid", "switchcore", "json"}


def read(name):
    with open(os.path.join(ROOT, "firmware", name), encoding="utf-8") as f:
        return f.read()


class FirmwareStaticTests(unittest.TestCase):
    def test_code_py_imports_only_allowed_modules(self):
        found = set()
        for line in read("code.py").splitlines():
            m = re.match(r"^\s*(?:import|from)\s+([A-Za-z_][\w]*)", line)
            if m:
                found.add(m.group(1))
        self.assertTrue(found)
        self.assertEqual(found - ALLOWED, set())

    def test_switchcore_imports_only_stdlib(self):
        tree = ast.parse(read("switchcore.py"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [(node.module or "").split(".")[0]]
            else:
                continue
            for n in names:
                self.assertIn(n, sys.stdlib_module_names)

    def test_switchcore_has_no_hardware_import(self):
        text = read("switchcore.py")
        for word in ("board", "usb_hid", "digitalio", "adafruit_hid"):
            self.assertNotRegex(text, r"(?m)^\s*(import|from)\s+" + word)

    def test_key_table_matches_spec(self):
        import switchcore
        self.assertEqual(len(switchcore.KEYS), 8 + 26 + 10)
        self.assertEqual(switchcore.MODES, ("momentary", "toggle", "tap", "dual"))


if __name__ == "__main__":
    unittest.main()
