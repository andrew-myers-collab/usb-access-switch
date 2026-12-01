"""Shared test setup. Never import board or usb_hid here."""
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

BASE = {"key": "SPACE", "mode": "momentary", "debounce_ms": 20, "long_press_ms": 800,
        "long_press_key": "ENTER", "repeat_ms": 0, "active_low": True}


def cfg(**kw):
    c = dict(BASE)
    c.update(kw)
    return c


def run_cli(script, *args):
    """Run a tool as a subprocess. Return (exit code, stdout)."""
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", script)] + list(args),
                       capture_output=True, text=True, cwd=ROOT)
    return p.returncode, p.stdout


def feed(core, samples):
    """Feed (t, raw) samples one by one. Return a list of (t, action, key)."""
    out = []
    for t, raw in samples:
        out += [(t,) + a for a in core.update(t, raw)]
    return out


def ticks(start, end, raw):
    return [(t, raw) for t in range(start, end + 1)]
