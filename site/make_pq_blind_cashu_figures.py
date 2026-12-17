#!/usr/bin/env python3
"""Generate the three SVG figures for the blind-PQ Cashu lessons.

Each figure is 640 px wide with >=18 px labels so it stays legible when the
reading column scales it to 390 px. Colours follow the existing PQ series:
green = wallet/secret, amber = mint/public, blue = verify/proof, pink = warning.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "thoughts" / "assets"
BG = "#3b0764"
SURFACE = "#4c1d95"
DARK = "#2e1065"
GREEN = "#86efac"
AMBER = "#fbbf24"
BLUE = "#93c5fd"
PINK = "#fda4af"
WHITE = "#ffffff"
ORANGE = "#f7931a"


def box(x, y, w, h, colour):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
        f'fill="{SURFACE}" stroke="{colour}" stroke-width="2"/>'
    )


def text(x, y, size, colour, value, weight=None):
    extra = f' font-weight="{weight}"' if weight else ""
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}"{extra}>'
        f"{escape(value)}</text>"
    )


def arrow(x, y0, y1):
    return (
        f'<path d="M{x} {y0} v{y1 - y0 - 7} m-6 6 l6 6 6 -6" '
        f'stroke="{ORANGE}" stroke-width="2" fill="none"/>'
    )


def svg(w, h, parts):
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">'
    )
    body = [
        head,
        f'<rect width="{w}" height="{h}" fill="{BG}"/>',
        '<g font-family="DejaVu Sans,sans-serif">',
    ]
    body.extend(parts)
    body.append("</g></svg>")
    return "\n".join(body)


def figure_a():
    p = [
        text(24, 40, 24, AMBER, "Cashu notation: one coin, two eras"),
        text(24, 66, 18, BLUE, "Same letters, different jobs — check the keyset version."),
        box(24, 84, 592, 245, GREEN),
        text(42, 114, 18, GREEN, "HISTORICAL BDHKE · additive"),
        text(42, 146, 20, WHITE, "Mint: secret k, public K = k·G"),
        text(42, 176, 20, WHITE, "Wallet: pick r, send B = Y + r·G"),
        text(42, 206, 20, WHITE, "Mint: C′ = k·B = kY + rK"),
        text(42, 236, 20, WHITE, "Wallet: C = C′ − rK = kY"),
        text(42, 268, 18, AMBER, "One-time mask rK cancels; mint never sees Y."),
        text(42, 300, 18, AMBER, "C = kY is the mint's signature on Y."),
        box(24, 349, 592, 280, AMBER),
        text(42, 379, 18, AMBER, "CURRENT BLS12-381 v3 · multiplicative"),
        text(42, 413, 20, WHITE, "Mint: secret a, public K = a·g₂"),
        text(42, 445, 20, WHITE, "Wallet: Y = hash_to_curve(x)"),
        text(42, 477, 20, WHITE, "send B_ = r·Y"),
        text(42, 509, 20, WHITE, "Mint: C_ = a·B_ = arY"),
        text(42, 541, 20, WHITE, "Wallet: C = r⁻¹·C_ = aY"),
        text(42, 573, 20, WHITE, "Check: e(C, g₂) = e(Y, K)"),
        text(42, 605, 18, AMBER, "r⁻¹ multiplies the mask away; no subtraction."),
        box(24, 643, 592, 97, PINK),
        text(42, 671, 18, PINK, "WARNING · field names mislead"),
        text(42, 698, 19, WHITE, "Proof.secret is a public key, not a private scalar."),
        text(42, 723, 19, WHITE, "Spending needs its Schnorr signature too."),
    ]
    return svg(640, 760, p)


def figure_b():
    p = [
        text(24, 40, 24, AMBER, "Generic blind PQ signature pattern"),
        text(24, 66, 18, BLUE, "Fischlin-style: commit, ordinary signature, NIZK proof"),
        box(24, 86, 592, 98, GREEN),
        text(42, 114, 18, GREEN, "1 · COMMIT · wallet"),
        text(42, 143, 20, WHITE, "Seal the coin secret in a commitment."),
        text(42, 169, 20, WHITE, "Mint sees only a random-looking value."),
        arrow(320, 184, 202),
        box(24, 204, 592, 98, AMBER),
        text(42, 232, 18, AMBER, "2 · SIGN · mint"),
        text(42, 261, 20, WHITE, "Ordinary PQ signature on the commitment"),
        text(42, 287, 20, WHITE, "or on a signing target derived from it."),
        arrow(320, 302, 320),
        box(24, 322, 592, 98, BLUE),
        text(42, 350, 18, BLUE, "3 · KEEP HIDDEN · wallet"),
        text(42, 379, 20, WHITE, "Wallet keeps opening + signature secret."),
        text(42, 405, 20, WHITE, "There is no group-algebra mask to subtract."),
        arrow(320, 420, 438),
        box(24, 440, 592, 114, GREEN),
        text(42, 468, 18, GREEN, "4 · PROVE AND SPEND · NIZK"),
        text(42, 497, 20, WHITE, "Prove a valid signature exists on a committed"),
        text(42, 523, 20, WHITE, "coin, bound to a spend identifier."),
        text(42, 549, 20, WHITE, "Mint verifies and records that identifier."),
        arrow(320, 554, 572),
        box(24, 574, 592, 116, PINK),
        text(42, 602, 18, PINK, "5 · CAUTION"),
        text(42, 631, 20, WHITE, "Sizes and assumptions differ by family."),
        text(42, 657, 20, WHITE, "No QROM theorem is assumed here; nothing"),
        text(42, 683, 20, WHITE, "on this page is audited or deployed."),
    ]
    return svg(640, 710, p)


def figure_c():
    p = [
        text(24, 40, 24, AMBER, "Two live Cashu drafts — different jobs"),
        text(24, 66, 18, BLUE, "NUT-501: blind issuance. NUT-504: spend fallback."),
        box(24, 86, 592, 204, GREEN),
        text(42, 116, 18, GREEN, "NUT-501 · Keyset V4 (version byte 03)"),
        text(42, 150, 20, WHITE, "Hybrid blind issuance: BLS + PQ halves."),
        text(42, 180, 20, WHITE, "Wallet commits B_pq with 32-byte r_pq."),
        text(42, 210, 20, WHITE, "Mint returns C_ and 119-byte raw C_pq_."),
        text(42, 240, 20, WHITE, "Both halves MUST verify on issue and spend."),
        text(42, 272, 18, GREEN, "Issuance proof hides B_pq and C_pq_."),
        box(24, 308, 592, 172, BLUE),
        text(42, 338, 18, BLUE, "NUT-504 · SHRINCS leaf (0x01)"),
        text(42, 372, 20, WHITE, "Hash-based key protects a spend condition."),
        text(42, 402, 20, WHITE, "Post-quantum fallback on the proof secret."),
        text(42, 432, 20, WHITE, "NOT blind issuance: the mint's blind"),
        text(42, 460, 20, WHITE, "signature and keyset are unchanged."),
        box(24, 498, 592, 120, PINK),
        text(42, 526, 18, PINK, "NOT PQ ECASH BY ITSELF"),
        text(42, 554, 20, WHITE, "A PQ receipt or PQ-signed voucher authenticates"),
        text(42, 580, 20, WHITE, "a statement; it is linkable and not blind."),
        text(42, 604, 18, PINK, "Open drafts; unmerged; not audited or deployed."),
    ]
    return svg(640, 642, p)


def main():
    for name, fn in (
        ("pq-cashu-notation.svg", figure_a),
        ("pq-blind-signature-flow.svg", figure_b),
        ("pq-nut501-nut504.svg", figure_c),
    ):
        path = OUT / name
        path.write_text(fn())
        print("wrote", path)


if __name__ == "__main__":
    main()
