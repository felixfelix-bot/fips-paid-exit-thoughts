"""Content/embedding regression tests; run generator --check for browser geometry."""
import importlib.util
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('phone_figures', ROOT / 'site/figures/phone_exit_diagrams.py')
assert spec is not None and spec.loader is not None
figures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(figures)


class PhoneExitFigures(unittest.TestCase):
    def test_assets_match_generator_and_scope(self):
        for stem, svg in figures.figures():
            with self.subTest(stem=stem):
                ET.fromstring(svg)
                self.assertEqual((ROOT / 'thoughts/assets' / (stem + '.svg')).read_text(), svg + '\n')
                self.assertGreater((ROOT / 'thoughts/assets' / (stem + '.png')).stat().st_size, 1000)
                self.assertNotIn('64 flows', svg)
                self.assertNotIn('buyer', svg)
        path = dict(figures.figures())['phone-exit-path']
        for label in ('no payments', '1–16 MiB', 'off by default', 'one flow per engine lifetime', 'test still pending'):
            self.assertIn(label, path)

    def test_post_embeds_both_and_preserves_readiness(self):
        post = (ROOT / 'thoughts/phone-exit-demo.md').read_text()
        for stem, _ in figures.figures():
            self.assertIn(f'href="assets/{stem}.png"', post)
            self.assertIn(f'src="assets/{stem}.svg"', post)
        self.assertEqual(post.count('<figure class="wide-scroll">'), 2)
        self.assertIn('**Not verified: a real authenticated mesh peer sending traffic to the phone.**', post)
        self.assertIn('relayed peer packets are not read from that fd', post)


if __name__ == '__main__':
    unittest.main()
