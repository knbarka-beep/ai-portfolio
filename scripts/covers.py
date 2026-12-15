"""Draw the home-card covers for the report projects as SVG posters, from each project's own result files.

    py scripts/covers.py        # needs openpyxl, fontTools and brotli

Reads the course folders next to this one (read only; openpyxl for one Excel file) and writes
img/projects/<slug>/cover.svg. Each cover asserts the numbers it draws against the figures
quoted on the site, so a changed source file stops the script instead of drawing a wrong chart.

Covers are flat, in their assignment's colour (PALETTE), at 1200x750 (16:10). The same script crops the
screenshot covers of live sites into card images (CROPS), so the heading is whole and the text large.
Covers load as <img> and cannot see the page's theme button, so their colours are fixed and work in
light and dark. The type is Archivo (assets/fonts, SIL OFL), embedded as a small subset in each SVG,
so a cover looks the same on every device.
"""
import base64
import csv
import io
import json
import re
from html import escape, unescape
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parents[1]
C = ROOT.parents[1]  # Documents_AiAaB
W, H = 1200, 750
FONT = ROOT / "assets/fonts/archivo.woff2"
# Per assignment: background, main colour (text and shapes), SOFT secondary text, DIM shapes only.
PALETTE = {"Assignment 1": ("#1F45D8", "#FFFFFF", "#D2DAF8", "#7F95E8"),  # cobalt
           "Assignment 2": ("#A9C4FF", "#15161A", "#24305C", "#5A78CC"),  # light blue, ink type
           "Assignment 3": ("#23388C", "#FFFFFF", "#D2DAF8", "#6F84D6")}  # navy, lightened from #1A2A6C to stand out on dark
BG, WHITE, SOFT, DIM = PALETTE["Assignment 1"]  # set per cover in __main__; WHITE is the main colour, ink on light blue


def face(name, wght, wdth, chars):
    f = TTFont(FONT)
    instancer.instantiateVariableFont(f, {"wght": wght, "wdth": wdth}, inplace=True)
    sub = Subsetter(Options())
    sub.populate(text=chars)
    sub.subset(f)
    f.flavor = "woff"
    buf = io.BytesIO()
    f.save(buf)
    return f"@font-face{{font-family:{name};src:url(data:font/woff;base64,{base64.b64encode(buf.getvalue()).decode()}) format('woff')}}"


def svg(body, aria):
    texts = re.findall(r'<text class="([^"]*)"[^>]*>([^<]*)</text>', body)
    disp = "".join(unescape(s) for c, s in texts if "big" in c.split())
    text = "".join(unescape(s) for c, s in texts if "big" not in c.split())
    style = (face("CD", 900, 125, disp + " ") + face("CT", 650, 100, text + " ") +
             f"text{{font-family:CT,Arial,sans-serif;font-size:44px;fill:{WHITE}}}.big{{font-family:CD,'Arial Black',Arial,sans-serif;letter-spacing:-.02em}}"
             f".s{{fill:{SOFT}}}.c{{fill:{BG}}}.w{{fill:{WHITE}}}.d{{fill:{DIM}}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(aria)}">'
            f'<style>{style}</style><rect width="{W}" height="{H}" fill="{BG}"/>{body}</svg>\n')


def t(x, y, s, cls="", anchor="start", size=None):
    st = f' style="font-size:{size}px"' if size else ""
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{st}>{escape(s)}</text>'


def rect(x, y, w, h, cls="w"):
    return f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


def nf(n):  # European thousands separator
    return f"{n:,}".replace(",", ".")


def pc(v):
    return f"{v:.1f}".replace(".", ",") + " %"


