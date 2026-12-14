#!/usr/bin/env python3
"""Check a markdown document against a document format definition.

Usage:
  validate.py --list                      List available formats.
  validate.py <format> <document.md>      Validate a document. Exit status 1 if there are errors.

A format is formats/<name>.json next to this script's parent directory. See
references/format-spec.md for the schema. Standard library only.
"""
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

FORMATS_DIR = Path(__file__).resolve().parent.parent / "formats"
PLACEHOLDER = re.compile(r"\{\{.*?\}\}")
DATETIME = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) (\S+)$")
DURATION = re.compile(r"^(?:(\d+)d ?)?(?:(\d+)h ?)?(?:(\d+)m)?$")
EMPTY_VALUES = {"", "—", "-"}


def list_formats():
    for path in sorted(FORMATS_DIR.glob("*.json")):
        spec = json.loads(path.read_text())
        print(f"{spec['name']}\t{spec['description']}")


def strip_code_and_comments(text):
    """Return lines with fenced code blocks blanked and HTML comments removed, keeping line numbers."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    out, in_fence = [], False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return out


def split_row(line):
    cells = line.strip().strip("|").split("|")
    return [re.sub(r"^\*\*(.*)\*\*$", r"\1", c.strip()).strip() for c in cells]


def is_separator(line):
    return bool(re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$", line))


def first_table(lines):
    """Return (header, rows) of the first pipe table in lines, or None."""
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            header = split_row(lines[i])
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append(split_row(lines[j]))
                j += 1
            return header, rows
        i += 1
    return None


def parse_dt(value):
    m = DATETIME.match(value)
    if not m:
        return None, None
    return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M"), m.group(2)


def parse_duration(value):
    m = DURATION.match(value)
    if not m or not any(m.groups()):
        return None
    d, h, mins = (int(x or 0) for x in m.groups())
    return d * 1440 + h * 60 + mins


def validate(spec, text):
    errors, warnings = [], []
    raw_lines = text.split("\n")
    lines = strip_code_and_comments(text)

    # Leftover template text.
    for n, line in enumerate(raw_lines, 1):
        if PLACEHOLDER.search(line):
            errors.append(f"line {n}: unfilled placeholder {PLACEHOLDER.search(line).group(0)}")
    if "<!--" in text:
        warnings.append("template guidance comments (<!-- -->) remain; remove them before sharing the source")

    # Title.
    h1 = [(n, l[2:].strip()) for n, l in enumerate(lines) if re.match(r"^# ", l)]
    if len(h1) != 1:
        errors.append(f"expected exactly one '# ' title, found {len(h1)}")
    elif spec.get("title_pattern") and not re.match(spec["title_pattern"], h1[0][1]):
        errors.append(f"title '{h1[0][1]}' does not match {spec['title_pattern']}")

    # Sections (H2) and their line ranges.
    h2 = [(n, l[3:].strip()) for n, l in enumerate(lines) if re.match(r"^## ", l)]
    bounds = {}
    for idx, (n, name) in enumerate(h2):
        end = h2[idx + 1][0] if idx + 1 < len(h2) else len(lines)
        bounds.setdefault(name.lower(), (n + 1, end))

    # Header table: first table between the title and the first section.
    header_spec = spec.get("header")
    if header_spec:
        start = h1[0][0] + 1 if h1 else 0
        stop = h2[0][0] if h2 else len(lines)
        table = first_table(lines[start:stop])
        fields = {}
        if not table:
            errors.append("header table not found between the title and the first section")
        else:
            header, rows = table
            if any(header):  # a table with a named header row: treat that row as data too
                rows = [header] + rows
            for row in rows:
                if len(row) >= 2:
                    fields[row[0].lower()] = row[1]
        known = {f["name"].lower() for f in header_spec["fields"]}
        for key in fields:
            if key not in known:
                warnings.append(f"header: unexpected field '{key}'")
        for f in header_spec["fields"]:
            value = fields.get(f["name"].lower())
            required = f.get("required", False)
            for other, exempt in f.get("required_unless", {}).items():
                required = fields.get(other.lower()) not in exempt
            if value is None or value in EMPTY_VALUES:
                if value is None and (required or f.get("required_unless")):
                    errors.append(f"header: missing field '{f['name']}'")
                elif required:
                    errors.append(f"header: '{f['name']}' is empty")
                continue
            if "enum" in f and value not in f["enum"]:
                errors.append(f"header: '{f['name']}' is '{value}', expected one of {', '.join(f['enum'])}")
            if "pattern" in f and not re.match(f["pattern"], value):
                errors.append(f"header: '{f['name']}' is '{value}', expected {f.get('hint', f['pattern'])}")
        run_checks(spec.get("checks", []), fields, errors, warnings)

    # Section presence and order.
    expected = [s["heading"] for s in spec.get("sections", [])]
    present = [name for _, name in h2]
    present_lower = [p.lower() for p in present]
    for s in spec.get("sections", []):
        if s.get("required") and s["heading"].lower() not in present_lower:
            errors.append(f"missing section '## {s['heading']}'")
    for name in present:
        if name.lower() not in {e.lower() for e in expected}:
            warnings.append(f"unexpected section '## {name}'")
    order = [e for e in expected if e.lower() in present_lower]
    actual = [p for p in present if p.lower() in {e.lower() for e in expected}]
    if [o.lower() for o in order] != [a.lower() for a in actual]:
        errors.append(f"sections out of order; expected: {', '.join(order)}")

    # Per-section content.
    for s in spec.get("sections", []):
        rng = bounds.get(s["heading"].lower())
        if not rng:
            continue
        body = lines[rng[0]:rng[1]]
        if not any(l.strip() for l in body):
            errors.append(f"section '{s['heading']}' is empty")
        sub = {l[4:].strip().lower() for l in body if re.match(r"^### ", l)}
        for name in s.get("subsections", []):
            if name.lower() not in sub:
                warnings.append(f"section '{s['heading']}': missing '### {name}'")
        tspec = s.get("table")
        if tspec:
            check_table(s["heading"], tspec, body, errors)
        if s.get("ordered_list") and not any(re.match(r"^\s*\d+[.)] ", l) for l in body):
            errors.append(f"section '{s['heading']}': numbered steps (1. 2. 3.) not found")

    return errors, warnings


def check_table(section, tspec, body, errors):
    table = first_table(body)
    if not table:
        errors.append(f"section '{section}': table with columns {', '.join(tspec['columns'])} not found")
        return
    header, rows = table
    if [h.lower() for h in header] != [c.lower() for c in tspec["columns"]]:
        errors.append(f"section '{section}': table columns are {', '.join(header)}; expected {', '.join(tspec['columns'])}")
        return
    if len(rows) < tspec.get("min_rows", 0):
        errors.append(f"section '{section}': {len(rows)} table rows, expected at least {tspec['min_rows']}")
    idx = {c.lower(): i for i, c in enumerate(header)}
    for r, row in enumerate(rows, 1):
        for col in tspec.get("required_cells", []):
            i = idx[col.lower()]
            if i >= len(row) or row[i] in EMPTY_VALUES:
                errors.append(f"section '{section}': row {r} has no {col}")


def parse_when(value):
    """Parse 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM TZ' to (datetime, tz or None)."""
    if re.match(r"^\d{4}-\d{2}-\d{2}$", value or ""):
        return datetime.strptime(value, "%Y-%m-%d"), None
    return parse_dt(value or "")


