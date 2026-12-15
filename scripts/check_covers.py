"""Fail if any cover SVG has text that leaves the picture, overlaps other text, touches the edge of its box,
is too small to read on a card, or has less than 4.5:1 contrast with the cover's background. Also fail if
a cover's embedded font does not load, or if a cover changes colour with the device theme (covers load as
images and cannot see the site's theme button, so their colours must be fixed).

    py scripts/check_covers.py        # needs Playwright

Each SVG is rendered inline at card size (344 px wide) in light and dark.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAD = 8  # minimum gap, in SVG units, between text and the edge of the box it sits in
MIN_SIZE = 36  # SVG units; about 10 px on a 344 px card, 12 px on a desktop card
MIN_CONTRAST = 4.5

JS = """([pad, minSize, minContrast]) => {
  const svg = document.querySelector('svg'), m = svg.getScreenCTM().inverse(), errs = [];
  const box = el => { const r = el.getBoundingClientRect();
    const a = new DOMPoint(r.left, r.top).matrixTransform(m), b = new DOMPoint(r.right, r.bottom).matrixTransform(m);
    return {x1: a.x, y1: a.y, x2: b.x, y2: b.y, s: (el.textContent || el.getAttribute('class') || '').trim(), el}; };
  const rgb = c => c.match(/[\\d.]+/g).slice(0, 3).map(Number);
  const lum = c => { const [r, g, b] = rgb(c).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
    return .2126 * r + .7152 * g + .0722 * b; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); };
  const bg = getComputedStyle(svg.querySelector('rect')).fill;
  const [W, H] = svg.getAttribute('viewBox').split(' ').slice(2).map(Number);
  const texts = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim()).map(box);
  const rects = [...svg.querySelectorAll('rect.box')].map(box);
  texts.forEach((t, i) => {
    const cs = getComputedStyle(t.el);
    if (parseFloat(cs.fontSize) < minSize) errs.push(`too small (${cs.fontSize}): "${t.s}"`);
    const under = [...svg.querySelectorAll('rect')].reverse().find(r => { const b = box(r), cx = (t.x1 + t.x2) / 2, cy = (t.y1 + t.y2) / 2;
      return cx > b.x1 && cx < b.x2 && cy > b.y1 && cy < b.y2; });
    const c = ratio(cs.fill, under ? getComputedStyle(under).fill : bg);
    if (c < minContrast) errs.push(`contrast ${c.toFixed(2)}: "${t.s}"`);
    if (t.x1 < 0 || t.y1 < 0 || t.x2 > W || t.y2 > H) errs.push(`outside the picture: "${t.s}"`);
    texts.slice(i + 1).forEach(u => {
      if (t.x1 < u.x2 && u.x1 < t.x2 && t.y1 < u.y2 && u.y1 < t.y2) errs.push(`overlap: "${t.s}" and "${u.s}"`); });
    const cx = (t.x1 + t.x2) / 2, cy = (t.y1 + t.y2) / 2;
    rects.filter(r => cx > r.x1 && cx < r.x2 && cy > r.y1 && cy < r.y2).forEach(r => {
      if (t.x1 < r.x1 + pad || t.x2 > r.x2 - pad || t.y1 < r.y1 + pad / 2 || t.y2 > r.y2 - pad / 2) errs.push(`touches its box: "${t.s}"`); });
  });
  return errs;
}"""


def main():
    covers = sorted((ROOT / "img/projects").glob("*/cover.svg"))
    bad = 0
    for f in covers:
        if "prefers-color-scheme" in f.read_text(encoding="utf-8"):
            bad += 1
            print(f"{f.parent.name}: changes colour with the device theme")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            pg = b.new_page(viewport={"width": 400, "height": 300}, color_scheme=scheme)
            for f in covers:
                svg = f.read_text(encoding="utf-8").replace('width="1200" height="750"', 'width="344" height="215"', 1)
                pg.set_content(f"<!doctype html><body style='margin:0'>{svg}</body>")
                fonts = pg.evaluate("document.fonts.ready.then(fs => [...fs].map(x => x.status))")
                if not fonts or any(s != "loaded" for s in fonts):
                    bad += 1
                    print(f"{scheme} {f.parent.name}: embedded font did not load ({fonts})")
                for err in pg.evaluate(JS, [PAD, MIN_SIZE, MIN_CONTRAST]):
                    bad += 1
                    print(f"{scheme} {f.parent.name}: {err}")
            pg.close()
        b.close()
    if bad:
        sys.exit(f"{bad} problem(s) on the covers")
    print(f"{len(covers)} covers, light and dark: fixed colours, fonts load, no text outside the picture, no overlaps, "
          f"no text touching its box, text at least {MIN_SIZE} units and {MIN_CONTRAST}:1 contrast")


if __name__ == "__main__":
    main()
