"""Check config.json. Print OK or one finding per line: CFG00n <message>.

Exit codes: 0 ok, 1 findings, 2 file error.
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "firmware"))
from switchcore import KEYS, MODES  # noqa: E402

FIELDS = {
    "key": str, "mode": str, "debounce_ms": int, "long_press_ms": int,
    "long_press_key": str, "repeat_ms": int, "active_low": bool,
}


def _type_ok(value, want):
    if want is int:
        return isinstance(value, int) and not isinstance(value, bool)
    return isinstance(value, want)


def check(cfg):
    """Return a list of (id, message) findings for a parsed config."""
    if not isinstance(cfg, dict):
        return [("CFG008", "top level must be a JSON object")]
    out = []
    missing = [f for f in FIELDS if f not in cfg]
    extra = [k for k in cfg if k not in FIELDS]
    if missing or extra:
        out.append(("CFG007", "missing fields: %s; extra fields: %s" % (
            ", ".join(missing) or "none", ", ".join(extra) or "none")))
    good = set()
    for name, want in FIELDS.items():
        if name in cfg:
            if _type_ok(cfg[name], want):
                good.add(name)
            else:
                out.append(("CFG008", "%s must be of type %s" % (name, want.__name__)))
    if "key" in good and cfg["key"] not in KEYS:
        out.append(("CFG001", "unknown key %r" % cfg["key"]))
    if "mode" in good and cfg["mode"] not in MODES:
        out.append(("CFG002", "unknown mode %r" % cfg["mode"]))
    deb_ok = False
    if "debounce_ms" in good:
        if 5 <= cfg["debounce_ms"] <= 100:
            deb_ok = True
        else:
            out.append(("CFG003", "debounce_ms must be 5 to 100"))
    if "long_press_ms" in good:
        lp = cfg["long_press_ms"]
        if not 300 <= lp <= 3000:
            out.append(("CFG004", "long_press_ms must be 300 to 3000"))
        elif deb_ok and lp <= 2 * cfg["debounce_ms"]:
            out.append(("CFG004", "long_press_ms must be more than twice debounce_ms"))
    if "repeat_ms" in good:
        r = cfg["repeat_ms"]
        if r != 0 and not 100 <= r <= 2000:
            out.append(("CFG005", "repeat_ms must be 0 or 100 to 2000"))
        elif r != 0 and "mode" in good and cfg["mode"] != "momentary":
            out.append(("CFG005", "repeat_ms is only valid in momentary mode"))
    if "long_press_key" in good:
        lk = cfg["long_press_key"]
        if lk == "":
            if "mode" in good and cfg["mode"] == "dual":
                out.append(("CFG006", "dual mode needs long_press_key"))
        elif lk not in KEYS:
            out.append(("CFG001", "unknown long_press_key %r" % lk))
    return out


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv):
    if len(argv) != 1:
        print("usage: checkconfig.py config.json", file=sys.stderr)
        return 2
    try:
        cfg = load(argv[0])
    except (OSError, ValueError) as err:
        print("error: %s" % err, file=sys.stderr)
        return 2
    findings = check(cfg)
    if not findings:
        print("OK")
        return 0
    for fid, msg in findings:
        print("%s %s" % (fid, msg))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
