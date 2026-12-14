#!/usr/bin/env python3
"""Render a format's example to PDF and save its first pages as the README snapshot.

Usage: snapshot.py <format> [pages]

Validates formats/examples/<format>.md, renders it with render-themed-docs, and writes
docs/formats/<format>.png (git-ignored) at the repository root: the first `pages` pages (default 2)
side by side. Needs pandoc, a PDF engine (LibreOffice or typst) and PyMuPDF.
Publish it to the assets branch with publish_snapshots.sh.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REPO = SKILL.parent.parent
RENDER = REPO / "skills" / "render-themed-docs" / "assets" / "render.sh"


def main(argv):
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    name, pages = argv[1], int(argv[2]) if len(argv) == 3 else 2
    example = SKILL / "formats" / "examples" / f"{name}.md"
    if not example.exists():
        print(f"no example at {example}", file=sys.stderr)
        return 2
    if subprocess.run([sys.executable, str(HERE / "validate.py"), name, str(example)]).returncode:
        print("example does not validate; fix it first", file=sys.stderr)
        return 1

    import fitz  # PyMuPDF

    out = REPO / "docs" / "formats" / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(RENDER), str(example), "pdf", tmp], check=True)
        doc = fitz.open(Path(tmp) / f"{name}.pdf")
        shots = [p.get_pixmap(dpi=90) for p in list(doc)[:pages]]
        gap = 24
        w = sum(s.width for s in shots) + gap * (len(shots) + 1)
        h = max(s.height for s in shots) + gap * 2
        sheet = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, w, h), False)
        sheet.set_rect(sheet.irect, (226, 228, 232))
        x = gap
        for s in shots:
            s.set_origin(x, gap)
            sheet.copy(s, s.irect)
            x += s.width + gap
        sheet.save(out)
    print(out.relative_to(REPO))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
