#!/usr/bin/env python3
"""Figures D2, D4, D5 for the balloon/payments and radio-bridge notes.

Same shape as the sibling generator: stdlib SVG, PNG via rsvg-convert with a
hard failure when no renderer works. Every number in these three figures is
traced to a repo record:

  A=2, B=3, C=1 -> quotes C=1, B=4, A=6   <- thoughts/balloon-payments.md
                                             "Recursive inclusive quotes"
  473 / 535 lines                          <- wc -l, esp32-bridge / rp2040-bridge
  A5 5A | kind | LE len | CRC16, max 2048  <- reference/fips-lr2021 firmware
                                             bridge_protocol.h
  255-byte KISS cap                        <- RNS/Interfaces/KISSInterface.py

Nothing here asserts a compatibility result; the framing figure explicitly
keeps the two wire formats distinct.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

BG = "#fff7ed"
INK = "#3b0764"
ACC = "#f7931a"
CARD = "#ffffff"
MUTED = "#6b21a8"
DASH = "#c2410c"

SANS = "Arial, sans-serif"

STYLE = f"""
    .t{{fill:{INK};font:600 18px {SANS}}}
    .s{{fill:{INK};font:400 14px {SANS}}}
    .m{{fill:{MUTED};font:600 12px {SANS};letter-spacing:.08em}}
    .mono{{fill:{DASH};font:400 13px {SANS}}}
    .big{{fill:{INK};font:600 24px {SANS}}}
    .box{{fill:{CARD};stroke:{INK};stroke-width:2}}
    .box2{{fill:#ffedd5;stroke:{ACC};stroke-width:2.5}}
    .ghost{{fill:none;stroke:{DASH};stroke-width:1.8;stroke-dasharray:7 6}}
"""


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Fig:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.parts = []

    def rect(self, x, y, w, h, cls="box", rx=9):
        self.parts.append(
            f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
        )

    def text(self, x, y, s, cls="s", anchor=None):
        a = f' text-anchor="{anchor}"' if anchor else ""
        self.parts.append(f'<text class="{cls}" x="{x}" y="{y}"{a}>{esc(s)}</text>')

    def arrow(self, x1, y1, x2, y2, dashed=False):
        d = ' stroke-dasharray="7 6"' if dashed else ""
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ACC}" '
            f'stroke-width="2.4"{d}/>'
        )
        import math

        ang = math.atan2(y2 - y1, x2 - x1)
        L, Wd = 12, 5.5
        bx, by = x2 - L * math.cos(ang), y2 - L * math.sin(ang)
        px, py = -math.sin(ang) * Wd, math.cos(ang) * Wd
        self.parts.append(
            f'<polygon points="{x2:.1f},{y2:.1f} {bx+px:.1f},{by+py:.1f} '
            f'{bx-px:.1f},{by-py:.1f}" fill="{ACC}"/>'
        )

    def svg(self):
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{esc(self.label)}">\n'
            f"  <style>{STYLE}  </style>\n"
            f'  <rect width="{self.w}" height="{self.h}" rx="12" fill="{BG}"/>\n'
            '  <g font-family="Arial, sans-serif">\n  '
            + "\n  ".join(self.parts)
            + "\n  </g>\n</svg>\n"
        )

    def save(self, stem):
        svg_p = OUT / f"{stem}.svg"
        svg_p.write_text(self.svg())
        png_p = OUT / f"{stem}.png"
        png_p.unlink(missing_ok=True)
        for cmd in (
            ["rsvg-convert", "-w", str(self.w * 2), "-o", str(png_p), str(svg_p)],
            ["inkscape", str(svg_p), "--export-filename", str(png_p)],
            ["cairosvg", str(svg_p), "-o", str(png_p), "--output-width", str(self.w * 2)],
        ):
            try:
                r = subprocess.run(cmd, capture_output=True, text=True)
            except FileNotFoundError:
                continue
            if r.returncode == 0 and png_p.exists() and png_p.stat().st_size > 0:
                return stem, png_p.stat().st_size
            sys.stderr.write(f"{cmd[0]}: rc={r.returncode} {r.stderr[:300]}\n")
        raise SystemExit(f"FAIL: no renderer produced {png_p}; svg={svg_p}")


# ── D2: Linux companion versus standalone ESP32 ────────────────────────────────
def fig_companion():
    f = Fig(920, 500, "Linux companion runs the exit; the ESP32 is a radio companion")

    f.text(30, 34, "WHERE THE EXIT ACTUALLY RUNS", "m")
    f.text(30, 56, "The radio is one component. The exit is a Linux service.", "s")

    # left card: companion
    f.rect(30, 80, 410, 300, "box2")
    f.text(48, 110, "COMPANION — Linux + ESP32", "t")
    f.text(48, 132, "the shape that exists today", "s")

    rows_left = [
        ("Linux host", "fips-exit daemon, wallet, seed on disk"),
        ("Linux host", "nftables, MTU, routing, OS sockets"),
        ("ESP32", "bridge firmware only — no keys"),
        ("LR2021 / RP2040", "packets in, packets out"),
    ]
    y = 150
    for who, what in rows_left:
        f.rect(48, y, 374, 46, "box")
        f.text(62, y + 20, who, "t")
        f.text(62, y + 38, what, "s")
        y += 54

    f.text(48, 372, "Split by responsibility, not by radio.", "mono")

    # right card: standalone
    f.rect(480, 80, 410, 300, "ghost")
    f.text(498, 110, "STANDALONE — ESP32 only", "t")
    f.text(498, 132, "a separate, unverified port", "s")

    rows_right = [
        ("Exit daemon", "separate port: networking, payment, persistence"),
        ("Wallet", "persistence and recovery need tests"),
        ("NAT + firewall", "not present in bridge firmware"),
        ("Acceptance", "none measured — not assumed"),
    ]
    y = 150
    for who, what in rows_right:
        f.rect(498, y, 374, 46, "ghost")
        f.text(512, y + 20, who, "t")
        f.text(512, y + 38, what, "s")
        y += 54

    f.text(498, 372, "Same radio. Four missing services.", "mono")

    f.rect(30, 400, 860, 70)
    f.text(48, 428, "Moving the daemon to the balloon is not a firmware port; it is a new host.", "s")
    f.text(48, 450, "Bridge firmware moves frames. It does not terminate, route or settle.", "s")
    return f.save("balloon-companion-vs-standalone")


# ── D4: quote and payment flow ─────────────────────────────────────────────────
def fig_quote_flow():
    f = Fig(1020, 560, "Quotes flow down to the client, then consent precedes neighbor payments")

    f.text(30, 34, "QUOTES FLOW DOWN, PAYMENTS FLOW UP", "m")
    f.text(30, 56, "Own costs A=2, B=3, C=1. C quotes 1, B quotes 4, A quotes 6.", "s")

    nx, nw = 96, 300          # node column
    ax = nx + nw              # right-hand (quote) arrow column
    px = nx - 4               # left-hand (payment) arrow column

    nodes = [
        ("C — last hop", "own 1", 120),
        ("B — middle", "own 3", 250),
        ("A — first hop", "own 2", 380),
    ]
    for label, sub, y in nodes:
        f.rect(nx, y, nw, 62, "box2")
        f.text(nx + 16, y + 28, label, "t")
        f.text(nx + 16, y + 50, sub, "s")

    # client
    f.rect(nx, 470, nw, 62, "box")
    f.text(nx + 16, 498, "Client", "t")
    f.text(nx + 16, 520, "pays 6 once, to A", "s")

    # quote arrows downward (to the client), right side
    for label, y1, y2 in (("quote 1", 182, 250), ("quote 4", 312, 380), ("quote 6", 442, 470)):
        c = 12 if y2 - y1 >= 50 else 3          # keep a visible shaft in short gaps
        f.arrow(ax, y1 + c, ax, y2 - c)
        f.text(ax + 14, (y1 + y2) / 2 + 5, label, "mono")

    # payment arrows upward (to the hops), left side
    for label, y1, y2 in (("pays 6", 470, 442), ("pays 4", 380, 312), ("pays 1", 250, 182)):
        c = 12 if y1 - y2 >= 50 else 3
        f.arrow(px, y1 - c, px, y2 + c)
        f.text(px - 12, (y1 + y2) / 2 + 5, label, "mono", "end")

    f.text(ax + 14, 108, "quotes flow down", "m")
    # sits in the open gap between the A box (bottom 442) and the client box
    # (top 470); at 444 the letters straddled the A box's bottom border
    f.text(nx, 459, "payments flow up", "m")

    # consent card
    f.rect(460, 120, 520, 130)
    f.text(478, 148, "BEFORE ANY DEBIT", "m")
    f.text(478, 174, "1. Frozen quote: id, destination, direction,", "s")
    f.text(478, 194, "   total, expiry.", "s")
    f.text(478, 216, "2. Explicit acceptance of that exact quote.", "s")
    f.text(478, 238, "3. Changed terms need fresh consent.", "s")

    # open items
    f.rect(460, 266, 520, 114, "ghost")
    f.text(478, 292, "STILL OPEN", "m")
    f.text(478, 316, "expiry window · repricing on path change", "s")
    f.text(478, 338, "failed delivery · credit limits", "s")
    f.text(478, 360, "reverse traffic and ACK pricing", "s")

    f.text(460, 410, "One retail quote, not a bill per hop.", "mono")
    f.text(460, 432, "Neighbor payments move the same 6 units.", "mono")
    return f.save("balloon-quote-payment-flow")


# ── D5: protocol and driver boundaries ────────────────────────────────────────
def fig_boundaries():
    f = Fig(920, 540, "Host stack to radio, with two distinct wire formats")

    f.text(30, 34, "FOUR LAYERS, TWO WIRE FORMATS", "m")
    f.text(30, 56, "Each layer has one job. The framings are not interchangeable.", "s")

    # Each box is 200px wide with a 14px inset; the "Protocol + sessions"
    # subtitle must wrap or it runs under the next box (observed in the
    # rendered PNG: "...not b" cut off at the Board driver edge).
    layers = [
        ("Host stack", ("fips / RNS, sockets",), 30),
        ("Protocol + sessions", ("candidate lora-bridge-core", "not built"), 245),
        ("Board driver", ("esp32 473 L · rp2040 535 L",), 460),
        ("Radio", ("LR2021 · LoRa / FLRC",), 675),
    ]
    for name, subs, x in layers:
        f.rect(x, 84, 200, 74, "box2")
        f.text(x + 14, 108, name, "t")
        for i, sub in enumerate(subs):
            f.text(x + 14, 128 + i * 17, sub, "s")

    for x in (230, 445, 660):
        f.arrow(x + 1, 121, x + 15, 121)

    f.text(30, 196, "SERIAL FRAMING (HOST TO BOARD) AND ON-AIR PROTOCOL ARE SEPARATE", "m")

    # balloon framing
    f.rect(30, 214, 410, 120, "box")
    f.text(46, 242, "Balloon serial framing", "t")
    f.text(46, 266, "A5 5A | kind | LE length | payload | CRC16", "mono")
    f.text(46, 290, "max 2048 B, CFG and CFG-EXT opcodes", "s")
    f.text(46, 312, "used by both balloon board firmwares", "s")

    # rnode kiss
    f.rect(480, 214, 410, 120, "box")
    f.text(496, 242, "RNode serial KISS", "t")
    f.text(496, 266, "0xC0 frames, 255 B classic cap", "mono")
    f.text(496, 290, "LoRa parameter set, no FLRC bitrate", "s")
    f.text(496, 312, "used by RNS and c6l-modem", "s")

    f.rect(30, 352, 860, 74, "ghost")
    f.text(46, 380, "No shared session core or serial framing is claimed here.", "t")
    f.text(46, 404, "On-air protocol is a separate layer, not shown as settled.", "s")

    f.rect(30, 444, 860, 74)
    f.text(46, 472, "A4 comes before any opcode work: allocations are inventoried first.", "s")
    f.text(46, 494, "Unknown commands must fail loudly, not silently drift.", "s")
    return f.save("balloon-protocol-boundaries")


if __name__ == "__main__":
    for fn in (fig_companion, fig_quote_flow, fig_boundaries):
        stem, size = fn()
        print(f"{stem}: png {size} bytes")
