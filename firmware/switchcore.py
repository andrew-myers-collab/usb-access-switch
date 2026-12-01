"""Pure-Python core of the USB access switch.

This file imports nothing. It runs on a host computer and on CircuitPython.
"""

MASK = 0x7FFFFFFF  # millisecond counter wraps at 31 bits

# Key name -> attribute name of adafruit_hid Keycode.
KEYCODE_ATTR = {
    "SPACE": "SPACE", "ENTER": "ENTER", "TAB": "TAB", "ESC": "ESCAPE",
    "UP": "UP_ARROW", "DOWN": "DOWN_ARROW",
    "LEFT": "LEFT_ARROW", "RIGHT": "RIGHT_ARROW",
}
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    KEYCODE_ATTR[_c] = _c
for _i, _n in enumerate(("ZERO", "ONE", "TWO", "THREE", "FOUR",
                         "FIVE", "SIX", "SEVEN", "EIGHT", "NINE")):
    KEYCODE_ATTR[str(_i)] = _n

KEYS = tuple(KEYCODE_ATTR)
MODES = ("momentary", "toggle", "tap", "dual")


def elapsed(now_ms, then_ms):
    """Return the time from then_ms to now_ms, safe across counter wrap."""
    return (now_ms - then_ms) & MASK


class SwitchCore:
    """Turn raw button levels into key actions: ("down"|"up"|"tap", key)."""

    def __init__(self, cfg):
        self.key = cfg["key"]
        self.mode = cfg["mode"]
        self.debounce_ms = cfg["debounce_ms"]
        self.long_press_ms = cfg["long_press_ms"]
        self.long_key = cfg.get("long_press_key") or ""
        self.repeat_ms = cfg.get("repeat_ms", 0)
        self.active_low = cfg.get("active_low", True)
        self.held = []
        self._clear()

    def _clear(self):
        self._started = False
        self._raw = False
        self._since = 0
        self._stable = False
        self._press_at = 0
        self._rep_at = 0
        self._count = 0

    def pressed_from_level(self, level):
        """Convert a pin level to a pressed flag."""
        return (not level) if self.active_low else bool(level)

    def reset(self):
        """Return an "up" for every held key and clear all state."""
        ups = [("up", k) for k in self.held]
        self.held = []
        self._clear()
        return ups

    def update(self, now_ms, raw_pressed):
        """Feed one sample. Return the list of actions to send."""
        raw = bool(raw_pressed)
        if not self._started:
            self._started = True
            self._raw = raw
            self._since = now_ms
        actions = []
        accepted = False
        if raw != self._raw:
            self._raw = raw
            self._since = now_ms
        elif raw != self._stable and elapsed(now_ms, self._since) >= self.debounce_ms:
            self._stable = raw
            accepted = True
            if raw:
                actions += self._on_press(now_ms)
            else:
                actions += self._on_release(now_ms)
        if (not accepted and self._stable and self.mode == "momentary"
                and self.repeat_ms > 0):
            while elapsed(now_ms, self._rep_at) >= self.repeat_ms:
                actions.append(("tap", self.key))
                self._rep_at = (self._rep_at + self.repeat_ms) & MASK
        return actions

    def _down(self, key):
        if key not in self.held:
            self.held.append(key)
        return ("down", key)

    def _up(self, key):
        if key in self.held:
            self.held.remove(key)
        return ("up", key)

    def _on_press(self, now_ms):
        self._press_at = now_ms
        self._rep_at = now_ms
        if self.mode == "momentary":
            return [self._down(self.key)]
        if self.mode == "toggle":
            self._count += 1
            if self._count % 2 == 1:
                return [self._down(self.key)]
            return [self._up(self.key)]
        if self.mode == "tap":
            return [("down", self.key), ("up", self.key)]
        return []  # dual: act on release

    def _on_release(self, now_ms):
        if self.mode == "momentary":
            return [self._up(self.key)]
        if self.mode == "dual":
            if elapsed(now_ms, self._press_at) < self.long_press_ms:
                key = self.key
            else:
                key = self.long_key
            return [("down", key), ("up", key)]
        return []