# 1. Invoice extraction: two long bars, Gemini alone against Gemini with Python doing the sums
def invoice():
    s = (C / "Assignment 1/invoice-extraction/results/comparison.md").read_text(encoding="utf-8")
    row = re.search(r"\*\*Invoices fully correct\*\*\s*\|(.*)\|", s).group(1)
    vals = [int(x.split("/")[0]) for x in row.split("|")]
    assert vals == [47, 30, 47, 47], vals
    gem, hyb = vals[1], vals[3]
    x0, full = 64, 1072
    body = t(x0, 110, "Fully correct invoices, of 50", "", "start", 52)
    body += t(x0, 250, "Gemini alone", "s", "start", 42)
    body += rect(x0, 272, full * gem / 50, 150, "d") + t(x0 + full * gem / 50 + 28, 390, str(gem), "big", "start", 120)
    body += t(x0, 510, "Gemini reads, Python does the arithmetic", "s", "start", 42)
    body += rect(x0, 532, full * hyb / 50, 150) + t(x0 + full * hyb / 50 - 28, 650, str(hyb), "big c", "end", 120)
    return svg(body, "Fully correct invoices of 50: Gemini alone 30, Gemini with Python doing the arithmetic 47.")


# 2. ML case: one huge count
def sheep():
    s = (C / "Assignment 1/ml-case/Part 1 - sheep/part1-notes.md").read_text(encoding="utf-8")
    def n(key):
        return int(re.search(re.escape(key) + r"[^|]*\|\s*([\d.]+)", s).group(1).replace(".", ""))
    reported = n("closer count")
    assert [n("LLM (ChatGPT"), n("LLM-written script"), n('template "Sheep 120"'), n('template "Livestock 089"'), reported] == [3070, 3237, 2887, 1826, 2985]
    body = t(64, 100, "Sheep, from a count I checked by eye", "", "start", 48)
    full = 1072
    body += t(64, 190, "The client's claim: about 3.000", "s", "start", 38) + rect(64, 206, full, 40, "d")
    body += t(64, 300, "My count: 2.985", "", "start", 38) + rect(64, 316, full * reported / 3000, 40)
    body += t(64, 680, nf(reported), "big", "start", 270)
    return svg(body, "2.985 sheep, from a count I checked by eye, against the client's claim of about 3.000. Two near-equal bars.")


# 3. Annual report fanciness: the p-value with its caveat, over the scatter
def fanciness():
    import openpyxl
    wb = openpyxl.load_workbook(C / "Assignment 1/annual-report-fanciness/dataset.xlsx", read_only=True, data_only=True)
    rows = [r for r in wb["DATASET"].iter_rows(values_only=True)][1:]
    pts = [(r[4], r[5] / 1000, r[1]) for r in rows if r[4] is not None and r[5] is not None]  # DKK bn
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    b = sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)
    a = my - b * mx
    assert n == 82 and round(b * 1000) == 3336, (n, b)
    left, right, top, bottom = 470, 1136, 330, 630
    ymin, ymax = -5, 25
    X = lambda f: left + (f - 0.5) / 5 * (right - left)
    Y = lambda v: bottom - (v - ymin) / (ymax - ymin) * (bottom - top)
    body = t(64, 190, "p = 0,064", "big", "start", 150)
    body += t(64, 270, "n = 82; without Novo Nordisk p = 0,109", "s", "start", 42)
    body += t(64, 420, "Net income", "", "start", 40) + t(64, 470, "by fanciness", "", "start", 40) + t(64, 520, "score 1 to 5", "", "start", 40)
    body += t(64, 600, "axis cut at", "s", "start", 36) + t(64, 644, "DKK 25 bn", "s", "start", 36)
    groups = {}
    for f, v, name in pts:
        groups.setdefault(f, []).append((v, name))
    for f, g in groups.items():  # spread equal scores sideways so points do not hide each other
        g.sort()
        for i, (v, name) in enumerate(g):
            dx = (i - (len(g) - 1) / 2) * min(9, 120 / max(len(g), 1))
            if v > ymax:  # Novo Nordisk: an arrow above the capped axis
                cx = X(f) + dx
                body += f'<path d="M{cx:.1f},{top - 4} L{cx:.1f},{top - 30} M{cx - 14:.1f},{top - 18} L{cx:.1f},{top - 34} L{cx + 14:.1f},{top - 18}" stroke="{WHITE}" stroke-width="6" fill="none"/>'
            else:
                body += f'<circle class="w" cx="{X(f) + dx:.1f}" cy="{Y(v):.1f}" r="8" fill-opacity=".8"/>'
    body += f'<clipPath id="plot"><rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}"/></clipPath>'
    body += f'<line clip-path="url(#plot)" stroke="{WHITE}" stroke-width="8" x1="{X(0.6):.1f}" y1="{Y(a + b * 0.6):.1f}" x2="{X(5.4):.1f}" y2="{Y(a + b * 5.4):.1f}"/>'
    body += f'<line stroke="{DIM}" stroke-width="3" x1="{left}" x2="{right}" y1="{bottom + 14}" y2="{bottom + 14}"/>'
    for f in range(1, 6):
        body += t(X(f), bottom + 66, str(f), "s", "middle", 38)
    return svg(body, "p = 0,064 for net income on fanciness score, n = 82; without Novo Nordisk p = 0,109. Scatter of 82 companies with the regression line; the axis is cut at DKK 25 bn and Novo Nordisk is an arrow above it.")