def run_checks(checks, fields, errors, warnings):
    for c in checks:
        if not isinstance(c, dict):
            continue
        report = warnings if c.get("level") == "warning" else errors
        value = fields.get(c["field"].lower(), "")
        when, tz = parse_when(value)
        if c["type"] == "not_before" and when:
            ref, ref_tz = parse_when(fields.get(c["reference"].lower(), ""))
            if ref and tz == ref_tz and when < ref:
                report.append(f"header: '{c['field']}' is earlier than '{c['reference']}'")
        elif c["type"] == "max_age_days" and when:
            age = (date.today() - when.date()).days
            if age > c["days"]:
                report.append(f"header: '{c['field']}' is {age} days old; limit is {c['days']}")
    started, s_tz = parse_dt(fields.get("started", ""))
    if "detected_after_started" in checks:
        detected, d_tz = parse_dt(fields.get("detected", ""))
        if started and detected and s_tz == d_tz and detected < started:
            errors.append("header: 'Detected' is earlier than 'Started'")
    if "duration_matches" in checks:
        resolved, r_tz = parse_dt(fields.get("resolved", ""))
        duration = parse_duration(fields.get("duration", ""))
        if started and resolved and duration is not None:
            if s_tz != r_tz:
                warnings.append("header: 'Started' and 'Resolved' use different timezones; duration not checked")
            else:
                actual = int((resolved - started).total_seconds() // 60)
                if actual < 0:
                    errors.append("header: 'Resolved' is earlier than 'Started'")
                elif actual != duration:
                    h, m = divmod(actual, 60)
                    errors.append(f"header: 'Duration' is {fields['duration']} but Started to Resolved is {h}h {m}m")


def main(argv):
    if len(argv) == 2 and argv[1] == "--list":
        list_formats()
        return 0
    if len(argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    spec_path = FORMATS_DIR / f"{argv[1]}.json"
    if not spec_path.exists():
        print(f"unknown format '{argv[1]}'; run with --list", file=sys.stderr)
        return 2
    spec = json.loads(spec_path.read_text())
    errors, warnings = validate(spec, Path(argv[2]).read_text())
    for e in errors:
        print(f"error: {e}")
    for w in warnings:
        print(f"warning: {w}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
