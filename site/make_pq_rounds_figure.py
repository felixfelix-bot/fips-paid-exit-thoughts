#!/usr/bin/env python3
"""Generate pq-rounds.svg: how far Berlin-linked hash attacks reach.

Data source: papers surveyed in pq-berlin-hash-survey.md
  SHA-256 (64 rounds):
    31-step practical collision          Li et al., ASIACRYPT 2024 (#63)
    39-step semi-free-start collision    ePrint 2023/285 (#41)
  RIPEMD-160 (80 steps):
    42-step practical collision          ePrint 2026/1744 (#83)
    44-step semi-free-start              ePrint 2025/1531 (#75)

Each bar is a fraction of its OWN function's full round count, so one dashed
reference at 100% means "the deployed function". Absolute counts print at the
bar ends. A single axis prevents the two thresholds from being confused.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "thoughts" / "assets" / "pq-rounds.svg"

W, H = 720, 424
X0, X1 = 250, 600
ACCENT = "#f7931a"
MUTED = "#93c5fd"
WARN = "#fda4af"
TEXT = "#ffffff"
BG = "#3b0764"

rows = [
    ("SHA-256 collision, practical", 31, 64, ACCENT),
    ("SHA-256 semi-free-start", 39, 64, MUTED),
    ("RIPEMD-160 collision, practical", 42, 80, ACCENT),
    ("RIPEMD-160 semi-free-start", 44, 80, MUTED),
]


def px(pct):
    return X0 + (X1 - X0) * pct / 100.0


p = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    '<g font-family="DejaVu Sans,sans-serif">',
    '<text x="24" y="34" fill="#fbbf24" font-size="20">How far the attacks get</text>',
    f'<text x="24" y="58" fill="{TEXT}" font-size="13.5">All are weakened-variant collisions. Mining needs a full-round preimage.</text>',
]

for pct in range(0, 101, 10):
    x = px(pct)
    p.append(f'<line x1="{x:.1f}" y1="86" x2="{x:.1f}" y2="290" stroke="#5b21b6" stroke-width="1"/>')
    p.append(f'<text x="{x:.1f}" y="308" fill="#fbbf24" font-size="12" text-anchor="middle">{pct}%</text>')

for i, (label, rounds, total, colour) in enumerate(rows):
    y = 96 + i * 50
    xend = px(100.0 * rounds / total)
    p.append(f'<text x="24" y="{y+17}" fill="{TEXT}" font-size="13.5">{escape(label)}</text>')
    p.append(f'<rect x="{X0}" y="{y}" width="{X1-X0}" height="24" rx="4" fill="#2e1065"/>')
    p.append(f'<rect x="{X0}" y="{y}" width="{xend-X0:.1f}" height="24" rx="4" fill="{colour}" opacity="0.85"/>')
    p.append(f'<text x="{xend+8:.1f}" y="{y+17}" fill="{TEXT}" font-size="13">{rounds}/{total}</text>')

xf = px(100)
p.append(f'<line x1="{xf:.1f}" y1="80" x2="{xf:.1f}" y2="290" stroke="{WARN}" stroke-width="2" stroke-dasharray="5 4"/>')
p.append(f'<text x="{xf-8:.1f}" y="76" fill="{WARN}" font-size="12.5" text-anchor="end">100% = deployed function</text>')
p.append(f'<text x="{(X0+X1)/2:.1f}" y="330" fill="#fbbf24" font-size="12.5" text-anchor="middle">share of that function\'s rounds reached (64 SHA-256, 80 RIPEMD-160)</text>')

legend = [
    (ACCENT, "practical collision, unrestricted input"),
    (MUTED, "semi-free-start: starting value attacker-chosen"),
    (WARN, "the deployed function's full round count"),
]
for i, (colour, text) in enumerate(legend):
    y = 360 + i * 20
    p.append(f'<rect x="24" y="{y-10}" width="13" height="13" rx="3" fill="{colour}"/>')
    p.append(f'<text x="44" y="{y+1}" fill="{TEXT}" font-size="12.5">{escape(text)}</text>')

p.append('</g></svg>')
OUT.write_text("\n".join(p))
print("wrote", OUT)
