#!/usr/bin/env python3
"""Every <img> referenced by the built HTML must exist in the built assets dir,
and no article may still carry a placeholder marker.

Run after `python3 site/build.py`. Exit 1 on any defect.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"

PLACEHOLDER = re.compile(r"[Pp]ending illustration|text-only stage")


def main() -> int:
    if not PUBLIC.is_dir():
        print("FAIL: no built site; run python3 site/build.py first")
        return 1

    defects = []
    pages = sorted(PUBLIC.glob("*.html"))
    if not pages:
        print("FAIL: no HTML pages built")
        return 1

    for page in pages:
        html = page.read_text()

        for m in PLACEHOLDER.finditer(html):
            defects.append(f"PLACEHOLDER {page.name}: {m.group(0)!r}")

        for src in re.findall(r'<img[^>]+src="([^"]+)"', html):
            if src.startswith(("http://", "https://", "data:")):
                continue
            target = (PUBLIC / src).resolve()
            if not target.is_file():
                defects.append(f"MISSING {page.name} -> {src}")
            elif target.stat().st_size == 0:
                defects.append(f"EMPTY {page.name} -> {src}")

    print(f"checked {len(pages)} pages: {len(defects)} defect(s)")
    for d in defects:
        print("  " + d)
    return 1 if defects else 0


if __name__ == "__main__":
    sys.exit(main())
