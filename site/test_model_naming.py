#!/usr/bin/env python3
"""Guard the A/B convention used by the note and its figure sources.

Model A = customer AND seller run FIPS (the customer is a mesh peer).
Model B = only the seller runs FIPS (the customer is carried, MAC only).

Run with:  python3 site/test_model_naming.py
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIGURES = Path.home() / "reports" / "fips"


def flat(text):
    return re.sub(r"\s+", " ", text)


class PhoneModelNaming(unittest.TestCase):
    def test_note(self):
        text = flat((ROOT / "thoughts/selling-wifi-from-a-phone.md").read_text(encoding="utf-8"))
        self.assertIn("## Model A: the customer runs FIPS", text)
        self.assertIn("## Model B: the customer has only a MAC", text)
        self.assertIn("**Model A** — the customer runs FIPS too", text)
        self.assertIn("**Model B** — the customer has only a MAC address", text)

    @unittest.skipUnless(FIGURES.is_dir(), "local figure-source directory is absent")
    def test_figures(self):
        text = (FIGURES / "phone-gate-models.svg").read_text(encoding="utf-8")
        self.assertIn("Model A — customer runs fips2go too", text)
        self.assertIn("Model B — customer has only a MAC", text)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    unittest.main(verbosity=2)
