import unittest

from helpers import cfg, feed, ticks
from switchcore import SwitchCore, elapsed


class DebounceTests(unittest.TestCase):
    def test_clean_press(self):
        core = SwitchCore(cfg())
        ev = feed(core, ticks(0, 50, 0) + ticks(51, 200, 1))
        self.assertEqual(ev, [(71, "down", "SPACE")])

    def test_bounce_rejected(self):
        core = SwitchCore(cfg())
        s = ticks(0, 9, 0) + [(10, 1), (12, 0), (14, 1), (16, 0)] + ticks(17, 60, 0)
        self.assertEqual(feed(core, s), [])

    def test_glitch_rejected(self):
        core = SwitchCore(cfg())
        s = ticks(0, 9, 0) + ticks(10, 13, 1) + ticks(14, 100, 0)
        self.assertEqual(feed(core, s), [])

    def test_wraparound(self):
        core = SwitchCore(cfg())
        start = 0x7FFFFFF0
        s = [((start + i) & 0x7FFFFFFF, 0 if i < 5 else 1) for i in range(60)]
        ev = feed(core, s)
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0][1:], ("down", "SPACE"))
        self.assertEqual(elapsed(5, 0x7FFFFFF0), 21)

    def test_release_bounce(self):
        core = SwitchCore(cfg())
        s = (ticks(0, 100, 1) + [(101, 0), (103, 1), (105, 0), (107, 1)]
             + ticks(108, 150, 1) + ticks(151, 200, 0))
        ev = feed(core, s)
        self.assertEqual([e[1:] for e in ev], [("down", "SPACE"), ("up", "SPACE")])
        self.assertEqual(ev[1][0], 171)

    def test_exact_threshold(self):
        core = SwitchCore(cfg(debounce_ms=20))
        self.assertEqual(feed(core, [(0, 0), (10, 1), (29, 1)]), [])
        self.assertEqual(feed(core, [(30, 1)]), [(30, "down", "SPACE")])


if __name__ == "__main__":
    unittest.main()
