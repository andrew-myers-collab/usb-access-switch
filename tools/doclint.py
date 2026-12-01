"""Lint the document set. Print OK or one finding per line: DOCnnn file:line message.

Usage: doclint.py <docs folder or one .md file>
Exit codes: 0 ok, 1 findings, 2 file error.
A single file skips the whole-set rules DOC008 and DOC011.
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
HEADER_KEYS = ("Title", "Doc-ID", "Revision", "Status", "Reviewed-By", "Reviewed-Date")
SECTIONS = ("Purpose", "Safety", "Parts and tools", "Steps", "Check your work",
            "If it does not work", "References")
STRICT = re.compile(r"^0[1345]-")  # documents that follow the full section layout
FORBIDDEN = re.compile(r"\b(mains|120\s?V|230\s?V|wall outlet|lithium|LiPo|battery)\b", re.I)
PART_REF = re.compile(r"\[(P-\d{3})\]")
VOLT = re.compile(r"(\d+(?:\.\d+)?)\s?V\b")
STEP = re.compile(r"^\s*(\d+)\.\s+(.*)$")
PARAMS = ("button_diameter_mm", "wall_mm", "board_length_mm", "board_width_mm", "cable_hole_mm")


def parse_header(lines):
    head = {}
    for line in lines:
        m = re.match(r"^([A-Za-z-]+):\s*(.*)$", line)
        if not line.strip() or not m:
            break
        head[m.group(1)] = m.group(2).strip()
    return head


def sections(lines):
    """Return a list of (name, start index) for each '## ' heading."""
    return [(l[3:].strip(), i) for i, l in enumerate(lines) if l.startswith("## ")]


def body(lines, secs, name):
    """Return (start index, lines) of the named section body, or None."""
    for n, (sname, start) in enumerate(secs):
        if sname == name:
            end = secs[n + 1][1] if n + 1 < len(secs) else len(lines)
            return start + 1, lines[start + 1:end]
    return None


def lint_doc(path, parts):
    """Return a list of (id, line, message) for one document."""
    name = os.path.basename(path)
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    out = []
    head = parse_header(lines)
    missing = [k for k in HEADER_KEYS if k not in head]
    if missing:
        out.append(("DOC001", 1, "missing header keys: " + ", ".join(missing)))
    if head.get("Status", "").lower() == "reviewed":
        who = head.get("Reviewed-By", "")
        when = head.get("Reviewed-Date", "")
        if who in ("", "-", "none", "tbd") or not re.match(r"^\d{4}-\d{2}-\d{2}$", when):
            out.append(("DOC002", 1, "Status reviewed needs Reviewed-By and Reviewed-Date (YYYY-MM-DD)"))
    secs = sections(lines)
    steps = body(lines, secs, "Steps")
    if STRICT.match(name):
        found = [s for s, _ in secs if s in SECTIONS]
        if found != list(SECTIONS):
            out.append(("DOC003", 1, "sections must be, in order: " + ", ".join(SECTIONS)))
        safety = body(lines, secs, "Safety")
        if safety:
            first = next(((safety[0] + i, l) for i, l in enumerate(safety[1]) if l.strip()), None)
            if not first or not first[1].lstrip().startswith(("WARNING:", "CAUTION:")):
                out.append(("DOC004", first[0] + 1 if first else safety[0], "first line under Safety must start WARNING: or CAUTION:"))
        if steps:
            nums = [(steps[0] + i, int(m.group(1)), m.group(2))
                    for i, l in enumerate(steps[1]) for m in [STEP.match(l)] if m]
            if not nums or not nums[0][2].startswith("Safety:"):
                out.append(("DOC005", nums[0][0] + 1 if nums else steps[0], "first numbered step must start Safety:"))
            for n, (idx, num, _) in enumerate(nums):
                if num != n + 1:
                    out.append(("DOC006", idx + 1, "step numbers must be consecutive; expected %d, found %d" % (n + 1, num)))
                    break
    for i, line in enumerate(lines):
        for ref in PART_REF.findall(line):
            if ref not in parts:
                out.append(("DOC007", i + 1, "part %s is not in parts.csv" % ref))
        if not line.lstrip().startswith("WARNING:"):
            m = FORBIDDEN.search(line)
            if m:
                out.append(("DOC009", i + 1, "forbidden word %r outside a WARNING: line" % m.group(1)))
    if steps:
        for i, line in enumerate(steps[1]):
            for v in VOLT.findall(line):
                if float(v) > 5:
                    out.append(("DOC010", steps[0] + i + 1, "voltage %s V is above 5 V" % v))
    if name == "00-read-first.md" and "Status: bench test pending" not in [l.strip() for l in lines]:
        out.append(("DOC012", 1, "missing the line 'Status: bench test pending'"))
    return out, set(PART_REF.findall("\n".join(lines)))


def read_parts(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [r["part_id"] for r in csv.DictReader(f)]


def scad_params(path):
    vals = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^\s*(\w+)\s*=\s*([0-9.]+)\s*;", line)
            if m and m.group(1) in PARAMS:
                vals[m.group(1)] = float(m.group(2))
    return vals


def check_enclosure(base):
    """DOC011: compare params.json with the top parameters of the .scad file."""
    pj = os.path.join(base, "params.json")
    sc = os.path.join(base, "switch_box.scad")
    if not (os.path.exists(pj) and os.path.exists(sc)):
        return [("DOC011", 1, "enclosure/params.json or switch_box.scad is missing")]
    with open(pj, encoding="utf-8") as f:
        want = {k: float(v) for k, v in json.load(f).items()}
    got = scad_params(sc)
    if want != got:
        return [("DOC011", 1, "params.json differs from switch_box.scad: %s vs %s" % (want, got))]
    return []


def lint(target, parts_path=None):
    """Return a list of (file, id, line, message). Raise OSError on a file error."""
    is_dir = os.path.isdir(target)
    files = (sorted(os.path.join(target, n) for n in os.listdir(target) if n.endswith(".md"))
             if is_dir else [target])
    if parts_path is None:
        local = os.path.join(target if is_dir else os.path.dirname(target), "parts.csv")
        parts_path = local if os.path.exists(local) else os.path.join(ROOT, "parts", "parts.csv")
    parts = read_parts(parts_path)
    found, cited = [], set()
    for path in files:
        res, refs = lint_doc(path, parts)
        cited |= refs
        found += [(path, i, ln, m) for i, ln, m in res]
    if is_dir:
        for pid in parts:
            if pid not in cited:
                found.append((parts_path, "DOC008", 1, "part %s is not cited in any document" % pid))
        base = os.path.join(target, "..", "enclosure")
        if os.path.isdir(base):
            found += [(base, i, ln, m) for i, ln, m in check_enclosure(base)]
    return found


def main(argv):
    if len(argv) != 1:
        print("usage: doclint.py <docs folder or file>", file=sys.stderr)
        return 2
    try:
        found = lint(argv[0])
    except (OSError, KeyError, ValueError) as err:
        print("error: %s" % err, file=sys.stderr)
        return 2
    if not found:
        print("OK")
        return 0
    for path, fid, line, msg in found:
        print("%s %s:%d %s" % (fid, os.path.basename(path), line, msg))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
