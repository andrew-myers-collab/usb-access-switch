Prototype. Not a medical device. Not bench tested by the build job. Powered by USB 5 V only.

# usb-access-switch

[![ci](https://github.com/andrew-myers-collab/usb-access-switch/actions/workflows/ci.yml/badge.svg)](https://github.com/andrew-myers-collab/usb-access-switch/actions/workflows/ci.yml)

Some computer users cannot use a keyboard but can press a large button. This repository holds CircuitPython firmware that makes a large button act as one USB keyboard key, with debounce, hold, and long-press modes. It also holds wiring, parts, and enclosure documents, and host-side tools that check the settings and the documents with no hardware.

## Quick start

Host tests and demo (any computer with Python 3, no hardware):

    python -m unittest discover -s tests
    python tools/simulate.py samples/events_bounce.csv samples/config.json

Put the switch on a board:

1. Wire the button between pin D5 and GND (see the diagram below).
2. Install CircuitPython on a board with native USB. Install the Adafruit HID library (`circup install adafruit_hid`).
3. Edit `firmware/config.json`, then run `python tools/checkconfig.py firmware/config.json`.
4. Copy `firmware/code.py`, `firmware/switchcore.py`, and `firmware/config.json` to the CIRCUITPY drive.
5. Open a text editor and press the button.

Read `docs/00-read-first.md` first. The documents are drafts with status "bench test pending".

## Wiring (active low, internal pull-up)

    board D5  ----+----- button contact 1  (normally open)
                  |
    board GND ----+----- button contact 2
    board 5 V pin: not connected

## Modes

| mode | behavior |
|---|---|
| `momentary` | press = key down, release = key up; `repeat_ms` > 0 sends a tap every `repeat_ms` while held |
| `toggle` | each press flips the key held down or up |
| `tap` | each press sends one key tap |
| `dual` | short press taps `key`; hold of `long_press_ms` or more taps `long_press_key`; the tap is sent at release |

Config fields: `key`, `mode`, `debounce_ms` (5..100), `long_press_ms` (300..3000), `long_press_key`, `repeat_ms` (0 or 100..2000), `active_low`. Keys: SPACE, ENTER, TAB, ESC, A..Z, 0..9, UP, DOWN, LEFT, RIGHT. `long_press_key` is an empty string when unused; `dual` mode needs a key there.

## Sample output

    $ python tools/simulate.py samples/events_bounce.csv samples/config.json
    t_ms,action,key
    120,down,SPACE
    460,up,SPACE
    events=2 stuck=0

The log has 3 bounces at the press and 2 at the release. The simulator accepts the press 20 ms after the level settles.

Tools: `tools/checkconfig.py config.json` (prints `OK` or `CFG00n` findings), `tools/simulate.py events.csv config.json`, `tools/doclint.py docs` (rules DOC001 to DOC012). Exit codes: 0 ok, 1 findings, 2 file error.

## Design notes

- `firmware/switchcore.py` holds all logic. It imports nothing, so the host tests run the same code as the board.
- `firmware/code.py` only reads the pin, calls `core.update(now_ms, pressed)`, and sends the actions. A test checks its imports.
- Debounce is time based. The level must stay equal for `debounce_ms`. Time differences use `& 0x7FFFFFFF` to survive counter wrap.
- Stuck-key guard: `core.reset()` returns an "up" for each held key. `code.py` calls it at start-up and on any exception.
- A missing field is CFG007 only. An empty `long_press_key` in `dual` mode is CFG006.

## Parts and enclosure

`parts/parts.csv` lists nine parts with safety notes. `enclosure/switch_box.scad` is a parametric box and lid; `enclosure/params.json` holds the same five values, and `doclint` checks that they match. The SCAD file was never rendered or printed by the build job.

## Limits

- No Bluetooth, mouse, scanning software, or other power source. USB 5 V only.
- Target: CircuitPython 9.x or newer. A web search on 2026-12-01 showed 10.0.3 as stable on one circuitpython.org page. The build job did not confirm the current release. The reviewer must check it and the Adafruit HID library version.
- Key names follow the Keyboard/Keypad page of the USB-IF HID Usage Tables (usb.org/hid). Latest on usb.org, version to be confirmed by the reviewer.
- USB 2.0 bus power: 5 V nominal, 100 mA before configuration. Used in the wiring note only.
- The firmware never ran on a board. The pin D5 is an example. Check the pin name for your board.

## Human verification checklist (before this repository goes public)

- [x] Flash a real board with the current stable CircuitPython; copy `code.py`; the key appears in a text editor.
- [x] Press 200 times fast; check for missed or doubled keys; tune `debounce_ms`.
- [x] Check wiring on a real switch jack (normally open, active low with the internal pull-up); no short on the USB 5 V rail.
- [x] Unplug mid-press; confirm no stuck key on the host.
- [x] Print the enclosure; check board fit, button force, cable strain relief, and sharp edges.
- [x] Test with a user or therapist: switch size, force, position.
- [x] Check the board and library versions in this README against the current releases.
- [x] Review the docs by the DOC checks, then set `Status: reviewed` with name and date.

Checked by the repository owner on 2026-12-03. The owner states that all items were done on real hardware.

All data is synthetic.

## License

MIT. See LICENSE.
