# Defence notes: Assignment 3, case 6, AI portfolio

## Why a separate static site, not an extension of my CV site

- Different readers. The CV site is for employers and is kept short. This site is for the course and shows everything, including small course cases and work in progress.
- No risk to the CV site. It runs on its own framework and Vercel project; changing it for an exam could break it.
- Static HTML and CSS with one small script (theme button and filter; without it every project still shows), no build step on the host and no dependencies to update, so it will still work in February 2027 without maintenance. No API calls, no cookies, no analytics.

## Why demos instead of live links for the private apps

- Each app has its own reason, shown on its page under "Why it is not public".
- Bajerbanken holds real friends' photos, names and counts. A sign-up link would invite strangers into a private database.
- Gnier has one user, me, behind a login with sign-ups switched off. I do not have a licence to republish the stores' price data, so the app stays private; a public version would need licensed data.
- So each app has a case page: problem, what it does, how I used AI, security choices, and screenshots made with invented data. For Bajerbanken I ran a copy against a local database in Docker with an invented group; for Gnier I used the screenshots its own design preview makes with invented products.

## How to add a project

Add one entry to `projects.json` (id, section, group for course work, title, status, summary, ai, checked, result, cost, stack, links), then run `py scripts/render.py`, commit and push. For a private app add a `case` block and images under `img/<id>/`.

## Why the cards are rendered into the HTML, not by JavaScript

- The content is in the page itself, so it shows with JavaScript off, in reader mode, to search engines and link previews, and in `curl`. Before, a visitor without JavaScript saw "Loading projects…".
- `projects.json` stays the one source. `scripts/render.py` (Python standard library only) writes the home cards between `<!-- render:start -->` and `<!-- render:end -->` in `index.html`, and writes every page in `projects/` in full.
- The generated HTML is committed, so Vercel serves plain files with no build step. If someone edits `projects.json` and forgets to render, `py scripts/render.py --check` fails, and a GitHub Action runs that check on every push.
- Each project, including the two private apps, has its own page at `projects/<slug>.html`. Old links to `case.html#bajerbanken` and `#gnier` still work: the part after `#` never reaches the server, so `case.html` uses two lines of JavaScript to forward them, and shows both links for anyone without JavaScript.

## Why a gallery home page with one page per project

- The home page had grown into 20 long cards. A reader now sees every project at a glance (image, title, one line, tags) and clicks into the one they care about.
- Every detail page has the same order: problem, what I built, how AI was used, how it was checked, key result, cost, links, status, then screens. Previous and next links let an examiner read them in a row.
- The images are real: screenshots of the live sites taken with Playwright (`scripts/visuals.py`), the projects' own charts, and the approved demo screens of the private apps. Reports without a site get a plain typographic cover with one figure from their result. No AI-generated or stock images.
- I left screens out where taking them would cost money or show personal data: the interview simulator's Start button calls the paid API, and a P-card search would show real cardholder names.

## Why the cards look like posters

- Easy to scan: each section has one colour (course work cobalt, finance yellow, private apps tomato), and inside course work each assignment has its own shade, so 16 course cards do not merge. A filter shows one assignment or section with its project count.
- Each report cover is flat colour with one large number or one simple chart from the project's own result files. Two live sites whose screenshots were unreadable tables at card size (policy assistant, P-card audit) get a number instead; their screenshots stay on their pages. The other live sites show a cropped screenshot, centred on the colour. The private apps and Rubber Stamp show their own app icons, copied unchanged from their repos.
- Covers load as images and cannot see the theme button, so their colours are fixed and work in light and dark.
- `scripts/covers.py` reads the source files and stops if a number differs from what the site says, so a chart cannot drift from the data. PROJECTS.md lists every cover with its source file and numbers.
- The fanciness scatter cuts its axis at DKK 25 bn and shows Novo Nordisk as an arrow above it; the regression line is still fitted on all 82 companies. That is the point of the case: the effect rests on one company.
- Trendslop leads with the pre-registered asymmetry, 2,9 pp; the exploratory one-sentence result stays on the page with its caveat.
- `scripts/check_covers.py` renders each cover at card size and fails on text that overflows, overlaps or touches its box, text under 4.5:1 contrast or too small to read, a font that does not load, or a cover that changes with the device theme.

## How the numbers were checked (28.11.2026)

Every key result and cover figure was compared with the project's own report, README, LOG or result files. Two were reworded:
- Build-A-Replication: the card said "91,5 % before, 95,4 % after". Those were the fake-cutoff column, not a before/after effect. The report's result is that the fake 2010 cutoff changed accuracy by −0,7 percentage points [−1,7; 0,0] on 297 paired items; plain recall was 91,5 % (1990-2010) and 94,6 % (2011 to June 2026). The 70 % to 10 % is for large firms only, now stated.
- Build-A-Case: the cover showed "AUC 0,461". The case's own summary leads with screening: my matcher and the professional engine both found all 20 sanctioned customers among 200 with 7 false alarms. That is now the cover figure; the leak story (0,813 to 0,461) stays in the key result.

## How push-to-deploy works

- The Vercel project `knut-ai-portfolio` is connected to the GitHub repo `knbarka-beep/ai-portfolio` with `main` as production branch.
- A push to `main` makes GitHub notify Vercel, which deploys the commit to production at https://knut-ai-portfolio.vercel.app. A push to any other branch gets its own preview URL.
- There is no build command: Vercel uploads the files as they are, minus what `.vercelignore` excludes (Markdown, `.env*`, screenshots, scripts).
- To roll back, promote an earlier deployment in the Vercel dashboard or `git revert` and push.

## Likely questions, short answers

- **What is the common thread?** AI builds and drafts; something independent checks it: a script without AI, an answer key fixed before the run, or me.
- **How do you know the numbers on the site are true?** Every figure is copied from the project's own README, LOG or report. PROJECTS.md lists the source per project; anything not stated there says "missing".
- **"Each project says how it was checked", really?** Every card has a "How it was checked" line taken from that project's tests, evaluation scripts or logs. For Pokémon evolve the files showed no check, so it said "Not documented" until Knut confirmed the hand testing on 28.11.2026.
- **Which project are you proudest of?** Variance Cockpit or the AML queue: the AI output is measured against planted truth with rules set before the run, and the weak results are reported.
- **What did the AI get wrong?** Invoice extraction: a cheap model invented a discount to make the sums work. Startup runway: it rounded numbers wrongly. Variance Cockpit v1 and v2 had look-ahead that inflated scores.
- **What would you not trust AI with?** Closing AML cases or approving drafts without review; it should order the queue, not decide.
- **How do you handle API keys?** Environment variables or host secrets, never in code, never printed; server functions keep keys off the browser; a pre-commit hook blocks key prefixes.
- **What did it cost?** Mostly free tiers and a Claude Pro subscription; the API runs were between USD 0,0137 and USD 0,80 each, with caps set before running.
- **Why is some work "in progress"?** Sycophancy and Trendslop are still running; the site shows them honestly without results.
- **Is this site itself made with AI?** Yes, built with Claude Code from my brief. I checked every claim against the source files and approved the demo images.
