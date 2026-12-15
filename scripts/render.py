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
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%231F45D8'/%3E%3Ctext x='16' y='22' font-family='Arial' font-size='15' font-weight='900' fill='white' text-anchor='middle'%3EKB%3C/text%3E%3C/svg%3E"
NEW_TAB = '<span class="vh"> (opens in a new tab)</span>'
# Logos with too little contrast on their colour sit on a plain white tile.
LOGO_ON_WHITE = {"phantom-payee"}
# Pre-paint theme: set the saved choice before the first paint so the page does not flash.
THEME = '<script>try{var t=localStorage.getItem("theme");if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}</script>'


def e(s):
    return escape(str(s), quote=True)


def anchor(s):
    return s.lower().replace(" ", "-")


def ext(url, label, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{e(url)}" target="_blank" rel="noopener">{label}{NEW_TAB}</a>'


def tech(items):
    return f'<p class="tech"><span class="vh">Built with: </span>{" · ".join(e(t) for t in items)}</p>'


def ul(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def ordered(d):
    """Projects in the order of the sections, so the home page and previous/next agree."""
    rank = {s["id"]: i for i, s in enumerate(d["sections"])}
    return sorted(d["projects"], key=lambda p: rank[p["section"]])


def colour(p):
    """Colour class: each course assignment has its own colour; other sections use the section's."""
    return "s-" + (anchor(p["group"]) if p.get("group") else p["section"])


def filters(p):
    return p.get("group") and anchor(p["group"]) or p["section"]


def nav(up, current=None):
    here = ' aria-current="page"' if current == "how" else ""
    return (f'<header class="nav"><div class="nav-inner">\n'
            f'  <a class="brand" href="{up}index.html">Knut Barka</a>\n'
            f'  <a href="{up}index.html#course" class="hide-sm">Course work</a>\n'
            f'  <a href="{up}index.html#finance" class="hide-sm">Finance tools</a>\n'
            f'  <a href="{up}index.html#private" class="hide-sm">Private apps</a>\n'
            f'  <a href="{up}how-i-work.html"{here}>How I work with AI</a>\n'
            f'  <button class="theme" type="button" aria-pressed="false" hidden><span class="theme-label">Dark mode</span></button>\n'
            f'</div></header>')


# Home page

def tile(p, i):
    lazy = ' loading="lazy"' if i > 2 else ""
    img = f'<img src="{e(p["cover"])}" alt="" width="1200" height="750"{lazy}>'
    if "/logo." in p["cover"]:  # the app's own logo, centred
        cover = f'<div class="cover logo{" on-white" if p["slug"] in LOGO_ON_WHITE else ""}"><img src="{e(p["cover"])}" alt=""{lazy}></div>'
    elif p["cover"].endswith(".svg"):
        cover = f'<div class="cover">{img}</div>'
    else:  # a screenshot crop (scripts/covers.py), centred on the colour
        cover = f'<div class="cover shot">{img}</div>'
    return (f'<a class="tile {colour(p)}" href="projects/{e(p["slug"])}.html">{cover}'
            f'<h4>{e(p["title"])}</h4><p>{e(p["summary"])}</p>{tech(p["tags"])}</a>')


def filter_bar(d, ps):
    opts = [("all", "All", len(ps))]
    for s in d["sections"]:
        for g in s.get("groups") or [None]:
            key = anchor(g) if g else s["id"]
            label = g or {"finance": "Finance", "private": "Private"}.get(s["id"], s["title"])
            opts.append((key, label, sum(1 for p in ps if filters(p) == key)))
    btns = "".join(f'<button type="button" value="{k}" aria-pressed="{str(k == "all").lower()}">{e(l)} <span class="n">{n}</span></button>'
                   for k, l, n in opts)
    return (f'<div class="filter" role="group" aria-label="Show projects" hidden>{btns}</div>'
            f'<p class="vh filter-status" aria-live="polite"></p>')


def home(d):
    ps = ordered(d)
    out, i = [filter_bar(d, ps)], 0
    for s in d["sections"]:
        mine = [p for p in ps if p["section"] == s["id"]]
        groups = s.get("groups") or [None]
        body = ""
        for g in groups:
            if g:
                body += f'<div class="group s-{anchor(g)}" data-f="{anchor(g)}"><h3 id="{anchor(g)}">{e(g)}</h3>'
            body += '<div class="gallery-grid">'
            for p in (p for p in mine if p.get("group") == g):
                body += tile(p, i)
                i += 1
            body += "</div>" + ("</div>" if g else "")
        keys = " ".join(anchor(g) for g in s["groups"]) if s.get("groups") else s["id"]
        out.append(
            f'<section class="block s-{e(s["id"])}" id="{e(s["id"])}" data-f="{keys}" aria-labelledby="h-{e(s["id"])}">\n'
            f'<div class="block-head"><h2 id="h-{e(s["id"])}">{e(s["title"])}</h2><p>{e(s["intro"])}</p></div>{body}</section>'
        )
    return "\n".join(out)


# Detail pages

def links(items):
    if not items:
        return ""
    return '<div class="links">' + "".join(ext(l["url"], e(l["label"])) for l in items) + "</div>"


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
    crumbs = '<span aria-hidden="true"> / </span>'.join(crumbs)
    back = f'../index.html#{anchor(p["group"]) if p.get("group") else e(sec["id"])}'
    built = ul(c["does"]) if c else para(p.get("built"))
    private = ""
    if c:
        private = block("Security and privacy", ul(c["privacy"])) + block("Why it is not public", para(c["whyPrivate"]))
    fig = p.get("figure")
    if fig:  # reports: key-figure strip and the project's own chart first; the poster cover stays on the home card
        top = f'<p class="keyfig"><strong>{e(fig["value"])}</strong> <span>{e(fig["label"])}</span></p>' + gallery(p, "From the project")
        bottom = ""
    else:
        top = f'<div class="hero-shot"><img src="../{e(p.get("screenshot", p["cover"]))}" alt="" width="1200" height="750"></div>'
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
{THEME}
<link rel="preload" href="../assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{nav("../")}
<main id="main" class="detail">
<div class="band {colour(p)}"><div class="band-inner">
  <nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>
  <p class="status">{e(p["status"])}</p>
  <h1>{e(p["title"])}</h1>
  <p class="lead">{e(p["intro"])}</p>
  {tech(p["stack"])}
  {links(p["links"])}{note}
</div></div>
<div class="body {colour(p)}">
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
<p class="back"><a href="{back}"><span aria-hidden="true">←&nbsp;</span>Back to {e(p.get("group") or sec["title"])}</a></p>
<nav class="prevnext" aria-label="More projects">{pn}</nav>
</div>
</main>
<footer>
  <span>Knut Barka</span>
  <a href="../how-i-work.html">How I work with AI</a>
  {ext("https://knutbarka.vercel.app", "CV site")}
  <span>No cookies, no tracking.</span>
</footer>
</body>
</html>
"""


def pages(d):
    ps, secs = ordered(d), {s["id"]: s for s in d["sections"]}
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
