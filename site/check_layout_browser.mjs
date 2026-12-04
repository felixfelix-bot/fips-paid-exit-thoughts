// Desktop + mobile layout checks on the built balloon articles.
// Measures real rendered geometry: page overflow, image load, aspect distortion,
// and whether a too-wide image is contained in a scrollable figure.
import { chromium } from 'playwright';

const BASE = 'http://127.0.0.1:8034';
const PAGES = ['balloon-payments.html', 'shared-radio-bridge.html'];
const VIEWPORTS = [
  { name: 'desktop', width: 1280, height: 900 },
  { name: 'mobile', width: 390, height: 844 },
];

const browser = await chromium.launch({ executablePath: process.env.PW_CHROME || undefined });
let defects = 0;

for (const vp of VIEWPORTS) {
  const ctx = await browser.newContext({ viewport: { width: vp.width, height: vp.height } });
  for (const page of PAGES) {
    const tab = await ctx.newPage();
    await tab.goto(`${BASE}/${page}`, { waitUntil: 'networkidle' });
    const r = await tab.evaluate(() => {
      const doc = document.documentElement;
      const figures = [...document.querySelectorAll('figure')].map((f) => {
        const img = f.querySelector('img');
        const fb = f.getBoundingClientRect();
        const ib = img ? img.getBoundingClientRect() : null;
        const cs = getComputedStyle(f);
        return {
          src: img?.getAttribute('src') ?? null,
          loaded: img ? img.complete && img.naturalWidth > 0 : false,
          naturalW: img?.naturalWidth ?? 0,
          naturalH: img?.naturalHeight ?? 0,
          figureW: Math.round(fb.width),
          imgW: ib ? Math.round(ib.width) : 0,
          imgH: ib ? Math.round(ib.height) : 0,
          scrollable: cs.overflowX === 'auto' || cs.overflowX === 'scroll',
          // how legible is the smallest art when squeezed? <1 means shrunk
          scale: ib && img?.naturalWidth ? ib.width / img.naturalWidth : 1,
        };
      });
      return { scrollW: doc.scrollWidth, clientW: doc.clientWidth, figures };
    });
    await tab.close();

    console.log(`\n== ${vp.name} ${page}  scrollW=${r.scrollW} clientW=${r.clientW}`);
    if (r.scrollW > r.clientW + 1) {
      console.log(`  DEFECT page-horizontal-overflow ${r.scrollW - r.clientW}px`);
      defects++;
    }
    for (const f of r.figures) {
      const drift = f.naturalH && f.imgH
        ? Math.abs(f.naturalW / f.naturalH - f.imgW / f.imgH) / (f.naturalW / f.naturalH) : 0;
      const squeezed = f.imgW < f.figureW - 1;
      const overflowsFigure = f.imgW > f.figureW + 1;
      console.log(
        `  ${f.src} loaded=${f.loaded} fig=${f.figureW}px img=${f.imgW}x${f.imgH}` +
        ` scale=${(f.scale * 100).toFixed(0)}% scroll=${f.scrollable} drift=${(drift * 100).toFixed(1)}%`
      );
      if (!f.loaded) { console.log(`    DEFECT image-not-loaded`); defects++; }
      if (drift > 0.02) { console.log(`    DEFECT aspect-distortion`); defects++; }
      // A wide image is fine ONLY if the figure scrolls it (contained), otherwise
      // either it overflows the page or it was shrunk below legibility.
      if (overflowsFigure && !f.scrollable) {
        console.log(`    DEFECT image-overflows-non-scrollable-figure`); defects++;
      }
      if (f.scale < 0.55) {
        console.log(`    DEFECT illegible-squeeze scale=${(f.scale * 100).toFixed(0)}%`); defects++;
      }
    }
  }
  await ctx.close();
}
await browser.close();
console.log(`\nDEFECTS: ${defects}`);
process.exit(defects ? 1 : 0);