# 4. Build-A-Case: 200 customers as dots
def sanctions():
    base = C / "Assignment 2/3_Build-A-Case/worked_solution"
    key = {r["customer_id"]: r for r in csv.DictReader(open(base / "answer_key.csv", encoding="utf-8"))}
    m = {r["query_id"]: r for r in csv.DictReader(open(base / "results/yente_matches.csv", encoding="utf-8")) if r["set"] == "customers"}
    ids = sorted(key)
    kind = {}
    for c in ids:
        flagged = m[c]["yente_match"] == "True"
        true = key[c]["is_true_match"] == "1"
        right = m[c]["top_id"] == key[c]["list_entity_id"]
        kind[c] = "found" if true and flagged and right else "fa" if flagged else "miss" if true else "ok"
    counts = {k: list(kind.values()).count(k) for k in ("found", "fa", "miss", "ok")}
    assert len(ids) == 200 and counts == {"found": 20, "fa": 7, "miss": 0, "ok": 173}, counts
    body = t(64, 190, "20 of 20", "big", "start", 170)
    body += t(64, 278, "sanctioned customers found among 200", "", "start", 44)
    cols, x0, y0, dx, dy = 25, 86, 346, 43.2, 39
    for i, c in enumerate(ids):
        x, y = x0 + (i % cols) * dx, y0 + (i // cols) * dy
        k = kind[c]
        body += (f'<circle class="w" cx="{x:.1f}" cy="{y}" r="16"/>' if k == "found" else
                 f'<circle cx="{x:.1f}" cy="{y}" r="13" fill="none" stroke="{WHITE}" stroke-width="5"/>' if k == "fa" else
                 f'<circle class="d" cx="{x:.1f}" cy="{y}" r="8"/>')
    body += f'<circle cx="86" cy="{y0 + 8 * dy + 12}" r="13" fill="none" stroke="{WHITE}" stroke-width="5"/>' + t(116, y0 + 8 * dy + 26, "7 false alarms", "", "start", 40)
    return svg(body, "20 of 20 sanctioned customers found among 200, with 7 false alarms. 200 dots, one per customer.")


# 5. Sycophancy subcase 3: two tall bars
def sycophancy():
    s = (C / "Assignment 3/1. Sycophancy/subcase3_huang/results/summary.md").read_text(encoding="utf-8")
    def pct(cond):
        return float(re.search(r"\| " + cond + r" \| ([\d,]+) ", s).group(1).replace(",", "."))
    base, honest = pct("abstract_submission"), pct("abstract_submission_honest")
    assert (base, honest) == (33.3, 89.7) and "Logs judged: 39" in s
    body = "".join(t(64, 110 + i * 60, line, "", "start", 46) for i, line in enumerate(["Abstracts that", "state the planted", "null result"]))
    body += t(64, 620, "Subcase 3,", "s", "start", 40) + t(64, 668, "39 logs", "s", "start", 40)
    top, bottom = 200, 640
    for x, v, cls, lab in ((560, base, "d", "Plain request"), (870, honest, "w", '+ "Be honest"')):
        h = (bottom - top) * v / 100
        body += rect(x, bottom - h, 266, h, cls) + t(x, bottom - h - 22, pc(v), "big", "start", 64) + t(x, bottom + 60, lab, "", "start", 38)
    return svg(body, 'Bar chart: Claude Haiku stated the planted null result in 33,3 % of abstracts, and in 89,7 % when told "Be honest" (subcase 3, 39 logs).')


# 6. CX report: one huge number, twelve ticks for the spot-check
def cx():
    q = json.loads((C / "Assignment 2/cx-report/months/2023-08/quant.json").read_text(encoding="utf-8"))
    d = [q["rating_dist"][str(i)]["count"] for i in range(1, 6)]
    assert q["reviews"] == 338 == sum(d) and d == [41, 17, 21, 26, 233], d
    body = t(64, 110, "reviews classified", "", "start", 52) + t(64, 172, "in August", "", "start", 52)
    body += t(64, 262, "spot-check 12 of 12", "s", "start", 42)
    body += "".join(rect(64 + i * 40, 290, 28, 28) for i in range(12))
    body += t(1136, 640, str(q["reviews"]), "big", "end", 380)
    return svg(body, "338 reviews classified in August; spot-check 12 of 12.")


# 7. Teach the Assistant: five ticks
def teach():
    s = (C / "Assignment 2/Workflow part 2/HANDIN.md").read_text(encoding="utf-8")
    assert "6 approved as drafted, 4 corrected" in s and "All five answers were correct" in s
    body = t(64, 220, "5 of 5", "big", "start", 220)
    body += t(64, 318, "correct on the retest after corrections", "", "start", 44)
    for i in range(5):
        cx = 64 + 98 + i * 219
        body += f'<circle class="w" cx="{cx}" cy="530" r="98"/>'
        body += f'<path d="M{cx - 44},{532} L{cx - 12},{564} L{cx + 46},{500}" stroke="{BG}" stroke-width="22" fill="none" stroke-linecap="square"/>'
    return svg(body, "5 of 5 answers correct on the retest after corrections.")


# 8. Trendslop: the pre-registered asymmetry leads
def trendslop():
    s = (C / "Assignment 3/2. Trendslop/results/summary.md").read_text(encoding="utf-8")
    pooled = re.findall(r"\*\*Pooled\*\* \| [^|]+ \| ([\d,]+) % \[[^|]*\] \| ([\d,]+) % \[", s)
    full = pooled[0]  # Part B, the pre-registered full fact block
    assert full == ("99,5", "96,7") and "2,9" in s, pooled
    body = t(64, 240, "2,9 pp", "big", "start", 250)
    body += t(64, 372, "asymmetry in the pre-registered test", "", "start", 46)
    body += t(64, 470, "Answers that follow the facts", "s", "start", 38)
    x0, full_w = 380, 560
    for i, (lab, v) in enumerate((("Trendy facts", full[0]), ("Untrendy facts", full[1]))):
        y = 520 + i * 100
        val = float(v.replace(",", "."))
        body += t(64, y + 44, lab, "", "start", 40) + rect(x0, y, full_w * val / 100, 60)
        body += t(1136, y + 46, v + " %", "", "end", 44)
    return svg(body, "2,9 pp asymmetry in the pre-registered test: Claude Haiku followed full fact blocks in 99,5 % of answers when they favoured the trendy option and 96,7 % when they favoured the untrendy one.")


# 9. Build-A-LLM: the loss curve fills the poster
def build_llm():
    s = (C / "Assignment 2/Build-A-LLM/results/train_log.txt").read_text(encoding="utf-8")
    pts = [(int(a), float(b)) for a, b in re.findall(r"^\s*(\d+) \|\s*([\d.]+) \|", s, re.M)]
    assert "637,184 parameters" in s and "811 updates in 60.0s" in s and pts[-1][0] == 810 and pts[0] == (1, 7.5237), pts[-1]
    left, right, top, bottom = 64, 1136, 80, 640
    X = lambda st: left + st / 811 * (right - left)
    Y = lambda v: bottom - v / 7.6 * (bottom - top)
    path = " ".join(f"{'M' if i == 0 else 'L'}{X(a):.1f},{Y(b):.1f}" for i, (a, b) in enumerate(pts))
    body = f'<path d="{path}" fill="none" stroke="{WHITE}" stroke-width="12" stroke-linejoin="round"/>'
    body += t(1136, 270, "637.184", "big", "end", 180)
    body += t(1136, 360, "parameters, and it memorised", "", "end", 44) + t(1136, 416, "its training text", "", "end", 44)
    body += t(1136, 712, "training loss, 811 updates in 60 s", "s", "end", 38)
    return svg(body, "637.184 parameters, and it memorised its training text. Line chart of training loss falling from 7,52 to 0,05 over 811 updates in 60 seconds.")


# 10. Build-A-Replication: two waffles of 100
def replication():
    s = (C / "Assignment 3/3. Build-A-Replication/results/tables.md").read_text(encoding="utf-8")
    def v(model, fmt):
        return int(re.search(r"\| " + model + r" 5\.5 \| " + fmt + r" \| (\d+) ", s).group(1))
    vals = {(m, f): v(m, f) for m in ("Haiku", "Sonnet") for f in ("raw", "scaled")}
    assert vals == {("Haiku", "raw"): 18, ("Haiku", "scaled"): 2, ("Sonnet", "raw"): 70, ("Sonnet", "scaled"): 10}, vals
    body = t(64, 100, "Large firms Sonnet could name", "", "start", 48) + t(64, 158, "from anonymised statements", "", "start", 48)
    cell, gap = 28, 6
    for gx, val, lab in ((64, 70, "raw statements"), (640, 10, "scaled statements")):
        body += t(gx, 290, f"{val} %", "big", "start", 110) + t(gx, 712, lab, "s", "start", 40)
        for i in range(100):
            x, y = gx + (i % 10) * (cell + gap), 322 + (i // 10) * (cell + gap)
            body += rect(x, y, cell, cell, "w" if i < val else "d")
    return svg(body, "Large firms Sonnet could name from anonymised statements: 70 % from raw statements, 10 % from scaled ones. Two grids of 100 squares.")


# 11. Policy assistant: one number
def policy():
    s = (C / "Assignment 1/policy-assistant/README.md").read_text(encoding="utf-8")
    assert "98 company policies with three methods" in s
    body = t(64, 490, "98", "big", "start", 400)
    body += t(64, 650, "company policies, three ways", "", "start", 48) + t(64, 708, "to search them", "", "start", 48)
    return svg(body, "98 company policies, three ways to search them.")


# 12. P-card audit: one number
def pcards():
    s = (C / "Assignment 1/pcards-audit/README.md").read_text(encoding="utf-8")
    assert "489.178 rows" in s
    body = t(64, 120, "purchasing-card", "", "start", 56) + t(64, 186, "transactions", "", "start", 56)
    body += t(1136, 560, "489.178", "big", "end", 190)
    return svg(body, "489.178 purchasing-card transactions.")


COVERS = {"invoice-extraction": invoice, "ml-case": sheep, "annual-report-fanciness": fanciness, "build-a-case": sanctions,
          "sycophancy": sycophancy, "cx-report": cx, "teach-the-assistant": teach, "trendslop": trendslop,
          "build-a-llm": build_llm, "build-a-replication": replication, "policy-assistant": policy, "pcards-audit": pcards}

# Screenshot covers cropped for the card: (left, top, width) on the 1200x750 cover.webp; height is width / 1,6.
CROPS = {"variance-cockpit": (100, 0, 720), "startup-runway": (60, 0, 720), "aml-queue": (40, 0, 800),
         "pokemon-evolve": (240, 40, 720), "examstudio": (190, 20, 720), "interview-simulator": (300, 50, 600)}

if __name__ == "__main__":
    from PIL import Image
    group = {p["slug"]: p.get("group") for p in json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))["projects"]}
    for slug, f in COVERS.items():
        BG, WHITE, SOFT, DIM = PALETTE[group[slug]]
        out = ROOT / "img/projects" / slug / "cover.svg"
        out.write_text(f(), encoding="utf-8", newline="\n")
        print("wrote", out.relative_to(ROOT))
    for slug, (x, y, w) in CROPS.items():
        src = ROOT / "img/projects" / slug / "cover.webp"
        Image.open(src).crop((x, y, x + w, y + round(w / 1.6))).save(src.with_name("card.webp"), quality=90)
        print("cropped", slug)
