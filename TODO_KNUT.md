# TODO for Knut

## 1. Demo images (done)

- Bajerbanken images and GIF: approved by Knut on 27.11.2026.
- Gnier `uge.webp`, `vare.webp` and their GIF frames: re-captured from the `/dev/design` preview on a scratch copy of tilbudsapp with two strings changed ("billigere end Kæde B", "Kæde B-tilbud"). The tilbudsapp repo was not edited. The scratch copies of both apps are deleted, and local Supabase is stopped.

## 2. Facts the files do not state ("missing" in PROJECTS.md)

Costs and the Pokémon check were confirmed by Knut on 28.11.2026 and are on the site. Sycophancy, Trendslop and Phantom Payee were filled in from their result files on 15.12.2026. Still missing:

| Project | Missing | Where I looked |
|---|---|---|
| Pokémon evolve | A key result | README, SUBMISSION, REQUIREMENTS, all 10 commit messages |
| Bajerbanken | Key result (for example how many people use it); cost is not on the site (CLAUDE.md says "Free tiers only") | README, CLAUDE.md, notes files, git log |
| Gnier | A key result | CLAUDE.md, README, PROGRESS.md, beslutninger, git log |

Add a value to `projects.json` when you have it, then run `py scripts/render.py`.

## 3. Decisions

- Course projects without a public repo: ml-case, annual-report-fanciness, cx-report, Build-A-Case, Teach the Assistant, Sycophancy, Trendslop, Build-A-Replication. Phantom Payee and the interview simulator are public repos (check them for `.env` and key files before the exam too). If you publish any, first check for `.env`, key files, the help-desk Gmail address and the course teacher's name and email. Build-A-Case has a key file in `server/`.
- Bajerbanken problem statement: now your own words (28.11.2026). Checked against the source on 28.11.2026: dual photo is in `src/components/camera-capture.tsx` (back camera, then front after a countdown, combined into one 4:5 picture) and is now in "What it does"; counts per beer are on the drink catalogue and drink pages (`/drink`, `drink_totals`, `group_drink_stats`), so that sentence stays.
- The hero text is mine, except the sentence on checking, which is yours (28.11.2026). Read it aloud once; change it in `index.html` if it does not sound like you.
- Theme follows the device setting by default. Every page also has a light/dark button; the choice is stored in the browser (localStorage, key "theme") and nothing else. To reset it, clear the site data for the domain.

## 4. Before the exam and until February 2027

- Read the two reworded key results (Build-A-Replication and Build-A-Case) and the short card lines on the home page once; change `summary` or `result` in `projects.json` if a word is not yours, then run `py scripts/render.py`.
- If a live site changes, re-make its images with `py scripts/visuals.py <slug>` and look at them before committing.
- The interview simulator has only its start screen. The live site now runs on the Gemini free tier, so Start no longer costs money, but Google may use what is typed. If you want a feedback screen, take it yourself from one real interview with no personal data.

- The two Streamlit apps (policy assistant, P-card audit) fall asleep and show a wake-up screen. Open them the day before the exam.
- Done 16.12.2026: AI interview simulator: both real transcripts are in SUBMISSION.md and linked from the site.
- Deploys: every push to `main` now goes live by itself (checked 28.11.2026). Run `py scripts/render.py` before committing an edit of `projects.json`; the GitHub Action fails if you forget.
- All links were live on 28.11.2026. Re-check before the exam: `curl -sL -o /dev/null -w "%{http_code}" <url>` for each link in `projects.json`.
- Docker Desktop is still open; the Supabase containers are stopped. Quit Docker if you do not need it.

## 5. Checked and fine

- No claude.ai artifact links were found in any of the source folders, so none needed listing.
- Private repos `bajerbanken` and `tilbudsapp` are not linked anywhere on the site.
- No API keys, tokens, Supabase URLs, the help-desk Gmail address or the teacher's name appear in the site files.

## 6. Added 15.12.2026 (please check)

- Sycophancy card: subcase 1's blind sheet for the positivity judge (`feedback_check.csv`, column `knut_more_positive_A_or_B`) is empty. The card says a second model, not a person, rated those pairs. Fill the sheet or leave the wording.
- Trendslop card: I could not find any file about "two independent AI reviews", so the card does not mention them. Add a line to `checked` if they exist and you have the notes.
- Phantom Payee card: new, from README, LOG and results. Hours are in LOG.md but not on the card.
- Interview simulator: the card now says Gemini free tier and that real transcripts are not finished. Done 16.12.2026: both real transcripts are linked and that sentence is removed.
