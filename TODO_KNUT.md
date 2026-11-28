# TODO for Knut

## 1. Demo images (done)

- Bajerbanken images and GIF: approved by Knut on 27.11.2026.
- Gnier `uge.webp`, `vare.webp` and their GIF frames: re-captured from the `/dev/design` preview on a scratch copy of tilbudsapp with two strings changed ("billigere end Kæde B", "Kæde B-tilbud"). The tilbudsapp repo was not edited. The scratch copies of both apps are deleted, and local Supabase is stopped.

## 2. Facts the files do not state ("missing" in PROJECTS.md)

Searched again on 28.11.2026. Found and added: Build-A-Case cost (USD 0 on the Gemini free tier, USD 0,0687 at list price, `worked_solution/results/llm_review.md`); ML case part 1 cost (ChatGPT free tier, CountThings free trial, `part1-notes.md`); Build-A-LLM check method (`NOTES.md`). Still missing:

| Project | Missing | Where I looked |
|---|---|---|
| Pokémon evolve | How the output was checked (card says "Not documented"); a key result | README, SUBMISSION, REQUIREMENTS, all 10 commit messages; no test files in the repo |
| Machine learning case | Cost of part 3 (Orange) and of the Claude-written OpenCV script | part1/2/3-notes.md |
| Annual report fanciness | Cost of the Gemini scoring run | score_reports.py, define_fancy.py, the case .docx. `scores.csv` logs tokens per report, but no price or free-tier statement, so I did not compute one |
| Customer experience report | Cost | LOG.md (models and minutes, no cost), README, AGENTS.md, the Assignment 2 PDF |
| Teach the Assistant | Cost | README, HANDIN.md, CHANGES.md, logs/ |
| Build-A-LLM | Cost (ran on the laptop; no statement either way) | NOTES.md, README |
| Sycophancy | Result and cost (in progress) | `usage_log.jsonl` has token counts per subcase but no USD; no LOG or README yet |
| Trendslop | Final result (parts B and C not run); cost so far USD 0,56 | LOG.md, results/cost_log.csv |
| Bajerbanken | Key result (for example how many people use it) | README, CLAUDE.md, notes files, git log |
| Gnier | Cost of AI calls and a key result | CLAUDE.md, README, PROGRESS.md, beslutninger, git log. Calls are logged in the `ai_calls` table, which I did not query |

Cards with a missing cost simply leave the Cost line out. Add the value to `projects.json` when you have it, then run `py scripts/render.py`.

## 3. Decisions

- Course projects without a public repo: ml-case, annual-report-fanciness, cx-report, Build-A-Case, Teach the Assistant, Sycophancy, Trendslop, Build-A-Replication. If you publish any, first check for `.env`, key files, the help-desk Gmail address and the course teacher's name and email. Build-A-Case has a key file in `server/`.
- Bajerbanken problem statement: now your own words (28.11.2026). Checked against the source on 28.11.2026: dual photo is in `src/components/camera-capture.tsx` (back camera, then front after a countdown, combined into one 4:5 picture) and is now in "What it does"; counts per beer are on the drink catalogue and drink pages (`/drink`, `drink_totals`, `group_drink_stats`), so that sentence stays.
- The hero text is mine, except the sentence on checking, which is yours (28.11.2026). Read it aloud once; change it in `index.html` if it does not sound like you.
- Theme follows the device setting (light or dark). There is no toggle, so nothing is stored in the browser. To show dark mode at the exam, switch the laptop's theme.

## 4. Before the exam and until February 2027

- The two Streamlit apps (policy assistant, P-card audit) fall asleep and show a wake-up screen. Open them the day before the exam.
- AI interview simulator: SUBMISSION.md there still lacks your two real transcripts.
- When Sycophancy and Trendslop finish, change `"status": "In progress"` and fill in `ai`, `checked`, `result`, `cost` in `projects.json`, then run `py scripts/render.py`.
- Deploys: every push to `main` now goes live by itself (checked 28.11.2026). Run `py scripts/render.py` before committing an edit of `projects.json`; the GitHub Action fails if you forget.
- All links were live on 28.11.2026. Re-check before the exam: `curl -sL -o /dev/null -w "%{http_code}" <url>` for each link in `projects.json`.
- Docker Desktop is still open; the Supabase containers are stopped. Quit Docker if you do not need it.

## 5. Checked and fine

- No claude.ai artifact links were found in any of the source folders, so none needed listing.
- Private repos `bajerbanken` and `tilbudsapp` are not linked anywhere on the site.
- No API keys, tokens, Supabase URLs, the help-desk Gmail address or the teacher's name appear in the site files.
