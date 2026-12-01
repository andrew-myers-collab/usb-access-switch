import glob
import json
import os
import unittest

import helpers  # noqa: F401  (sets sys.path)
import checkconfig
import helpers
from helpers import ROOT, cfg


def ids(c):
    return [i for i, _ in checkconfig.check(c)]


class ConfigTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(ids(cfg()), [])

    def test_cfg001(self):
        self.assertEqual(ids(cfg(key="SHIFT")), ["CFG001"])

    def test_cfg002(self):
        self.assertEqual(ids(cfg(mode="latch")), ["CFG002"])

    def test_cfg003(self):
        self.assertEqual(ids(cfg(debounce_ms=4)), ["CFG003"])
        self.assertEqual(ids(cfg(debounce_ms=101)), ["CFG003"])

    def test_cfg004(self):
        self.assertEqual(ids(cfg(long_press_ms=299)), ["CFG004"])
        self.assertEqual(ids(cfg(long_press_ms=3001)), ["CFG004"])

    def test_cfg005(self):
        self.assertEqual(ids(cfg(repeat_ms=50)), ["CFG005"])
        self.assertEqual(ids(cfg(mode="tap", repeat_ms=200)), ["CFG005"])
        self.assertEqual(ids(cfg(repeat_ms=200)), [])

    def test_cfg006(self):
        self.assertEqual(ids(cfg(mode="dual", long_press_key="")), ["CFG006"])

    def test_cfg007(self):
        c = cfg()
        del c["repeat_ms"]
        self.assertEqual(ids(c), ["CFG007"])
        self.assertEqual(ids(cfg(extra=1)), ["CFG007"])

    def test_cfg008(self):
        self.assertEqual(ids(cfg(debounce_ms="20")), ["CFG008"])
        self.assertEqual(ids(cfg(active_low=1)), ["CFG008"])
        self.assertEqual(ids(cfg(debounce_ms=True)), ["CFG008"])

    def test_every_bad_sample_gives_its_id(self):
        files = sorted(glob.glob(os.path.join(ROOT, "samples", "bad_config_*.json")))
        self.assertEqual(len(files), 8)
        for path in files:
            want = os.path.basename(path)[len("bad_config_"):-len(".json")]
            with open(path, encoding="utf-8") as f:
                self.assertEqual(ids(json.load(f)), [want], path)

    def test_cli_exit_codes(self):
        s = os.path.join(ROOT, "samples")
        code, out = helpers.run_cli("checkconfig.py", os.path.join(s, "config.json"))
        self.assertEqual((code, out.strip()), (0, "OK"))
        code, out = helpers.run_cli("checkconfig.py", os.path.join(s, "bad_config_CFG001.json"))
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("CFG001 "))
        code, _ = helpers.run_cli("checkconfig.py", os.path.join(s, "missing.json"))
        self.assertEqual(code, 2)

    def test_firmware_config_is_valid(self):
        with open(os.path.join(ROOT, "firmware", "config.json"), encoding="utf-8") as f:
            self.assertEqual(ids(json.load(f)), [])


if __name__ == "__main__":
    unittest.main()
