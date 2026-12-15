# AI portfolio

Static site: https://knut-ai-portfolio.vercel.app. Content lives in `projects.json`.

After editing projects.json run `py scripts/render.py`. It writes the home cards into `index.html` and one page per project into `projects/<slug>.html`; `py scripts/render.py --check` fails if any of them is out of date (also run by GitHub Actions on every push). A push to `main` deploys to production on Vercel; there is no build step.

Images live in `img/projects/<slug>/` as webp. `py scripts/visuals.py [slug ...]` re-makes them (needs Playwright and Pillow): screenshots of the live sites, a typographic cover from the project's `figure` for reports, and a cover from the approved demo images for the private apps. Look at every image before committing it.

The covers of the eleven report projects are drawn as SVG from each project's own result files by `py scripts/covers.py` (it stops if a source number changed); `py scripts/check_covers.py` (Playwright) then fails if any cover text overflows or overlaps. Sources and numbers per cover are listed in PROJECTS.md. No third-party icons are used.

`case.html` only forwards old `case.html#bajerbanken` and `case.html#gnier` links to `projects/bajerbanken.html` and `projects/gnier.html`.
