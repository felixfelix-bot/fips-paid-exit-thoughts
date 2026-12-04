# Balloon figures: first milestone evidence

Scope: two new SVG assets, two placeholder replacements, one browser guard. No source/prototype changes. SVGs appear inline in the article as accessible image figures with captions.

## Executed checks

- `python3 site/build.py`: built 19 pages.
- Both SVGs parsed with Python ElementTree.
- `python3 site/test_model_naming.py`: 2 tests passed.
- `git diff --check`: passed.
- Browser: Chromium 151.0.7922.34, explicitly launched from an existing executable.
- Viewports 1280, 390, 320: both actual article image references loaded; rendered widths 360, 354, 284 respectively; no horizontal figure overflow.
- Browser SVG `getBBox`: topology 19 text nodes / 25 shapes, costs 18 text nodes / 11 shapes. Zero text-text collisions, partial text-shape collisions or text outside viewBox. Intended containment inside background/node rectangles is exempt.
- Fresh rendered-image vision checks: topology at 390 and costs at 320 both returned `VERDICT: CLEAN`. The vision tool did not disclose a served model ID; none is claimed.
- Initial element screenshots contained the site's sticky header over the figure. Capture was corrected to document-coordinate clips at scroll zero, without changing production CSS.

## Reproduction

Build first, then run:

```sh
PLAYWRIGHT_MODULE=/home/c08r4d0r/repos/archy-test-harness/node_modules/playwright \
CHROMIUM_EXECUTABLE=/home/c08r4d0r/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome \
EVIDENCE_DIR=/home/c08r4d0r/.hermes/profiles/manager/cache/scratch/balloon-figures-evidence \
node site/test_balloon_figures.cjs
```

Dependencies are external; no package manifest or lockfile changed. Supply local existing paths on other machines. Evidence directory holds six screenshots and `results.json` (local, ephemeral; not published assets).

Reviewed PNG SHA-256:

- `390-0.png`: `7c42665e2a4acd35c0486d17464e68fb4472d845fc0dffc1d4f23a1b280d721a`
- `320-1.png`: `5b0e7bf1d054738982a687c7377769f413e193406fd7c7ffad40593a9db017e3`

## Deferred

The larger illustration suite is not delivered. The article explicitly retains Linux-companion-versus-ESP32-only and quote/payment-flow placeholders. The requested third remaining figure is not named in this article's current placeholders; its identity needs confirmation. The existing roadmap's four-illustration/text-only wording is unchanged because this milestone is restricted to the two requested insertions. No radio, legal, payment implementation or prototype execution is validated by these diagrams.
