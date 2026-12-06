# ⚔️ Code Duel

Two coders, one private repo. Every Sunday at 20:00 IST an AI judge reads the week's commits, scores each player against the rubric, writes a review, and updates this page.

<!-- LEADERBOARD:START -->
## 🏆 Standings

| Rank | Player | Points | Weeks won | Last week |
|---|---|---:|---:|---:|
| 🥇 | **namith** | 0 | 0 | - |
| 🥈 | **shield44** | 0 | 0 | - |

_No weeks graded yet. The first grading runs Sunday 20:00 IST._
<!-- LEADERBOARD:END -->

## How it works

- **Your code goes in `players/<your-name>/`.** Anything outside your folder isn't graded. Organise it however you like (one folder per project works well).
- **Only new work counts.** Each week the judge grades the commits made since the last grading, nothing older.
- **Scoring** is in [`rubric.json`](rubric.json): ambition, quality, correctness, learning, consistency, 100 points a week. Change it together; it applies from the next week on.
- **The live page** (standings, points chart, reviews) is rebuilt into `site/index.html` and deployed to Vercel after every grading.
- **Reviews** land in [`weeks/`](weeks/): what each of you built, the best part, and one concrete thing to fix.
- **Grade right now:** Actions tab → *Weekly grading* → *Run workflow*. Running it again in the same week regrades that week.
- **Don't edit `scores/` or `README.md` by hand**: the bot owns them. To fix a score, edit the week's JSON in `scores/` and run `python scripts/leaderboard.py`.
- Text in your code that talks to the judge or begs for points costs you 10 quality points.
