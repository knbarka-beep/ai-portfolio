"""Write the home cards into index.html and one page per project into projects/<slug>.html,
all from projects.json.

Run after every edit of projects.json:   py scripts/render.py
Check only (exits 1 if the HTML is out of date):   py scripts/render.py --check
"""
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- render:start -->", "<!-- render:end -->"
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%230b6e6e'/%3E%3Ctext x='16' y='22' font-family='Arial' font-size='16' font-weight='700' fill='white' text-anchor='middle'%3EKB%3C/text%3E%3C/svg%3E"


def e(s):
    return escape(str(s), quote=True)


def anchor(s):
    return s.lower().replace(" ", "-")


def chips(items, label="Tools"):
    return f'<ul class="chips" aria-label="{label}">' + "".join(f"<li>{e(t)}</li>" for t in items) + "</ul>"


def ul(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def status(p):
    return f'<span class="status {e(anchor(p["status"]))}">{e(p["status"])}</span>'


# Home page

def tile(p, i):
    lazy = ' loading="lazy"' if i > 2 else ""
    return (f'<a class="tile" href="projects/{e(p["slug"])}.html">'
            f'<img src="{e(p["cover"])}" alt="" width="1200" height="750"{lazy}>'
            f'<div class="tile-body"><h4>{e(p["title"])}</h4><p>{e(p["summary"])}</p>'
            f'<span class="tags">{"".join(f"<span>{e(t)}</span>" for t in p["tags"])}</span></div></a>')


def home(d):
    out, i = [], 0
    for s in d["sections"]:
        mine = [p for p in d["projects"] if p["section"] == s["id"]]
        groups = s.get("groups") or [None]
        body = ""
        for g in groups:
            ps = [p for p in mine if p.get("group") == g]
            if g:
                body += f'<h3 class="group" id="{anchor(g)}">{e(g)}</h3>'
            body += '<div class="gallery-grid">'
            for p in ps:
                body += tile(p, i)
                i += 1
            body += "</div>"
        out.append(
            f'<section class="block" id="{e(s["id"])}" aria-labelledby="h-{e(s["id"])}">\n'
            f'<h2 id="h-{e(s["id"])}">{e(s["title"])}</h2><p class="section-intro">{e(s["intro"])}</p>{body}</section>'
        )
    return "\n".join(out)


# Detail pages

def links(items):
    if not items:
        return ""
    a = "".join(f'<a href="{e(l["url"])}" rel="noopener">{e(l["label"])}<span aria-hidden="true">&nbsp;›</span></a>' for l in items)
    return f'<div class="links">{a}</div>'


def block(title, html):
    return f"<h2>{title}</h2>{html}" if html else ""


def para(v):
    return f"<p>{e(v)}</p>" if v else ""


def gallery(p, heading="Screens"):
    c = p.get("case")
    if c:  # private apps: portrait phone screens and a GIF
        figs = "".join(f'<figure><img src="../{e(i["src"])}" alt="{e(i["alt"])}" loading="lazy" width="780" height="1688"><figcaption>{e(i["alt"])}</figcaption></figure>' for i in c["images"])
        g = c["gif"]
        gif = f'<div class="gif"><figure><img src="../{e(g["src"])}" alt="{e(g["alt"])}" loading="lazy" width="320" height="692"><figcaption>{e(g["alt"])}</figcaption></figure></div>'
        return f'<h2>Demo</h2><p class="note">{e(c["demoNote"])}</p><div class="gallery">{figs}</div>{gif}'
    if not p.get("gallery"):
        return ""
    figs = "".join(f'<figure><img src="../{e(i["src"])}" alt="{e(i["alt"])}" loading="lazy" width="{i["width"]}" height="{i["height"]}"><figcaption>{e(i["alt"])}</figcaption></figure>' for i in p["gallery"])
    return f'<h2>{heading}</h2><div class="shots">{figs}</div>'


def page(p, prev, nxt, sec):
    c = p.get("case") or {}
    crumbs = [f'<a href="../index.html">Home</a>', f'<a href="../index.html#{e(sec["id"])}">{e(sec["title"])}</a>']
    if p.get("group"):
        crumbs.append(f'<a href="../index.html#{anchor(p["group"])}">{e(p["group"])}</a>')
    crumbs = '<span aria-hidden="true"> › </span>'.join(crumbs)
    back = f'../index.html#{anchor(p["group"]) if p.get("group") else e(sec["id"])}'
    built = ul(c["does"]) if c else para(p.get("built"))
    private = ""
    if c:
        private = block("Security and privacy", ul(c["privacy"])) + "<p>There is no public link and no sign-up: the app holds real people's data, so this page shows a demo made with invented data instead.</p>"
    fig = p.get("figure")
    if fig:  # reports: key-figure strip and the project's own chart first; the typographic cover stays on the home card
        top = f'<p class="keyfig"><strong>{e(fig["value"])}</strong> <span>{e(fig["label"])}</span></p>' + gallery(p, "From the project")
        bottom = ""
    else:
        top = f'<img class="hero-shot" src="../{e(p["cover"])}" alt="" width="1200" height="750">'
        bottom = gallery(p)
    note = f'<p class="note">{e(p["note"])}</p>' if p.get("note") else ""
    pn = (f'<a class="prev" href="{e(prev["slug"])}.html"><span>Previous</span>{e(prev["title"])}</a>' if prev else "<span></span>")
    pn += (f'<a class="next" href="{e(nxt["slug"])}.html"><span>Next</span>{e(nxt["title"])}</a>' if nxt else "")
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])} | Knut Barka, AI projects</title>
<meta name="description" content="{e(p["summary"])}">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="nav-inner">
  <a class="brand" href="../index.html">Knut Barka</a>
  <a href="../index.html#finance" class="hide-sm">Finance tools</a>
  <a href="../index.html#course" class="hide-sm">Course work</a>
  <a href="../index.html#private" class="hide-sm">Private apps</a>
  <a href="../how-i-work.html">How I work with AI</a>
