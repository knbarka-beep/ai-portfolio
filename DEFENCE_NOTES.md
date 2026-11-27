# Defence notes: Assignment 3, case 6, AI portfolio

## Why a separate static site, not an extension of my CV site

- Different readers. The CV site is for employers and is kept short. This site is for the course and shows everything, including small course cases and work in progress.
- No risk to the CV site. It runs on its own framework and Vercel project; changing it for an exam could break it.
- Static HTML, CSS and a little JavaScript has no build step and no dependencies to update, so it will still work in February 2027 without maintenance. No API calls, no cookies, no analytics.

## Why demos instead of live links for the private apps

- Bajerbanken holds real friends' photos, names and counts. Gnier is a one-user app with sign-up switched off, and its price source may only be used privately.
- A sign-up link would invite strangers into a private database.
- So each app has a case page: problem, what it does, how I used AI, security choices, and screenshots made with invented data. For Bajerbanken I ran a copy against a local database in Docker with an invented group; for Gnier I used the screenshots its own design preview makes with invented products.

## How to add a project

Add one entry to `projects.json` (id, section, group for course work, title, status, summary, ai, result, cost, stack, links), commit and push. The page renders it; no other file changes. For a private app add a `case` block and images under `img/<id>/`.

## Likely questions, short answers

- **What is the common thread?** AI builds and drafts; something independent checks it: a script without AI, an answer key fixed before the run, or me.
- **How do you know the numbers on the site are true?** Every figure is copied from the project's own README, LOG or report. PROJECTS.md lists the source per project; anything not stated there says "missing".
- **Which project are you proudest of?** Variance Cockpit or the AML queue: the AI output is measured against planted truth with rules set before the run, and the weak results are reported.
- **What did the AI get wrong?** Invoice extraction: a cheap model invented a discount to make the sums work. Startup runway: it rounded numbers wrongly. Variance Cockpit v1 and v2 had look-ahead that inflated scores.
- **What would you not trust AI with?** Closing AML cases or approving drafts without review; it should order the queue, not decide.
- **How do you handle API keys?** Environment variables or host secrets, never in code, never printed; server functions keep keys off the browser; a pre-commit hook blocks key prefixes.
- **What did it cost?** Mostly free tiers and a Claude Pro subscription; the API runs were between USD 0,0137 and USD 0,80 each, with caps set before running.
- **Why is some work "in progress"?** Sycophancy and Trendslop are still running; the site shows them honestly without results.
- **Is this site itself made with AI?** Yes, built with Claude Code from my brief. I checked every claim against the source files and approved the demo images.
