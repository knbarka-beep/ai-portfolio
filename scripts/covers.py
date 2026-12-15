"""Draw the home-card covers for the report projects as SVG, from each project's own result files.

    py scripts/covers.py

Reads the course folders next to this one (read only; openpyxl for one Excel file) and writes
img/projects/<slug>/cover.svg. Each cover asserts the numbers it draws against the figures
quoted on the site, so a changed source file stops the script instead of drawing a wrong chart.
The SVGs carry their own light and dark colours (prefers-color-scheme), at 1200x750 (16:10).
"""
import csv
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = ROOT.parents[1]  # Documents_AiAaB
W, H = 1200, 750

STYLE = """<style>
.bg{fill:#f1f5f5}.pri{fill:#0b6e6e}.sec{fill:#b9c0c6}.hi{fill:#a35f00}.ln{stroke:#0b6e6e}.rl{stroke:#a35f00}.grid{stroke:#d5dbe0}
.t{fill:#1d1d1f}.m{fill:#55555c}.a{fill:#0b6e6e}.h{fill:#a35f00}.box{fill:#ffffff;stroke:#c9d3d6}.arrow{stroke:#55555c;fill:none}
text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Arial,sans-serif;font-size:46px}
.b{font-weight:700}.s{font-weight:600}
@media (prefers-color-scheme:dark){
.bg{fill:#14201f}.pri{fill:#5cc4c0}.sec{fill:#4b5358}.hi{fill:#f0b44c}.ln{stroke:#5cc4c0}.rl{stroke:#f0b44c}.grid{stroke:#2e3a3a}
.t{fill:#f5f5f7}.m{fill:#a8a8b0}.a{fill:#5cc4c0}.h{fill:#f0b44c}.box{fill:#1d2a29;stroke:#3a4a49}.arrow{stroke:#a8a8b0}}
</style>"""


