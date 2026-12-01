"""Replay a raw button log through SwitchCore and print the key events.

Usage: simulate.py events.csv config.json
Output: t_ms,action,key lines, then "events=N stuck=M".
Exit codes: 0 ok, 1 invalid config, 2 file error.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "firmware"))
import checkconfig  # noqa: E402
from switchcore import SwitchCore  # noqa: E402

MAX_SPAN_MS = 3600000


def read_events(path):
    """Return a list of (t_ms, raw) rows. Raise ValueError on bad data."""
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, row in enumerate(csv.reader(f), 1):
            if not row or not "".join(row).strip():
                continue
            if n == 1 and row[0].strip() == "t_ms":
                continue
            try:
                t, raw = int(row[0]), int(row[1])
            except (ValueError, IndexError):
                raise ValueError("line %d: expected t_ms,raw" % n)
            if raw not in (0, 1):
                raise ValueError("line %d: raw must be 0 or 1" % n)
            if rows and t < rows[-1][0]:
                raise ValueError("line %d: time goes backward" % n)
            rows.append((t, raw))
    if not rows:
        raise ValueError("no events")
    if rows[-1][0] - rows[0][0] > MAX_SPAN_MS:
        raise ValueError("log is longer than %d ms" % MAX_SPAN_MS)
    return rows


def simulate(rows, cfg):
    """Return (events, stuck). events is a list of (t_ms, action, key)."""
    core = SwitchCore(cfg)
    events = []
    i = 0
    level = 0
    end = rows[-1][0] + cfg["debounce_ms"] + 1
    for t in range(rows[0][0], end + 1):
        while i < len(rows) and rows[i][0] <= t:
            level = rows[i][1]
            i += 1
        for action, key in core.update(t, bool(level)):
            events.append((t, action, key))
    stuck = len(core.reset())
    return events, stuck


def main(argv):
    if len(argv) != 2:
        print("usage: simulate.py events.csv config.json", file=sys.stderr)
        return 2
    try:
        cfg = checkconfig.load(argv[1])
        rows = read_events(argv[0])
    except (OSError, ValueError) as err:
        print("error: %s" % err, file=sys.stderr)
        return 2
    findings = checkconfig.check(cfg)
    if findings:
        for fid, msg in findings:
            print("%s %s" % (fid, msg))
        return 1
    events, stuck = simulate(rows, cfg)
    print("t_ms,action,key")
    for t, action, key in events:
        print("%d,%s,%s" % (t, action, key))
    print("events=%d stuck=%d" % (len(events), stuck))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