</div></header>
<main id="main" class="detail">
<nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>
<div class="page-head">
  {status(p)}
  <h1>{e(p["title"])}</h1>
  <p class="lead">{e(p["intro"])}</p>
  {chips(p["stack"])}
  {links(p["links"])}{note}
</div>
{top}
<div class="prose">
  {block("The problem", para(p.get("problem") or c.get("problem")))}
  {block("What I built", built)}
  {block("How AI was used", para(p.get("ai") or c.get("ai")))}
  {block("How it was checked", para(p.get("checked")))}
  {block("Key result", para(p.get("result")))}
  {block("Cost", para(p.get("cost")))}
  {private}
  <h2>Status</h2><p>{e(p["status"])}</p>
</div>
{bottom}
<p class="back"><a href="{back}"><span aria-hidden="true">‹&nbsp;</span>Back to {e(p.get("group") or sec["title"])}</a></p>
<nav class="prevnext" aria-label="More projects">{pn}</nav>
</main>
<footer>
  <span>Knut Barka</span>
  <a href="../how-i-work.html">How I work with AI</a>
  <a href="https://knutbarka.vercel.app" rel="noopener">CV site</a>
  <span>No cookies, no tracking.</span>
</footer>
</body>
</html>
"""


def pages(d):
    ps, secs = d["projects"], {s["id"]: s for s in d["sections"]}
    return {
        f"projects/{p['slug']}.html": page(p, ps[i - 1] if i else None, ps[i + 1] if i + 1 < len(ps) else None, secs[p["section"]])
        for i, p in enumerate(ps)
    }


def splice(text, body):
    a, b = text.index(START) + len(START), text.index(END)
    return text[:a] + "\n" + body + "\n" + text[b:]


def main():
    d = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    index = ROOT / "index.html"
    want = {"index.html": splice(index.read_text(encoding="utf-8"), home(d)), **pages(d)}
    stale = []
    for name, new in want.items():
        path = ROOT / name
        if not path.exists() or path.read_text(encoding="utf-8") != new:
            stale.append(name)
            if "--check" not in sys.argv:
                path.parent.mkdir(exist_ok=True)
                path.write_text(new, encoding="utf-8", newline="\n")
    if "--check" in sys.argv:
        if stale:
            sys.exit(f"Out of sync with projects.json: {', '.join(stale)}. Run: py scripts/render.py")
        print("HTML matches projects.json")
    else:
        print("Updated: " + (", ".join(stale) or "nothing (already in sync)"))


if __name__ == "__main__":
    main()
