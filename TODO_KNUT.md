# TODO for Knut

## 1. Demo images (done)

- Bajerbanken images and GIF: approved by Knut on 27.11.2026.
- Gnier `uge.webp`, `vare.webp` and their GIF frames: re-captured from the `/dev/design` preview on a scratch copy of tilbudsapp with two strings changed ("billigere end Kæde B", "Kæde B-tilbud"). The tilbudsapp repo was not edited. The scratch copies of both apps are deleted, and local Supabase is stopped.

## 2. Facts the files do not state ("missing" in PROJECTS.md)

- Pokémon evolve: a key result and how the AI output was checked.
- Machine learning case: cost of parts 1 and 3.
- Annual report fanciness: cost of the Gemini scoring run.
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

- Course projects without a public repo: ml-case, annual-report-fanciness, cx-report, Build-A-Case, Teach the Assistant, Sycophancy, Trendslop, Build-A-Replication. If you publish any, first check for `.env`, key files, the help-desk Gmail address and the course teacher's name and email. Build-A-Case has a key file in `server/`.
- Bajerbanken problem statement ("racing to 10.000 beers together and wanted one place to log them, with a photo for each one") is my summary of the README and CLAUDE.md. Rewrite it in your words if you like.
- The hero text is mine. Read it aloud once; change it in `index.html` if it does not sound like you.
- Theme follows the device setting (light or dark). There is no toggle, so nothing is stored in the browser. To show dark mode at the exam, switch the laptop's theme.

## 4. Before the exam and until February 2027

- The two Streamlit apps (policy assistant, P-card audit) fall asleep and show a wake-up screen. Open them the day before the exam.
- AI interview simulator: SUBMISSION.md there still lacks your two real transcripts.
- When Sycophancy and Trendslop finish, change `"status": "In progress"` and fill in `ai`, `result`, `cost` in `projects.json`.
- All links were live on 27.11.2026. Re-check before the exam: `curl -sL -o /dev/null -w "%{http_code}" <url>` for each link in `projects.json`.
- Docker Desktop is still open; the Supabase containers are stopped. Quit Docker if you do not need it.

## 5. Checked and fine

- No claude.ai artifact links were found in any of the source folders, so none needed listing.
- Private repos `bajerbanken` and `tilbudsapp` are not linked anywhere on the site.
- No API keys, tokens, Supabase URLs, the help-desk Gmail address or the teacher's name appear in the site files.
