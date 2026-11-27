# LOG: Assignment 3, case 6, AI portfolio

| Date | Step | Notes |
|---|---|---|
| 27.11.2026 | Inventory, read-only | Read README, LOG, SUBMISSION, DEFENCE_NOTES, CLAUDE.md and docs in 19 projects. Assignment 1 and 2 are in `Documents_AiAaB`, not `Documents`. Wrote PROJECTS.md. |
| 27.11.2026 | Link check | All live sites returned 200 (Streamlit after its cookie redirect). 11 public repos; `bajerbanken` and `tilbudsapp` are private and not linked. No claude.ai artifact links found. |
| 27.11.2026 | Bajerbanken demo | Copied the repo to a scratch folder without `.env*` and `.git`. Started local Supabase in Docker (all 36 migrations applied). Seeded an invented group with 6 nicknames, 22 posts and placeholder photos. Captured 5 screens and 20 GIF frames with Playwright. The real repo, `.env.local` and production database were not touched. |
| 27.11.2026 | Gnier demo | Used the committed `/dev/design` screenshots (invented data); left out the profile screen. GIF built from 5 existing screenshots. |
| 27.11.2026 | Site | index.html, how-i-work.html, case.html, assets/, projects.json. axe-core: 0 WCAG A/AA violations on 4 pages × 2 themes × desktop and mobile; no horizontal scroll. Fixed squashed gallery images. |
| 27.11.2026 | Stopped for image approval | Deploy waits for Knut's approval of the images (TODO_KNUT.md section 1). |

API cost of this case: USD 0 (no model API calls; built in Claude Code on the subscription).
