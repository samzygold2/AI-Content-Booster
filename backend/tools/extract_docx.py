#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path

try:
    from docx import Document  # type: ignore
except Exception as e:  # pragma: no cover
    sys.stderr.write("Missing dependency: python-docx. Install with: py -3 -m pip install --user python-docx\n")
    raise


def extract_text(docx_path: Path) -> str:
    doc = Document(str(docx_path))
    lines: list[str] = []

    # Paragraphs
    for p in doc.paragraphs:
        txt = (p.text or "").strip()
        if txt:
            lines.append(txt)

    # Tables (flatten rows)
    for table in getattr(doc, "tables", []) or []:
        for row in table.rows:
            cells = []
            for cell in row.cells:
                ctext = (cell.text or "").strip()
                cells.append(ctext)
            row_txt = "\t".join(cells).strip()
            if row_txt:
                lines.append(row_txt)

    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) < 2:
        sys.stderr.write("Usage: extract_docx.py <path-to-docx>\n")
        return 2

    docx_path = Path(sys.argv[1]).expanduser()
    if not docx_path.exists():
        sys.stderr.write(f"File not found: {docx_path}\n")
        return 2

    try:
        text = extract_text(docx_path)
    except Exception as e:
        sys.stderr.write(f"Error reading docx: {e}\n")
        return 1

    # Print to stdout for capture
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
