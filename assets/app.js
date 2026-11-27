// Renders projects.json. Add a project by adding an entry there; no build step.
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const slug = (s) => s.toLowerCase().replace(/\s+/g, "-");

const chips = (list) => `<ul class="chips" aria-label="Tools">${list.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>`;
const field = (label, value) => (value ? `<div><dt>${label}</dt><dd>${esc(value)}</dd></div>` : "");
const links = (list) =>
  list.length ? `<div class="links">${list.map((l) => `<a href="${esc(l.url)}" rel="noopener">${esc(l.label)}<span aria-hidden="true">&nbsp;›</span></a>`).join("")}</div>` : "";

function card(p) {
  return `<article class="card">
    <span class="status ${slug(p.status)}">${esc(p.status)}</span>
    <h4>${esc(p.title)}</h4>
    <p class="summary">${esc(p.summary)}</p>
    <dl>${field("How the AI was checked", p.ai)}${field("Result", p.result)}${field("Cost", p.cost)}</dl>
    ${chips(p.stack)}
    ${p.note ? `<p class="note">${esc(p.note)}</p>` : ""}
    ${links(p.links)}
  </article>`;
}

function privateCard(p) {
  const img = p.case.images[0];
  return `<article class="card private-card">
    <div>
      <span class="status ${slug(p.status)}">${esc(p.status)}</span>
      <h4 style="margin-top:14px">${esc(p.title)}</h4>
      <p class="summary" style="margin:10px 0 14px">${esc(p.summary)}</p>
      ${chips(p.stack)}
      <div class="links"><a href="case.html?id=${esc(p.id)}">Read the case and see the demo<span aria-hidden="true">&nbsp;›</span></a></div>
    </div>
    ${img ? `<div class="shot"><img src="${esc(img.src)}" alt="${esc(img.alt)}" loading="lazy" width="780" height="1688"></div>` : ""}
  </article>`;
}

async function load() {
  const res = await fetch("projects.json");
  if (!res.ok) throw new Error("projects.json " + res.status);
  return res.json();
}

async function renderHome() {
  const root = document.getElementById("projects");
  try {
    const { sections, projects } = await load();
    root.innerHTML = sections
      .map((s) => {
        const mine = projects.filter((p) => p.section === s.id);
        const body = s.groups
          ? s.groups.map((g) => `<h3 class="group">${esc(g)}</h3><div class="grid">${mine.filter((p) => p.group === g).map(card).join("")}</div>`).join("")
          : `<div class="grid"${s.id === "private" ? ' style="grid-template-columns:1fr"' : ""}>${mine.map(s.id === "private" ? privateCard : card).join("")}</div>`;
        return `<section class="block" id="${esc(s.id)}" aria-labelledby="h-${esc(s.id)}">
          <h2 id="h-${esc(s.id)}">${esc(s.title)}</h2><p class="section-intro">${esc(s.intro)}</p>${body}</section>`;
      })
      .join("");
    if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
  } catch (e) {
    root.innerHTML = `<p class="error">The project list could not be loaded (${esc(e.message)}).</p>`;
  }
}

async function renderCase() {
  const root = document.getElementById("case");
  const id = new URLSearchParams(location.search).get("id");
  try {
    const { projects } = await load();
    const p = projects.find((x) => x.id === id && x.case);
    if (!p) throw new Error("no case called " + id);
    const c = p.case;
    document.title = `${p.title} | Knut Barka, AI projects`;
    root.innerHTML = `
      <div class="page-head"><p class="eyebrow">Private app</p><h1>${esc(p.title)}</h1><p class="lead">${esc(p.summary)}</p>${chips(p.stack)}</div>
      <div class="prose">
        <h2>The problem</h2><p>${esc(c.problem)}</p>
        <h2>What it does</h2><ul>${c.does.map((d) => `<li>${esc(d)}</li>`).join("")}</ul>
        <h2>How I used AI</h2><p>${esc(c.ai)}</p>
        <h2>Security and privacy</h2><ul>${c.privacy.map((d) => `<li>${esc(d)}</li>`).join("")}</ul>
        <p>There is no public link and no sign-up: the app holds real people's data, so this page shows a demo instead.</p>
        <h2>Demo</h2><p class="note">${esc(c.demoNote)}</p>
      </div>
      <div class="gallery">${c.images.map((i) => `<figure><img src="${esc(i.src)}" alt="${esc(i.alt)}" loading="lazy" width="780" height="1688"><figcaption>${esc(i.alt)}</figcaption></figure>`).join("")}</div>
      ${c.gif ? `<div class="gif"><figure><img src="${esc(c.gif.src)}" alt="${esc(c.gif.alt)}" loading="lazy" width="320" height="692"><figcaption>${esc(c.gif.alt)}</figcaption></figure></div>` : ""}
      <p style="margin-top:40px"><a href="index.html#private">‹ Back to all projects</a></p>`;
  } catch (e) {
    root.innerHTML = `<div class="page-head"><h1>Not found</h1><p class="lead">${esc(e.message)}. <a href="index.html">Back to all projects</a></p></div>`;
  }
}

if (document.getElementById("projects")) renderHome();
if (document.getElementById("case")) renderCase();
