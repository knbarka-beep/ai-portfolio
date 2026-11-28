# AI portfolio

Static site: https://knut-ai-portfolio.vercel.app. Content lives in `projects.json`.

After editing projects.json run `py scripts/render.py`. It writes the cards into `index.html` and `case.html`; `py scripts/render.py --check` fails if they are out of date (also run by GitHub Actions on every push). A push to `main` deploys to production on Vercel; there is no build step.
