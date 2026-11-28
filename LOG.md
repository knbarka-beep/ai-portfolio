# LOG: Assignment 3, case 6, AI portfolio

| Date | Step | Notes |
|---|---|---|
| 27.11.2026 | Inventory, read-only | Read README, LOG, SUBMISSION, DEFENCE_NOTES, CLAUDE.md and docs in 19 projects. Assignment 1 and 2 are in `Documents_AiAaB`, not `Documents`. Wrote PROJECTS.md. |
| 27.11.2026 | Link check | All live sites returned 200 (Streamlit after its cookie redirect). 11 public repos; `bajerbanken` and `tilbudsapp` are private and not linked. No claude.ai artifact links found. |
| 27.11.2026 | Bajerbanken demo | Copied the repo to a scratch folder without `.env*` and `.git`. Started local Supabase in Docker (all 36 migrations applied). Seeded an invented group with 6 nicknames, 22 posts and placeholder photos. Captured 5 screens and 20 GIF frames with Playwright. The real repo, `.env.local` and production database were not touched. |
| 27.11.2026 | Gnier demo | Used the committed `/dev/design` screenshots (invented data); left out the profile screen. GIF built from 5 existing screenshots. |
| 27.11.2026 | Site | index.html, how-i-work.html, case.html, assets/, projects.json. axe-core: 0 WCAG A/AA violations on 4 pages × 2 themes × desktop and mobile; no horizontal scroll. Fixed squashed gallery images. |
| 27.11.2026 | Stopped for image approval | Knut approved the Bajerbanken images; Gnier needed neutral chain labels. |
| 27.11.2026 | Gnier re-capture | Scratch copy of tilbudsapp without `.env*` and `.git`; two strings changed to "billigere end Kæde B" and "Kæde B-tilbud"; `uge` and `vare` re-captured with the repo's own `scripts/shots.mts` against `/dev/design`. GIF rebuilt. Grep of the site for Rema, Netto, Lidl, Føtex and Coop: no hits. |
| 27.11.2026 | Clean-up | `npx supabase stop` for the Bajerbanken stack; both scratch copies deleted. |
| 27.11.2026 | Two more Assignment 1 projects | Added ml-case and annual report fanciness from their notes and case document. |
| 27.11.2026 | GitHub | Created public repo knbarka-beep/ai-portfolio and pushed. |
| 27.11.2026 | Vercel | Checked that no project of that name existed, created the new project `knut-ai-portfolio` and deployed to production with `.vercelignore` excluding Markdown, `.env*` and `.vercel`. The `knutbarka` project was not touched. |
| 27.11.2026 | Live checks | https://knut-ai-portfolio.vercel.app: all 31 project links and image assets return 200, `TODO_KNUT.md` and `.env.local` return 404. axe-core: no WCAG A/AA violations on 4 pages in light and dark, desktop and mobile; no horizontal scroll. Screenshots in `screenshots/`. |
| 28.11.2026 | Honest checks | Hero sentence replaced with Knut's wording. Every card has a `checked` field taken from the project's own tests, evaluation scripts and logs; Pokémon evolve says "Not documented". Searched again for missing facts: added Build-A-Case and ML case part 1 cost, Build-A-LLM check method; the rest is listed in TODO_KNUT.md. Bajerbanken problem now in Knut's words. |
| 28.11.2026 | HTML without JavaScript | `scripts/render.py` writes the cards from `projects.json` into `index.html` and `case.html` between `render:start`/`render:end` markers; `assets/app.js` removed. Both private-app cases are on `case.html` with anchors. `--check` exits 1 when the HTML is out of date (tested), and a GitHub Action runs it on every push. **After editing projects.json run `py scripts/render.py`.** |

API cost of this case: USD 0 (no model API calls; built in Claude Code on the subscription).
