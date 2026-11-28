"""Fail if any text on a cover SVG leaves the picture, overlaps other text, or touches the edge of its box.

    py scripts/check_covers.py        # needs Playwright

Each SVG is rendered inline at card size (344 px wide) in light and dark.
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAD = 8  # minimum gap, in SVG units, between text and the edge of the box it sits in

JS = """pad => {
  const svg = document.querySelector('svg'), m = svg.getScreenCTM().inverse(), errs = [];
  const box = el => { const r = el.getBoundingClientRect();
    const a = new DOMPoint(r.left, r.top).matrixTransform(m), b = new DOMPoint(r.right, r.bottom).matrixTransform(m);
    return {x1: a.x, y1: a.y, x2: b.x, y2: b.y, s: (el.textContent || el.getAttribute('class')).trim()}; };
  const [W, H] = svg.getAttribute('viewBox').split(' ').slice(2).map(Number);
  const texts = [...svg.querySelectorAll('text')].filter(t => t.textContent.trim()).map(box);
  const rects = [...svg.querySelectorAll('rect.box')].map(box);
  texts.forEach((t, i) => {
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
    with sync_playwright() as p:
        b = p.chromium.launch()
        for scheme in ("light", "dark"):
            pg = b.new_page(viewport={"width": 400, "height": 300}, color_scheme=scheme)
            for f in covers:
                svg = f.read_text(encoding="utf-8").replace('width="1200" height="750"', 'width="344" height="215"')
                pg.set_content(f"<body style='margin:0'>{svg}</body>")
                for err in pg.evaluate(JS, PAD):
                    bad += 1
                    print(f"{scheme} {f.parent.name}: {err}")
            pg.close()
        b.close()
    if bad:
        sys.exit(f"{bad} text problem(s) on the covers")
    print(f"{len(covers)} covers, light and dark: no text outside the picture, no overlaps, no text touching its box")


if __name__ == "__main__":
    main()
