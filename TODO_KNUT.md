# TODO for Knut

## 1. Approve the demo images (blocks deploy)

Bajerbanken, captured from a copy of the app on this laptop against a local Supabase in Docker, seeded with an invented group ("Demo Beer Club"), six beer-word nicknames (Humle, Malt, Skum, Kapsel, Pant, Gær), `@example.test` emails and placeholder photos labelled "Demo photo, invented data". The real `.env.local` and the production database were never used.

- `img/bajerbanken/feed.webp`
- `img/bajerbanken/leaderboard.webp`
- `img/bajerbanken/chat.webp`
- `img/bajerbanken/profile.webp`
- `img/bajerbanken/groups.webp`
- `img/bajerbanken/demo.gif` (12 frames: feed scroll, leaderboard week/month/all time, chat, profile)

Gnier, taken from the screenshots already committed in `tilbudsapp/docs/design/etter/` (the `/dev/design` preview with invented products and prices). I left out `profil` because it shows the placeholder address `knut@eksempel.dk`.

- `img/gnier/uge.webp`, `img/gnier/vare.webp`, `img/gnier/mad.webp`, `img/gnier/ret.webp`, `img/gnier/liste.webp`
- `img/gnier/demo.gif` (steps through five existing screenshots; it is not a screen recording, and the case page says so)

Check: the Gnier screens contain the text "billigere end Rema" and "Netto-tilbud: ... fra en anden kæde". The prices are invented, but the chain names are visible. Gnier's CLAUDE.md says the unofficial price API must never be exposed publicly; the site does not name it. Decide if the chain names are fine.

Not used: `bajerbanken/design/*-mockup.html` contain what look like real first names.

## 2. Facts the files do not state ("missing" in PROJECTS.md)

- Pokémon evolve: a key result and how the AI output was checked.
- Customer experience report: cost.
- Build-A-Case: cost of the LLM second-review run.
- Teach the Assistant: cost.
- Build-A-LLM: cost and how outputs were checked.
- Sycophancy: result and cost (in progress).
- Trendslop: final result (in progress; LOG states about USD 0,56 so far).
- Bajerbanken: a key result (for example how many people use it). Not shown on the site.
- Gnier: cost of AI calls and a key result. Not shown on the site.

Cards with a missing cost simply leave the Cost line out. Add the value to `projects.json` when you have it.

## 3. Decisions

- Assignment 1 also has `ml-case` (sheep counting, shelves, overbooking) and `annual-report-fanciness`. They were not in your list, so they are not on the site. Add them?
- Course projects without a public repo: cx-report, Build-A-Case, Teach the Assistant, Sycophancy, Trendslop, Build-A-Replication. If you publish any, first check for `.env`, key files, the help-desk Gmail address and the course teacher's name and email. Build-A-Case has a key file in `server/`.
- Bajerbanken problem statement ("racing to 10.000 beers together and wanted one place to log them, with a photo for each one") is my summary of the README and CLAUDE.md. Rewrite it in your words if you like.
- The hero text is mine. Read it aloud once; change it in `index.html` if it does not sound like you.
- Theme follows the device setting (light or dark). There is no toggle, so nothing is stored in the browser. To show dark mode at the exam, switch the laptop's theme.

## 4. Before the exam and until February 2027

- The two Streamlit apps (policy assistant, P-card audit) fall asleep and show a wake-up screen. Open them the day before the exam.
- AI interview simulator: SUBMISSION.md there still lacks your two real transcripts.
- When Sycophancy and Trendslop finish, change `"status": "In progress"` and fill in `ai`, `result`, `cost` in `projects.json`.
- All links were live on 27.11.2026. Re-check before the exam: `curl -sL -o /dev/null -w "%{http_code}" <url>` for each link in `projects.json`.
- Local Supabase containers for the Bajerbanken demo still run in Docker. Stop them with `npx supabase stop` in the scratch copy, or in Docker Desktop (containers ending in `_bajerbanken`).

## 5. Checked and fine

- No claude.ai artifact links were found in any of the source folders, so none needed listing.
- Private repos `bajerbanken` and `tilbudsapp` are not linked anywhere on the site.
- No API keys, tokens, Supabase URLs, the help-desk Gmail address or the teacher's name appear in the site files.
