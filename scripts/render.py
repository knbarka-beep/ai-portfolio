"""Write the project cards from projects.json into index.html and case.html.

Run after every edit of projects.json:   py scripts/render.py
Check only (exits 1 if the HTML is out of date):   py scripts/render.py --check
"""
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, END = "<!-- render:start -->", "<!-- render:end -->"


def e(s):
    return escape(str(s), quote=True)


def chips(items):
    return '<ul class="chips" aria-label="Tools">' + "".join(f"<li>{e(t)}</li>" for t in items) + "</ul>"


def field(label, value):
    return f"<div><dt>{label}</dt><dd>{e(value)}</dd></div>" if value else ""


def links(items):
    if not items:
        return ""
    a = "".join(f'<a href="{e(l["url"])}" rel="noopener">{e(l["label"])}<span aria-hidden="true">&nbsp;›</span></a>' for l in items)
    return f'<div class="links">{a}</div>'


def status(p):
    return f'<span class="status {e(p["status"].lower().replace(" ", "-"))}">{e(p["status"])}</span>'


def card(p):
    note = f'\n    <p class="note">{e(p["note"])}</p>' if p.get("note") else ""
    return f"""<article class="card">
    {status(p)}
    <h4>{e(p["title"])}</h4>
    <p class="summary">{e(p["summary"])}</p>
    <dl>{field("How AI was used", p.get("ai"))}{field("How it was checked", p.get("checked"))}{field("Result", p.get("result"))}{field("Cost", p.get("cost"))}</dl>
    {chips(p["stack"])}{note}
    {links(p["links"])}
  </article>"""


def private_card(p):
    img = p["case"]["images"][0]
    return f"""<article class="card private-card">
    <div>
      {status(p)}
      <h4 style="margin-top:14px">{e(p["title"])}</h4>
      <p class="summary" style="margin:10px 0 14px">{e(p["summary"])}</p>
      <dl style="margin-bottom:14px">{field("How it was checked", p.get("checked"))}{field("Cost", p.get("cost"))}</dl>
      {chips(p["stack"])}
      <div class="links"><a href="case.html#{e(p["id"])}">Read the case and see the demo<span aria-hidden="true">&nbsp;›</span></a></div>
    </div>
    <div class="shot"><img src="{e(img["src"])}" alt="{e(img["alt"])}" loading="lazy" width="780" height="1688"></div>
  </article>"""


def home(d):
    out = []
    for s in d["sections"]:
        mine = [p for p in d["projects"] if p["section"] == s["id"]]
        if s.get("groups"):
            body = "".join(
                f'<h3 class="group">{e(g)}</h3><div class="grid">' + "".join(card(p) for p in mine if p.get("group") == g) + "</div>"
                for g in s["groups"]
            )
        elif s["id"] == "private":
            body = '<div class="grid" style="grid-template-columns:1fr">' + "".join(private_card(p) for p in mine) + "</div>"
        else:
            body = '<div class="grid">' + "".join(card(p) for p in mine) + "</div>"
        out.append(
            f'<section class="block" id="{e(s["id"])}" aria-labelledby="h-{e(s["id"])}">\n'
            f'<h2 id="h-{e(s["id"])}">{e(s["title"])}</h2><p class="section-intro">{e(s["intro"])}</p>{body}</section>'
        )
    return "\n".join(out)


def ul(items):
    return "<ul>" + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"


def case(p):
    c = p["case"]
    gallery = "".join(
        f'<figure><img src="{e(i["src"])}" alt="{e(i["alt"])}" loading="lazy" width="780" height="1688"><figcaption>{e(i["alt"])}</figcaption></figure>'
        for i in c["images"]
    )
    gif = ""
    if c.get("gif"):
        g = c["gif"]
        gif = f'<div class="gif"><figure><img src="{e(g["src"])}" alt="{e(g["alt"])}" loading="lazy" width="320" height="692"><figcaption>{e(g["alt"])}</figcaption></figure></div>'
    return f"""<section class="case" id="{e(p["id"])}" aria-labelledby="h-{e(p["id"])}">
  <h2 id="h-{e(p["id"])}">{e(p["title"])}</h2><p class="lead">{e(p["summary"])}</p>{chips(p["stack"])}
  <div class="prose">
    <h3>The problem</h3><p>{e(c["problem"])}</p>
    <h3>What it does</h3>{ul(c["does"])}
    <h3>How I used AI</h3><p>{e(c["ai"])}</p>
    <h3>How it was checked</h3><p>{e(p["checked"])}</p>
    {f'<h3>Cost</h3><p>{e(p["cost"])}</p>' if p.get("cost") else ""}
    <h3>Security and privacy</h3>{ul(c["privacy"])}
    <p>There is no public link and no sign-up: the app holds real people's data, so this page shows a demo instead.</p>
    <h3>Demo</h3><p class="note">{e(c["demoNote"])}</p>
  </div>
  <div class="gallery">{gallery}</div>
  {gif}
</section>"""


def cases(d):
    ps = [p for p in d["projects"] if p.get("case")]
    toc = '<p class="pill-links">' + "".join(f'<a class="btn ghost" href="#{e(p["id"])}">{e(p["title"])}</a>' for p in ps) + "</p>"
    return toc + "\n" + "\n".join(case(p) for p in ps)


def splice(text, body):
    a, b = text.index(START) + len(START), text.index(END)
    return text[:a] + "\n" + body + "\n" + text[b:]


def main():
    d = json.loads((ROOT / "projects.json").read_text(encoding="utf-8"))
    stale = []
    for name, body in (("index.html", home(d)), ("case.html", cases(d))):
        path = ROOT / name
        old = path.read_text(encoding="utf-8")
        new = splice(old, body)
        if new != old:
            stale.append(name)
            if "--check" not in sys.argv:
                path.write_text(new, encoding="utf-8", newline="\n")
    if "--check" in sys.argv:
        if stale:
            sys.exit(f"Out of sync with projects.json: {', '.join(stale)}. Run: py scripts/render.py")
        print("HTML matches projects.json")
    else:
        print("Updated: " + (", ".join(stale) or "nothing (already in sync)"))


if __name__ == "__main__":
    main()
