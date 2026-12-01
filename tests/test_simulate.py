import os
import tempfile
import unittest

from helpers import ROOT, run_cli

S = os.path.join(ROOT, "samples")


class SimulateTests(unittest.TestCase):
    def test_bounce_output(self):
        code, out = run_cli("simulate.py", os.path.join(S, "events_bounce.csv"), os.path.join(S, "config.json"))
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(),
                         ["t_ms,action,key", "120,down,SPACE", "460,up,SPACE", "events=2 stuck=0"])

    def test_long_dual(self):
        code, out = run_cli("simulate.py", os.path.join(S, "events_long.csv"), os.path.join(S, "config_dual.json"))
        self.assertEqual(code, 0)
        lines = out.splitlines()
        self.assertEqual(lines[1:-1], ["320,down,SPACE", "320,up,SPACE", "2020,down,ENTER", "2020,up,ENTER"])
        self.assertEqual(lines[-1], "events=4 stuck=0")

    def test_stuck(self):
        code, out = run_cli("simulate.py", os.path.join(S, "events_stuck.csv"), os.path.join(S, "config.json"))
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines()[-1], "events=1 stuck=1")

    def test_exit_codes(self):
        code, _ = run_cli("simulate.py", os.path.join(S, "nope.csv"), os.path.join(S, "config.json"))
        self.assertEqual(code, 2)
        code, out = run_cli("simulate.py", os.path.join(S, "events_bounce.csv"),
                            os.path.join(S, "bad_config_CFG002.json"))
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("CFG002"))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bad.csv")
            with open(p, "w") as f:
                f.write("t_ms,raw\n0,0\nabc,1\n")
            code, _ = run_cli("simulate.py", p, os.path.join(S, "config.json"))
            self.assertEqual(code, 2)
        code, _ = run_cli("simulate.py", os.path.join(S, "config.json"))
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
