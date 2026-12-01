import unittest

from helpers import cfg, feed, ticks
from switchcore import SwitchCore


def press_release(core, press_at, release_at, tail=40):
    """Hold the button from press_at to release_at (raw ms), then wait."""
    s = (ticks(0, press_at - 1, 0) + ticks(press_at, release_at - 1, 1)
         + ticks(release_at, release_at + tail, 0))
    return feed(core, s)


class ModeTests(unittest.TestCase):
    def test_momentary(self):
        ev = press_release(SwitchCore(cfg()), 50, 300)
        self.assertEqual(ev, [(70, "down", "SPACE"), (320, "up", "SPACE")])

    def test_toggle_parity(self):
        core = SwitchCore(cfg(mode="toggle"))
        out = []
        t = 0
        for _ in range(3):
            out += feed(core, ticks(t, t + 49, 0) + ticks(t + 50, t + 149, 1))
            t += 150
        out += feed(core, ticks(t, t + 49, 0))
        self.assertEqual([e[1] for e in out], ["down", "up", "down"])
        self.assertEqual(core.held, ["SPACE"])

    def test_tap(self):
        ev = press_release(SwitchCore(cfg(mode="tap")), 50, 300)
        self.assertEqual(ev, [(70, "down", "SPACE"), (70, "up", "SPACE")])

    def test_dual_short(self):
        ev = press_release(SwitchCore(cfg(mode="dual")), 50, 350)
        self.assertEqual([e[1:] for e in ev], [("down", "SPACE"), ("up", "SPACE")])
        self.assertEqual(ev[0][0], 370)

    def test_dual_long(self):
        ev = press_release(SwitchCore(cfg(mode="dual")), 50, 1250)
        self.assertEqual([e[1:] for e in ev], [("down", "ENTER"), ("up", "ENTER")])
        self.assertEqual(ev[0][0], 1270)

    def test_dual_emits_at_release_not_timeout(self):
        core = SwitchCore(cfg(mode="dual"))
        ev = feed(core, ticks(0, 49, 0) + ticks(50, 2000, 1))
        self.assertEqual(ev, [])

    def test_dual_boundary(self):
        ev = press_release(SwitchCore(cfg(mode="dual", long_press_ms=800)), 50, 50 + 800)
        self.assertEqual(ev[0][2], "ENTER")
        ev = press_release(SwitchCore(cfg(mode="dual")), 50, 50 + 799)
        self.assertEqual(ev[0][2], "SPACE")

    def test_repeat(self):
        core = SwitchCore(cfg(repeat_ms=200))
        ev = press_release(core, 50, 800)
        taps = [e[0] for e in ev if e[1] == "tap"]
        self.assertEqual(taps, [270, 470, 670])
        self.assertEqual(ev[0][1], "down")
        self.assertEqual(ev[-1][1], "up")

    def test_no_repeat_when_zero(self):
        ev = press_release(SwitchCore(cfg(repeat_ms=0)), 50, 2000)
        self.assertEqual([e[1] for e in ev], ["down", "up"])

    def test_reset_releases_all(self):
        core = SwitchCore(cfg())
        feed(core, ticks(0, 49, 0) + ticks(50, 200, 1))
        self.assertEqual(core.held, ["SPACE"])
        self.assertEqual(core.reset(), [("up", "SPACE")])
        self.assertEqual(core.held, [])
        self.assertEqual(core.reset(), [])

    def test_reset_toggle_held(self):
        core = SwitchCore(cfg(mode="toggle"))
        feed(core, ticks(0, 49, 0) + ticks(50, 200, 1))
        self.assertEqual(core.reset(), [("up", "SPACE")])

    def test_pressed_from_level(self):
        self.assertTrue(SwitchCore(cfg()).pressed_from_level(False))
        self.assertFalse(SwitchCore(cfg()).pressed_from_level(True))
        self.assertTrue(SwitchCore(cfg(active_low=False)).pressed_from_level(True))


if __name__ == "__main__":
    unittest.main()
