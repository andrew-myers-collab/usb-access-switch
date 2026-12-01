# CircuitPython firmware. All logic lives in switchcore.py.
# Install the HID library with: circup install adafruit_hid
# (or copy the adafruit_hid folder from the CircuitPython library bundle to /lib).
import json
import time

import board
import digitalio
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

from switchcore import KEYCODE_ATTR, SwitchCore

PIN = board.D5  # change to the pin you wired; see docs/01-wiring.md


def send(kbd, actions):
    for action, key in actions:
        code = getattr(Keycode, KEYCODE_ATTR[key])
        if action == "down":
            kbd.press(code)
        elif action == "up":
            kbd.release(code)
        else:
            kbd.press(code)
            kbd.release(code)


def run():
    with open("config.json") as f:
        cfg = json.load(f)
    core = SwitchCore(cfg)
    kbd = Keyboard(usb_hid.devices)
    pin = digitalio.DigitalInOut(PIN)
    pin.direction = digitalio.Direction.INPUT
    pin.pull = digitalio.Pull.UP if cfg["active_low"] else digitalio.Pull.DOWN
    send(kbd, core.reset())
    kbd.release_all()
    try:
        while True:
            now = time.monotonic_ns() // 1000000
            send(kbd, core.update(now, core.pressed_from_level(pin.value)))
    except Exception:
        send(kbd, core.reset())
        kbd.release_all()
        raise


run()
