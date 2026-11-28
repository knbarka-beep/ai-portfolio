# Defence notes: Assignment 3, case 6, AI portfolio

## Why a separate static site, not an extension of my CV site

- Different readers. The CV site is for employers and is kept short. This site is for the course and shows everything, including small course cases and work in progress.
- No risk to the CV site. It runs on its own framework and Vercel project; changing it for an exam could break it.
- Static HTML and CSS, no JavaScript, no build step on the host and no dependencies to update, so it will still work in February 2027 without maintenance. No API calls, no cookies, no analytics.

## Why demos instead of live links for the private apps

- Bajerbanken holds real friends' photos, names and counts. Gnier is a one-user app with sign-up switched off, and its price source may only be used privately.
- A sign-up link would invite strangers into a private database.
- So each app has a case page: problem, what it does, how I used AI, security choices, and screenshots made with invented data. For Bajerbanken I ran a copy against a local database in Docker with an invented group; for Gnier I used the screenshots its own design preview makes with invented products.

## How to add a project

Add one entry to `projects.json` (id, section, group for course work, title, status, summary, ai, checked, result, cost, stack, links), then run `py scripts/render.py`, commit and push. For a private app add a `case` block and images under `img/<id>/`.

## Why the cards are rendered into the HTML, not by JavaScript

- The content is in the page itself, so it shows with JavaScript off, in reader mode, to search engines and link previews, and in `curl`. Before, a visitor without JavaScript saw "Loading projects…".
- `projects.json` stays the one source. `scripts/render.py` (Python standard library only) writes the cards between `<!-- render:start -->` and `<!-- render:end -->` in `index.html` and `case.html`.
- The generated HTML is committed, so Vercel serves plain files with no build step. If someone edits `projects.json` and forgets to render, `py scripts/render.py --check` fails, and a GitHub Action runs that check on every push.
- The two private-app cases are now one page, `case.html`, with an anchor per app (`case.html#bajerbanken`).

## How push-to-deploy works

- The Vercel project `knut-ai-portfolio` is connected to the GitHub repo `knbarka-beep/ai-portfolio` with `main` as production branch.
- A push to `main` makes GitHub notify Vercel, which deploys the commit to production at https://knut-ai-portfolio.vercel.app. A push to any other branch gets its own preview URL.
- There is no build command: Vercel uploads the files as they are, minus what `.vercelignore` excludes (Markdown, `.env*`, screenshots, scripts).
- To roll back, promote an earlier deployment in the Vercel dashboard or `git revert` and push.

## Likely questions, short answers

- **What is the common thread?** AI builds and drafts; something independent checks it: a script without AI, an answer key fixed before the run, or me.
- **How do you know the numbers on the site are true?** Every figure is copied from the project's own README, LOG or report. PROJECTS.md lists the source per project; anything not stated there says "missing".
- **"Each project says how it was checked", really?** Every card has a "How it was checked" line taken from that project's tests, evaluation scripts or logs. Where the files show no check (Pokémon evolve) the card says "Not documented" instead of inventing one.
- **Which project are you proudest of?** Variance Cockpit or the AML queue: the AI output is measured against planted truth with rules set before the run, and the weak results are reported.
- **What did the AI get wrong?** Invoice extraction: a cheap model invented a discount to make the sums work. Startup runway: it rounded numbers wrongly. Variance Cockpit v1 and v2 had look-ahead that inflated scores.
- **What would you not trust AI with?** Closing AML cases or approving drafts without review; it should order the queue, not decide.
- **How do you handle API keys?** Environment variables or host secrets, never in code, never printed; server functions keep keys off the browser; a pre-commit hook blocks key prefixes.
- **What did it cost?** Mostly free tiers and a Claude Pro subscription; the API runs were between USD 0,0137 and USD 0,80 each, with caps set before running.
- **Why is some work "in progress"?** Sycophancy and Trendslop are still running; the site shows them honestly without results.
- **Is this site itself made with AI?** Yes, built with Claude Code from my brief. I checked every claim against the source files and approved the demo images.