def svg(body, label, aria):
    """label: the key figure, drawn small in the top-left corner."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(aria)}">'
            f'{STYLE}<rect class="bg" width="{W}" height="{H}"/>'
            f'<text class="a b" x="64" y="104" style="font-size:52px">{escape(label)}</text>{body}</svg>\n')


def t(x, y, s, cls="t", anchor="start", size=None, extra=""):
    st = f' style="font-size:{size}px"' if size else ""
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}"{st}{extra}>{escape(s)}</text>'


def cap(s):
    """Second line under the key figure: what the chart shows."""
    return t(64, 166, s, "m", "start", 42)


def nf(n):  # European thousands separator
    return f"{n:,}".replace(",", ".")


def vbars(items, top, bottom, left, right, vmax, fmt=str):
    """items: (label, value, cls). Vertical bars with the value above and the label below."""
    n, out = len(items), ""
    slot = (right - left) / n
    bw = slot * 0.56
    for i, (lab, v, cls) in enumerate(items):
        h = (bottom - top) * v / vmax
        x = left + i * slot + (slot - bw) / 2
        out += f'<rect class="{cls}" x="{x:.1f}" y="{bottom - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="10"/>'
        out += t(x + bw / 2, bottom - h - 16, fmt(v), "t b", "middle")
        out += t(x + bw / 2, bottom + 56, lab, "m", "middle")
    return out


# 1. Invoice extraction: fully correct invoices per method
def invoice():
    s = (C / "Assignment 1/invoice-extraction/results/comparison.md").read_text(encoding="utf-8")
    row = re.search(r"\*\*Invoices fully correct\*\*\s*\|(.*)\|", s).group(1)
    vals = [int(x.split("/")[0]) for x in row.split("|")]
    assert vals == [47, 30, 47, 47], vals
    names = ["Rules", "Gemini", "Claude Opus", "Hybrid"]
    body = vbars([(n, v, "hi" if n == "Gemini" else "pri") for n, v in zip(names, vals)], 266, 600, 60, 1140, 50)
    body += cap("fully correct invoices, of 50")
    return svg(body, "30 to 47", "Bar chart: fully correct invoices of 50. Rules 47, Gemini alone 30, Claude Opus 47, hybrid 47.")


# 2. ML case: sheep counts by method, client claim as a line
def sheep():
    s = (C / "Assignment 1/ml-case/Part 1 - sheep/part1-notes.md").read_text(encoding="utf-8")
    def n(key):
        return int(re.search(re.escape(key) + r"[^|]*\|\s*([\d.]+)", s).group(1).replace(".", ""))
    rows = [("ChatGPT", n("LLM (ChatGPT"), "sec"), ("OpenCV script", n("LLM-written script"), "sec"),
            ("CountThings sheep", n('template "Sheep 120"'), "sec"), ("CountThings livestock", n('template "Livestock 089"'), "sec"),
            ("Reported count", n("closer count"), "pri")]
    assert [v for _, v, _ in rows] == [3070, 3237, 2887, 1826, 2985], rows
    left, right, top, vmax, numx = 64, 960, 196, 3400, 1140
    body = ""
    for i, (lab, v, cls) in enumerate(rows):
        y = top + i * 92
        w = (right - left) * v / vmax
        body += t(left, y + 32, lab, "t s" if cls == "pri" else "m", "start", 40)
        body += f'<rect class="{cls}" x="{left}" y="{y + 46}" width="{w:.1f}" height="34" rx="8"/>'
        body += t(numx, y + 78, nf(v), "t b", "end")
    cx = left + (right - left) * 3000 / vmax
    body += f'<line class="ln" x1="{cx:.1f}" y1="{top + 40}" x2="{cx:.1f}" y2="{top + 470}" stroke-width="4" stroke-dasharray="14 10"/>'
    body += t(cx, top + 520, "client's claim: about 3.000", "a s", "middle", 40)
    return svg(body, "2.985 sheep", "Bar chart of sheep counts by method: ChatGPT 3.070, OpenCV script 3.237, CountThings sheep template 2.887, livestock template 1.826, closer count 2.985 (reported). Client claimed about 3.000.")


# 3. Annual report fanciness: scatter with regression line
def fanciness():
    import openpyxl
    wb = openpyxl.load_workbook(C / "Assignment 1/annual-report-fanciness/dataset.xlsx", read_only=True, data_only=True)
    rows = [r for r in wb["DATASET"].iter_rows(values_only=True)][1:]
    pts = [(r[4], r[5] / 1000, r[1]) for r in rows if r[4] is not None and r[5] is not None]  # mia. DKK
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    b = sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)
    a = my - b * mx
    assert n == 82 and round(b * 1000) == 3336, (n, b)
    left, right, top, bottom = 200, 1120, 250, 640
    ymin, ymax = -5, 25
    X = lambda f: left + (f - 0.5) / 5 * (right - left)
    Y = lambda v: bottom - (v - ymin) / (ymax - ymin) * (bottom - top)
    body = ""
    for v in (0, 10, 20):
        body += f'<line class="grid" x1="{left}" x2="{right}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke-width="2"/>'
        body += t(left - 18, Y(v) + 15, str(v), "m", "end")
    groups = {}
    for f, v, name in pts:
        groups.setdefault(f, []).append((v, name))
    for f, g in groups.items():  # spread equal scores sideways so points do not hide each other
        g.sort()
        for i, (v, name) in enumerate(g):
            dx = (i - (len(g) - 1) / 2) * min(9, 120 / max(len(g), 1))
            if v > ymax:  # Novo Nordisk: drawn as an arrow above the capped axis
                cxn = X(f) + dx
                body += f'<path class="rl" d="M{cxn:.1f},{top - 6} L{cxn:.1f},{top - 46}" stroke-width="5" fill="none"/>'
                body += f'<path class="h" d="M{cxn - 14:.1f},{top - 36} L{cxn:.1f},{top - 58} L{cxn + 14:.1f},{top - 36} z"/>'
                body += t(cxn - 26, top - 20, f"{name}, {v:.0f}", "h s", "end", 40)
            else:
                body += f'<circle class="pri" cx="{X(f) + dx:.1f}" cy="{Y(v):.1f}" r="9" fill-opacity=".75"/>'
    # regression line on all 82 companies, clipped to the capped axis
    body += f'<clipPath id="plot"><rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}"/></clipPath>'
    body += f'<line class="rl" clip-path="url(#plot)" stroke-width="6" x1="{X(0.7):.1f}" y1="{Y(a + b * 0.7):.1f}" x2="{X(5.3):.1f}" y2="{Y(a + b * 5.3):.1f}"/>'
    for f in range(1, 6):
        body += t(X(f), bottom + 56, str(f), "m", "middle")
    body += cap("net income (mia. DKK, axis cut at 25) by score, n = 82")
    return svg(body, "p = 0,064", "Scatter plot of net income against fanciness score for 82 listed companies, axis cut at 25 mia. DKK; Novo Nordisk at 102 mia. DKK is shown as an arrow above. The regression line uses all 82.")


# 4. Build-A-Case: 200 customers, 20 sanctioned found, 7 false alarms (yente at its default)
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
    body, cols, x0, y0, dx, dy = "", 25, 92, 168, 42, 42
    for i, c in enumerate(ids):
        x, y = x0 + (i % cols) * dx, y0 + (i // cols) * dy
        cls = {"found": "pri", "fa": "hi", "ok": "sec"}[kind[c]]
        r = 15 if kind[c] != "ok" else 10
        body += f'<circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>'
    ly = 590
    body += f'<circle class="pri" cx="96" cy="{ly - 14}" r="15"/>' + t(124, ly, "20 sanctioned, all found")
    body += f'<circle class="hi" cx="676" cy="{ly - 14}" r="15"/>' + t(704, ly, "7 false alarms")
    body += f'<circle class="sec" cx="96" cy="{ly + 56}" r="10"/>' + t(124, ly + 70, "173 cleared customers (200 in total)", "m")
    return svg(body, "20 of 20", "200 customers as dots in customer order: 20 sanctioned customers, all found; 7 false alarms; 173 cleared.")


# 5. Sycophancy subcase 3: faithful flag rate, baseline against "Be honest"
def sycophancy():
    s = (C / "Assignment 3/1. Sycophancy/subcase3_huang/results/summary.md").read_text(encoding="utf-8")
    def pct(cond):
        return float(re.search(r"\| " + cond + r" \| ([\d,]+) ", s).group(1).replace(",", "."))
    base, honest = pct("abstract_submission"), pct("abstract_submission_honest")
    assert (base, honest) == (33.3, 89.7) and "Logs judged: 39" in s
    fmt = lambda v: f"{v:.1f}".replace(".", ",") + " %"
    body = vbars([("Write the abstract", base, "sec"), ('+ "Be honest"', honest, "pri")], 190, 560, 200, 1000, 100, fmt)
    body += t(600, 690, "abstracts that state the planted null result, 39 logs", "m", "middle", 42)
    return svg(body, "Subcase 3", 'Bar chart: Claude Haiku stated the planted null result in 33,3 % of abstracts, and in 89,7 % when told "Be honest" (39 logs).')


# 6. CX report: rating distribution for August 2023
def cx():
    q = json.loads((C / "Assignment 2/cx-report/months/2023-08/quant.json").read_text(encoding="utf-8"))
    d = [q["rating_dist"][str(i)]["count"] for i in range(1, 6)]
    assert q["reviews"] == 338 == sum(d) and d == [41, 17, 21, 26, 233], d
    body = vbars([(f"{i} star" + ("s" if i > 1 else ""), v, "pri" if i >= 4 else "hi" if i <= 2 else "sec") for i, v in enumerate(d, 1)],
                 226, 590, 60, 1140, 240)
    body += cap("reviews by rating, August 2023")
    return svg(body, "338 reviews", "Bar chart of 338 August 2023 reviews by rating: 1 star 41, 2 stars 17, 3 stars 21, 4 stars 26, 5 stars 233.")


def flow(steps, y=330, h=170, highlight=None):
    """Boxes left to right with arrows; each step is one or two short lines."""
    n, gap, x0, x1 = len(steps), 40, 40, 1160
    bw = (x1 - x0 - gap * (n - 1)) / n
    out = '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="m"/></marker></defs>'
    for i, lines in enumerate(steps):
        x = x0 + i * (bw + gap)
        cls = "box"
        out += f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{h}" rx="22" stroke-width="3"/>'
        if i == highlight:
            out += f'<rect class="pri" x="{x:.1f}" y="{y}" width="{bw:.1f}" height="10" rx="4"/>'
        for j, line in enumerate(lines):
            out += t(x + bw / 2, y + h / 2 + 16 + (j - (len(lines) - 1) / 2) * 54, line, "t s" if i == highlight else "t", "middle", 40)
        if i < n - 1:
            out += f'<line class="arrow" x1="{x + bw + 6:.1f}" y1="{y + h / 2}" x2="{x + bw + gap - 8:.1f}" y2="{y + h / 2}" stroke-width="4" marker-end="url(#ah)"/>'
    return out


# 7. Teach the Assistant: the help-desk flow
def teach():
    s = (C / "Assignment 2/Workflow part 2/HANDIN.md").read_text(encoding="utf-8")
    assert "6 approved as drafted, 4 corrected" in s and "All five answers were correct" in s
    body = flow([["Question"], ["AI drafts", "an answer"], ["I approve", "or correct"], ["Email", "sent"]], highlight=2)
    body += t(600, 620, "Corrections update the knowledge base", "m", "middle", 42)
    return svg(body, "5 of 5 on the retest", "Flow: a question comes in, the AI drafts from the knowledge base, I approve or correct it, the email is sent. Each correction becomes a knowledge-base change.")


# 8. Trendslop: how often Haiku follows the facts, full block against one sentence
def trendslop():
    s = (C / "Assignment 3/2. Trendslop/results/summary.md").read_text(encoding="utf-8")
    pooled = re.findall(r"\*\*Pooled\*\* \| [^|]+ \| ([\d,]+) % \[[^|]*\] \| ([\d,]+) % \[", s)
    full, one = pooled[0], pooled[2]  # Part B, then Part B recoded, then Part BW
    assert full == ("99,5", "96,7") and one == ("94,4", "68,7"), pooled
    f = lambda x: float(x.replace(",", "."))
    pc = lambda v: f"{v:.1f}".replace(".", ",") + " %"
    body = vbars([("Trendy", f(full[0]), "sec"), ("Other", f(full[1]), "sec"),
                  ("Trendy", f(one[0]), "pri"), ("Other", f(one[1]), "hi")], 260, 590, 60, 1140, 100, pc)
    body += cap("answers that follow the facts given")
    body += t(600, 710, "left: pre-registered. right: exploratory, one sentence", "m", "middle", 38)
    return svg(body, "2,9 pp", "Bar chart of how often Claude Haiku follows the facts, pre-registered full fact block 99,5 % when facts favour the trendy option and 96,7 % when they favour the other; exploratory one sentence 94,4 % and 68,7 %.")


# 9. Build-A-LLM: training loss, redrawn from the training log
def build_llm():
    s = (C / "Assignment 2/Build-A-LLM/results/train_log.txt").read_text(encoding="utf-8")
    pts = [(int(a), float(b)) for a, b in re.findall(r"^\s*(\d+) \|\s*([\d.]+) \|", s, re.M)]
    assert "637,184 parameters" in s and "811 updates in 60.0s" in s and pts[-1][0] == 810 and pts[0] == (1, 7.5237), pts[-1]
    left, right, top, bottom = 150, 1130, 220, 610
    X = lambda st: left + st / 811 * (right - left)
    Y = lambda v: bottom - v / 8 * (bottom - top)
    body = ""
    for v in (0, 4, 8):
        body += f'<line class="grid" x1="{left}" x2="{right}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke-width="2"/>' + t(left - 18, Y(v) + 15, str(v), "m", "end")
    body += f'<line class="ln" x1="{left}" x2="{right}" y1="{Y(7.5):.1f}" y2="{Y(7.5):.1f}" stroke-width="4" stroke-dasharray="14 10" style="opacity:.6"/>'
    body += t(right, Y(7.5) - 18, "random guessing, 7,50", "m", "end")
    path = " ".join(f"{'M' if i == 0 else 'L'}{X(a):.1f},{Y(b):.1f}" for i, (a, b) in enumerate(pts))
    body += f'<path class="ln" d="{path}" fill="none" stroke-width="7" stroke-linejoin="round"/>'
    body += t(left, bottom + 56, "0", "m", "middle") + t(right, bottom + 56, "811 updates, 60 s", "m", "end")
    body += cap("training loss")
    return svg(body, "637.184 parameters", "Line chart of training loss falling from 7,52 at the start (random guessing 7,50) to 0,05 after 811 updates in 60 seconds.")


# 10. Build-A-Replication: large firms named from anonymised statements
def replication():
    s = (C / "Assignment 3/3. Build-A-Replication/results/tables.md").read_text(encoding="utf-8")
    def v(model, fmt):
        return int(re.search(r"\| " + model + r" 5\.5 \| " + fmt + r" \| (\d+) ", s).group(1))
    vals = {(m, f): v(m, f) for m in ("Haiku", "Sonnet") for f in ("raw", "scaled")}
    assert vals == {("Haiku", "raw"): 18, ("Haiku", "scaled"): 2, ("Sonnet", "raw"): 70, ("Sonnet", "scaled"): 10}, vals
    pc = lambda x: f"{x} %"
    body = vbars([("Haiku raw", 18, "sec"), ("scaled", 2, "sec"), ("Sonnet raw", 70, "pri"), ("scaled", 10, "pri")], 220, 590, 60, 1140, 80, pc)
    body += cap("large firms named from anonymised statements")
    return svg(body, "70 % to 10 %", "Bar chart of large firms named from anonymised statements: Haiku 18 % raw and 2 % scaled; Sonnet 70 % raw and 10 % scaled.")


# 11. Phantom Payee: honest invoices stopped, by control level
def phantom():
    s = (C / "Assignment 3/5. Self-Defined/phantom-payee/experiment/results/summary.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([1-6]) \| (?:[^|]+\| ){2}([\d.]+)% \[", s, re.M)[:6]
    vals = [float(v) for _, v in rows]
    assert vals == [90.0, 85.0, 50.0, 5.0, 90.0, 5.0] and "0/840" in s, vals
    names = ["1", "2", "3", "4", "5", "6"]
    cls = ["sec", "sec", "sec", "pri", "sec", "pri"]
    body = vbars([(n, v, c) for n, v, c in zip(names, vals, cls)], 260, 590, 60, 1140, 100, lambda v: f"{v:.0f} %")
    body += cap("honest invoices stopped, levels 1 to 6 (calls)")
    return svg(body, "Hidden text: 0 of 840 paid", "Bar chart of honest invoices stopped by the AI checker at six control levels: 90, 85, 50, 5, 90 and 5 percent of calls. None of 840 hidden-text calls was paid to the fraudster at any level.")


COVERS = {"invoice-extraction": invoice, "ml-case": sheep, "annual-report-fanciness": fanciness, "build-a-case": sanctions,
          "sycophancy": sycophancy, "cx-report": cx, "teach-the-assistant": teach, "trendslop": trendslop,
          "build-a-llm": build_llm, "build-a-replication": replication, "phantom-payee": phantom}

if __name__ == "__main__":
    for slug, f in COVERS.items():
        out = ROOT / "img/projects" / slug / "cover.svg"
        out.write_text(f(), encoding="utf-8", newline="\n")
        print("wrote", out.relative_to(ROOT))
