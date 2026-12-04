#!/usr/bin/env python3
"""Direction and claim guards for the D2/D4/D5 balloon figures.

Written BEFORE the corrections and observed failing against the pre-fix
generator: quote arrows pointed up, D2 carried an unsupported "8 KB stack"
line and a wallet-on-flight assumption, D5 presented an established shared
session core and blurred serial framing with the on-air protocol.

The test regenerates the figures through the generator itself into a
scratch directory (rsvg-convert renders the PNGs), so it guards the
generator rather than a stale committed artifact, then checks:

  D4  C, B, A, Client stacked top to bottom: quote arrows point DOWN
      (toward the client), payment arrows point UP (toward the hops);
      captions and aria-label match the arrows.
  D2  no "8 KB stack" restriction, no wallet-on-flight assumption; the
      standalone exit stays a separate, unverified port.
  D5  serial framing is shown as host-to-board, distinct from the on-air
      protocol; no established shared session core is claimed.
  PNG endpoints exist, are non-empty, and are 2x the SVG viewBox.
  Committed SVGs are byte-identical to fresh generator output (no drift).

This file checks directions and claims only. It is NOT a layout-collision
guard and passing it is NOT evidence of clean layout.
"""

import re
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_balloon_figures as gen  # noqa: E402

COMMITTED = HERE.parent / "assets"


def regen(tmp):
    gen.OUT = Path(tmp)
    sizes = {}
    for fn in (gen.fig_companion, gen.fig_quote_flow, gen.fig_boundaries):
        stem, size = fn()
        sizes[stem] = size
    figs = {s: (gen.OUT / f"{s}.svg").read_text() for s in sizes}
    return figs, sizes


def arrows(svg):
    """(x1, y1, x2, y2) of every accent-stroke line; the arrowhead sits at (x2, y2)."""
    pat = (r'<line x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)" '
           r'stroke="' + re.escape(gen.ACC) + r'"')
    return [tuple(float(g) for g in m.groups()) for m in re.finditer(pat, svg)]


def texts(svg):
    return " | ".join(t for _, t in re.findall(r'<text class="(\w+)"[^>]*>([^<]*)</text>', svg))


def png_size(path):
    b = path.read_bytes()
    assert b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR", f"{path}: not a PNG"
    return struct.unpack(">II", b[16:24])


def test_d4_directions(figs, sizes, tmp):
    svg = figs["balloon-quote-payment-flow"]
    quote = [a for a in arrows(svg) if a[0] > 300]   # right-hand column
    pay = [a for a in arrows(svg) if a[0] <= 300]    # left-hand column
    assert len(quote) == 3, f"expected 3 quote arrows, got {len(quote)}"
    assert len(pay) == 3, f"expected 3 payment arrows, got {len(pay)}"
    for x1, y1, x2, y2 in quote:
        assert y2 > y1, f"quote arrow must point DOWN, got ({x1},{y1})->({x2},{y2})"
    for x1, y1, x2, y2 in pay:
        assert y2 < y1, f"payment arrow must point UP, got ({x1},{y1})->({x2},{y2})"
    flat = texts(svg)
    for needed in ("QUOTES FLOW DOWN, PAYMENTS FLOW UP",
                   "quotes flow down", "payments flow up"):
        assert needed in flat, f"missing caption: {needed}"
    for banned in ("quotes flow up", "payments flow down", "QUOTES COMPOSE UPSTREAM"):
        assert banned not in flat, f"stale caption still present: {banned}"
    assert "Quotes flow down to the client" in svg, "aria-label still describes old direction"


def test_d2_claims(figs, sizes, tmp):
    flat = texts(figs["balloon-companion-vs-standalone"]).lower()
    for banned in ("8 kb", "8kb", "would need to fit", "wallet + seed", "flight payload"):
        assert banned not in flat, f"unsupported D2 claim still present: {banned}"
    for needed in ("unverified port", "not present in bridge firmware", "none measured"):
        assert needed in flat, f"missing grounded D2 line: {needed}"


def test_d5_claims(figs, sizes, tmp):
    svg = figs["balloon-protocol-boundaries"]
    flat = texts(svg)
    for banned in ("Protocol + session core", "rnode-modem-core shape",
                   "The shared part is the codec and session shape"):
        assert banned not in flat, f"stale D5 claim still present: {banned}"
    low = flat.lower()
    assert "serial" in low, "D5 must label the formats as serial (host to board)"
    assert "on-air" in low, "D5 must separate the on-air protocol from serial framing"
    assert "No shared session core or serial framing is claimed here." in flat, \
        "D5 must disclaim a shared session core"
    assert "On-air protocol is a separate layer" in flat, \
        "D5 must state the on-air protocol is a separate layer"


def test_png_endpoints(figs, sizes, tmp):
    for stem, size in sizes.items():
        p = gen.OUT / f"{stem}.png"
        assert p.exists() and size > 0, f"{stem}: PNG missing or empty"
        m = re.search(r'viewBox="0 0 (\d+) (\d+)"', figs[stem])
        w, h = png_size(p)
        assert (w, h) == (2 * int(m.group(1)), 2 * int(m.group(2))), \
            f"{stem}: PNG {w}x{h} != 2x SVG {m.group(1)}x{m.group(2)}"


def test_no_asset_drift(figs, sizes, tmp):
    for stem in sizes:
        committed = COMMITTED / f"{stem}.svg"
        assert committed.exists(), f"{stem}.svg not committed"
        assert committed.read_text() == figs[stem], \
            f"{stem}.svg committed asset differs from generator output; regenerate"


TESTS = [
    ("D4 quote/payment directions", test_d4_directions),
    ("D2 unsupported claims removed", test_d2_claims),
    ("D5 serial vs on-air, no shared session core", test_d5_claims),
    ("PNG endpoints rendered at 2x SVG", test_png_endpoints),
    ("committed SVGs match generator", test_no_asset_drift),
]


def main():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        figs, sizes = regen(tmp)
        for name, fn in TESTS:
            try:
                fn(figs, sizes, tmp)
                print(f"PASS  {name}")
            except AssertionError as e:
                failures.append(name)
                print(f"FAIL  {name}: {e}")
    print(f"{len(TESTS) - len(failures)}/{len(TESTS)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
