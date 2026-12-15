# AI portfolio

Static site: https://knut-ai-portfolio.vercel.app. Content lives in `projects.json`.

After editing projects.json run `py scripts/render.py`. It writes the home cards into `index.html` and one page per project into `projects/<slug>.html`; `py scripts/render.py --check` fails if any of them is out of date (also run by GitHub Actions on every push). A push to `main` deploys to production on Vercel; there is no build step.

Images live in `img/projects/<slug>/`. `py scripts/visuals.py [slug ...]` re-makes the screenshots (needs Playwright and Pillow): `cover.webp` of each live site and the approved demo images for the private apps. Look at every image before committing it. In `projects.json`, `cover` is what the home card shows and `screenshot` is the large image on the project page.

Design: printed-poster look. Course work is cobalt, with one colour per assignment (1 cobalt, 2 light blue, 3 navy); Finance tools are sun yellow; Private apps are tomato. Light mode is a cool grey page with white cards; dark mode is near black with slightly lighter cards. The theme follows the device, and a button on every page switches it (`assets/site.js`, stored in localStorage). The home page has a filter by assignment and section. Type is Archivo (`assets/fonts`, SIL OFL), served from this site.

`py scripts/covers.py` draws twelve course covers as SVG posters from each project's own result files (it stops if a source number changed) and crops the live-site screenshots into `card.webp` for the cards. `py scripts/check_covers.py` (Playwright) fails if cover text overflows, overlaps, is too small, has under 4.5:1 contrast, or if a cover changes with the device theme. Sources and numbers per cover are in PROJECTS.md. Bajerbanken, Gnier and Rubber Stamp show their own app icons, copied from their repos.

`case.html` only forwards old `case.html#bajerbanken` and `case.html#gnier` links to `projects/bajerbanken.html` and `projects/gnier.html`.
