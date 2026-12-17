#!/usr/bin/env python3
"""Validate local README image references and SVG assets using the standard library."""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
IMAGE_RE = re.compile(
    r"!\[[^\]]*\]\(([^)]+)\)|<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']",
    re.IGNORECASE,
)


def main() -> int:
    errors: list[str] = []
    references = IMAGE_RE.findall(README.read_text(encoding="utf-8"))
    local_paths = [a or b for a, b in references]
    for raw in local_paths:
        path = raw.split("#", 1)[0].split("?", 1)[0]
        if not path or path.startswith(("https://", "http://", "data:")):
            continue
        target = (ROOT / path.lstrip("/")).resolve()
        if ROOT.resolve() not in target.parents and target != ROOT.resolve():
            errors.append(f"README image path escapes repository: {raw}")
        elif not target.is_file():
            errors.append(f"README image does not exist: {raw}")

    svg_files = sorted((ROOT / "assets").rglob("*.svg"))
    for svg in svg_files:
        try:
            ET.parse(svg)
        except (ET.ParseError, OSError) as exc:
            errors.append(f"Invalid SVG {svg.relative_to(ROOT)}: {exc}")

    if errors:
        print("\n".join(f"ERROR: {item}" for item in errors), file=sys.stderr)
        return 1
    print(
        f"Validated {len(local_paths)} README image references "
        f"and {len(svg_files)} SVG assets."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
