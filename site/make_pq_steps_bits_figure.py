#!/usr/bin/env python3
"""Generate pq-steps-bits.svg/.png: one RIPEMD-160 step can cost many bits.

Data source: thoughts/pq-berlin-hash-survey.md, which records the 2025/1531
semi-free-start line as 43-step at 2^62.3 and 44-step at 2^76.9. The figure is
deterministic and uses log2(complexity), not measured wall-clock time.
"""
from pathlib import Path
import subprocess

ASSETS = Path(__file__).resolve().parent.parent / "thoughts" / "assets"
OUT = ASSETS / "pq-steps-bits.svg"

W, H = 720, 360
X0, X1 = 210, 650
TOP, BAR = 96, 44
MAX_BITS = 80.0
ACCENT = "#f7931a"
MUTED = "#93c5fd"
TEXT = "#ffffff"
BG = "#3b0764"

rows = [
    ("43 steps of 80", 62.3, MUTED),
    ("44 steps of 80", 76.9, ACCENT),
]


def x(bits):
    return X0 + (X1 - X0) * bits / MAX_BITS


p = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    '<g font-family="DejaVu Sans,sans-serif">',
    '<text x="24" y="34" fill="#fbbf24" font-size="20">One more step is not one more bit</text>',
    f'<text x="24" y="58" fill="{TEXT}" font-size="13.5">RIPEMD-160 semi-free-start line: reported log2 complexity</text>',
]

for bits in (0, 20, 40, 60, 80):
    xx = x(bits)
    p.append(f'<line x1="{xx:.1f}" y1="80" x2="{xx:.1f}" y2="230" stroke="#5b21b6" stroke-width="1"/>')
    p.append(f'<text x="{xx:.1f}" y="250" fill="#fbbf24" font-size="12" text-anchor="middle">2^{bits}</text>')

for i, (label, bits, colour) in enumerate(rows):
    y = TOP + i * 66
    p.append(f'<text x="24" y="{y+27}" fill="{TEXT}" font-size="14">{label}</text>')
    p.append(f'<rect x="{X0}" y="{y}" width="{X1-X0}" height="{BAR}" rx="4" fill="#2e1065"/>')
    p.append(f'<rect x="{X0}" y="{y}" width="{x(bits)-X0:.1f}" height="{BAR}" rx="4" fill="{colour}" opacity="0.9"/>')
    p.append(f'<text x="{x(bits)+8:.1f}" y="{y+27}" fill="{TEXT}" font-size="14">2^{bits}</text>')

p.append(f'<text x="{(X0+X1)/2:.1f}" y="286" fill="#fbbf24" font-size="12.5" text-anchor="middle">reported log2 cost (bits of work)</text>')
p.append(f'<line x1="{x(62.3):.1f}" y1="72" x2="{x(76.9):.1f}" y2="72" stroke="{ACCENT}" stroke-width="2"/>')
p.append(f'<text x="{(x(62.3)+x(76.9))/2:.1f}" y="66" fill="{ACCENT}" font-size="12.5" text-anchor="middle">+1 step = +14.6 bits</text>')
p.append(f'<text x="24" y="322" fill="{TEXT}" font-size="12.5">Not a same-model leaderboard: reduced-step results only. Mining needs a full-round preimage.</text>')
p.append('</g></svg>')

OUT.write_text("\n".join(p))
subprocess.run(
    ["rsvg-convert", "-w", str(W * 2), "-o", str(OUT.with_suffix(".png")), str(OUT)],
    check=True,
)
print("wrote", OUT, "and", OUT.with_suffix(".png"))
