"""Make the project images in img/projects/<slug>/ (webp). Needs Playwright and Pillow.

    py scripts/visuals.py              # everything
    py scripts/visuals.py aml-queue    # only these slugs

Live sites are captured at 1440x900. Reports get a typographic cover with their
`figure` from projects.json. Private apps get a cover made from their approved demo images.
Look at every image before committing it.
"""
import json
import sys
from html import escape
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
COURSE = ROOT.parents[1]  # Documents_AiAaB, read only
OUT = ROOT / "img" / "projects"
VW, VH = 1440, 900

# Charts from the projects' own folders (checked: no personal data).
CHARTS = {
    "ml-case/overbooking": "Assignment 1/ml-case/Part 3 - prediction/dashboard_screenshot.png",
    "annual-report-fanciness/regression": "Assignment 1/annual-report-fanciness/Regression Fanciness case.png",
    "build-a-llm/loss": "Assignment 2/Build-A-LLM/results/loss_plot.png",
    "build-a-replication/sp500": "Assignment 3/3. Build-A-Replication/results/fig_cliff_sp500.png",
}


def save(png, dest, size=None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(png).convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(dest, "WEBP", quality=80, method=6)
    print("wrote", dest.relative_to(ROOT))


def shoot(pg, slug, name, clip=None):
    pg.wait_for_timeout(1500)
    tmp = OUT / slug / f"{name}.png"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    pg.screenshot(path=str(tmp), clip=clip)
    save(tmp, OUT / slug / f"{name}.webp", (1200, 750) if name == "cover" else None)
    tmp.unlink()


def streamlit(pg, url):
    """Open the app frame directly; click the wake button if it sleeps; wait until it has run."""
    pg.goto(url, wait_until="domcontentloaded", timeout=90000)
    pg.wait_for_timeout(6000)
    wake = pg.get_by_role("button", name="get this app back up")
    if wake.count():
        wake.first.click()
        pg.wait_for_timeout(60000)
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_timeout(6000)
    pg.wait_for_selector('[data-testid="stApp"]', timeout=120000)
    pg.wait_for_function("!document.querySelector('[data-testid=stStatusWidget]')", timeout=60000)
    pg.wait_for_timeout(4000)
    if pg.get_by_text("get this app back up").count() or pg.get_by_text("Oh no.").count():
        raise RuntimeError("Streamlit wake-up or error screen; not saved")


def live(pg, slug):
    s = lambda name: shoot(pg, slug, name)
    if slug == "variance-cockpit":
        pg.goto("https://variance-cockpit.vercel.app", wait_until="networkidle"); s("cover")
        pg.mouse.wheel(0, 800); s("bridge")
    elif slug == "startup-runway":
        pg.goto("https://nordlys-runway.vercel.app", wait_until="networkidle"); s("cover")
        pg.get_by_role("button", name="Downside").click(); pg.mouse.wheel(0, 250); s("downside")
        pg.mouse.wheel(0, 1400); s("update")
    elif slug == "aml-queue":
        u = "https://lysbro-aml.vercel.app"
        pg.goto(u, wait_until="networkidle"); s("cover")
        pg.get_by_role("button", name="CASE-0158").first.click(); s("case")
        pg.goto(u, wait_until="networkidle"); pg.get_by_text("Rule performance", exact=True).first.click()
        pg.mouse.wheel(0, 300); s("rules")
    elif slug == "pokemon-evolve":
        pg.goto("https://knbarka-beep.github.io/pokemon-evolve/", wait_until="networkidle"); s("cover")
        pg.locator("input").first.fill("Charmander"); pg.wait_for_timeout(800)
        pg.get_by_text("Charmander", exact=True).last.click(); s("pokemon")
        pg.mouse.wheel(0, 500); s("chain")
    elif slug == "examstudio":
        u = "https://knbarka-beep.github.io/examstudio/"
        pg.goto(u, wait_until="networkidle"); s("cover")
        pg.goto(u + "#/manipulation/questions"); s("bank")
        pg.goto(u + "#/exam-mode"); s("exam-mode")
        pg.goto(u + "#/"); pg.get_by_role("button", name="Start a random exam").first.click(); s("exam")
    elif slug == "interview-simulator":
        # Start calls the paid API, so only the start screen is captured.
        pg.goto("https://ai-interview-web-steel.vercel.app", wait_until="networkidle"); s("cover")
    elif slug == "policy-assistant":
        streamlit(pg, "https://policy-assistant-knut.streamlit.app/~/+/")
        pg.get_by_role("tab", name="Comparison").click(); pg.wait_for_timeout(4000); s("comparison")
        pg.mouse.move(700, 500); pg.mouse.wheel(0, 800); pg.wait_for_timeout(1500)
        box = pg.get_by_text("Table 1. Results over 26 test questions").bounding_box()
        shoot(pg, slug, "cover", clip={"x": box["x"] - 40, "y": box["y"] - 12, "width": 1088, "height": 680})
    elif slug == "pcards-audit":
        # The search results would show cardholder names, so no search is run.
        streamlit(pg, "https://osu-pcard-audit.streamlit.app/~/+/"); s("ask")
        pg.get_by_role("tab", name="Prohibited purchases dashboard").click(); pg.wait_for_timeout(8000); s("cover")
    else:
        return False
    return True


COVER_HTML = """<!doctype html><meta charset="utf-8"><style>
body{{margin:0;width:{w}px;height:{h}px;box-sizing:border-box;padding:96px 104px;display:flex;flex-direction:column;
font-family:"Segoe UI",-apple-system,Roboto,Arial,sans-serif;color:#f5f5f7;
background:radial-gradient(900px 520px at 85% -10%,#1d4f4c 0%,rgba(13,13,15,0) 70%),#0f1a1a}}
.eyebrow{{color:#5cc4c0;font-weight:600;font-size:30px;letter-spacing:.02em;margin:0}}
h1{{font-size:64px;line-height:1.08;letter-spacing:-.02em;margin:18px 0 0;max-width:1150px;font-weight:700}}
.fig{{margin-top:auto;font-size:{fs}px;font-weight:700;letter-spacing:-.03em;line-height:1;color:#5cc4c0}}
.label{{font-size:34px;color:#c9c9d0;margin-top:22px;max-width:1150px}}
</style><p class="eyebrow">{eyebrow}</p><h1>{title}</h1><div class="fig">{fig}</div><div class="label">{label}</div>"""


def typographic(pg, p):
    fig, label = p["figure"]["value"], p["figure"]["label"]
    eyebrow = p.get("group") or "Report"
    pg.set_content(COVER_HTML.format(w=VW, h=VH, eyebrow=escape(eyebrow), title=escape(p["title"]),
                                     fig=escape(fig), label=escape(label), fs=170 if len(fig) < 12 else 120))
    shoot(pg, p["slug"], "cover")


def private_cover(p):
    """Three approved phone screens side by side on the site's dark background."""
    imgs = [Image.open(ROOT / i["src"]).convert("RGB") for i in p["case"]["images"][:3]]
    canvas = Image.new("RGB", (VW, VH), (15, 26, 26))
    h = 780
    x = (VW - 3 * 360 - 2 * 40) // 2
    for im in imgs:
        im = im.resize((360, int(im.height * 360 / im.width)), Image.LANCZOS).crop((0, 0, 360, h))
        canvas.paste(im, (x, 60))
        x += 400
    tmp = OUT / p["slug"] / "cover.png"
    canvas.save(tmp)
    save(tmp, OUT / p["slug"] / "cover.webp", (1200, 750))
    tmp.unlink()


def main():
    d = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    only = sys.argv[1:]
    todo = [p for p in d["projects"] if not only or p["slug"] in only]
    for key, src in CHARTS.items():
        if not only or key.split("/")[0] in only:
            save(COURSE / src, OUT / f"{key}.webp")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for p in todo:
            pg = b.new_page(viewport={"width": VW, "height": VH}, color_scheme="light")
            try:
                if p.get("case"):
                    private_cover(p)
                elif not live(pg, p["slug"]):
                    typographic(pg, p)
            except Exception as ex:
                print("FAILED", p["slug"], str(ex)[:200])
            pg.close()
        b.close()


if __name__ == "__main__":
    main()
