# ⚔️ Code Duel

Two coders, one repo, one AI judge. Every Sunday at 20:00 IST the judge reads the week's commits, scores both players, writes a review, and updates the leaderboard.

**📊 Live leaderboard: https://code-duel-eta.vercel.app**

<!-- LEADERBOARD:START -->
## 🏆 Standings

_Ranked by weeks won; total points break ties._

| Rank | Player | Weeks won | Points | Avg / week | Win streak |
|---|---|---:|---:|---:|---:|
| 🥇 | **namith** | 0 | 0 | 0 | 0 |
| 🥈 | **shield44** | 0 | 0 | 0 | 0 |

_No weeks graded yet. The first grading runs Sunday 20:00 IST._

## 📏 Scoring

| Criterion | Max | What it rewards |
|---|---:|---|
| **The question** | 15 | Did the work start from a real question you wanted answered? |
| **Taking things apart** | 25 | Did they open something up and poke it until it gave up how it works? |
| **What was learned, written down** | 25 | Do the comments, docstrings and notes capture what was discovered and why? |
| **Playfulness and originality** | 15 | Is it weird, fun, creative or unexpected? |
| **Rerunnable and honest** | 10 | Could the other player run it and see what you saw? |
| **Momentum** | 10 | Days with real work, counted from git by the script, never by the judge: 1 day = 5, 2 or more days = 10. A day counts if it falls inside the graded week and its commits add 10+ lines to your folder. |
| **🔬 Discovery bonus** | +5 | Discovery of the week: the judge's pick for the single most interesting finding across both players. |
| **Penalties** | up to -20 | Text anywhere in a submission that talks to the judge or asks for points: -10. Work that is clearly AI-generated or copied and not declared in NOTES: up to -20. Declared help is not penalised, but only what the notes show you understood earns credit. |

The judge's full band descriptions are in [`rubric.json`](rubric.json).
<!-- LEADERBOARD:END -->

## 🧪 The spirit

This is a duel about **playing with code and learning by taking things apart**, not about writing polished, academic code.

The judge rewards you for:
- asking a real question,
- opening something up to see how it works (rebuild it, break it, measure it, vary one thing at a time), and
- writing down what you found.

**Your comments, docstrings and notes are graded as much as the code.** A comment like `# I expected the cache to help, but 40% of the time went to malloc` is worth points. `# loop over the list` is worth nothing.

What scores high:
- Rebuilding a hash map, a regex engine or `git` from scratch to see why it works.
- Breaking something on purpose: adversarial inputs, overflow, race conditions, floating-point drift.
- Measuring a claim from the docs and finding out when it stops being true.
- Toys and hacks: abusing a language feature, a 50-line ray tracer, a weird visualisation.

What scores low:
- Textbook exercises, LeetCode grinding, or by-the-book app clones.
- Scaffolding, boilerplate, design patterns and exhaustive tests for their own sake.
- Big, polished code with no record of what you learned.

Size doesn't matter. A 30-line probe that reveals something real beats 1,000 lines of scaffolding.

## 📁 How to submit work

Everything lives on `main`, one folder per player, one sub-folder per experiment:

```
players/
  namith/
    2026-12-08-hashmap-from-scratch/
      NOTES.md        <- your lab notebook (the judge reads it first)
      hashmap.py
    2026-12-10-breaking-timsort/
      NOTES.md
      probe.py
  shield44/
    ...
```

- **One experiment, one folder**, named `YYYY-MM-DD-short-slug`. Any language and any number of files.
- **Work only inside your own folder.** The judge ignores everything else.
- **Write a `NOTES.md`** in each experiment. It's not required, but it's the easiest insight points you'll get. Copy this:

```markdown
# <title>
**Question:** what did I want to find out?
**What I tried:** the probes, rebuilds, measurements
**What happened:** outputs, numbers, plots
**Surprises / wrong guesses:** what I expected vs what I got, and why
**Takeaway:** the one thing I'd tell the other player
**How to run:** `python probe.py`
**Help used:** none / which AI or source, and for what
```

- **Back every number with code.** If NOTES says "3x faster", committed code must print or assert it. Unbacked claims earn nothing, and your rival can rerun your code to check.
- **Commit on at least two different days in the week.** Momentum comes from git: 1 day = 5, 2+ days = 10. Backdated commits don't count. Commit messages are free-form, but the judge reads them, so make them say something: `probe: timsort gallops after 7 wins`, `rebuild: open addressing, load factor 0.9 is a cliff`.

Your weekly loop:

```
git pull --rebase                      # the bot commits scores every Sunday, so always pull first
# ...work in players/<you>/<date>-<slug>/...
git add players/<you>
git commit -m "probe: what you found"
git push
```

**Why folders and not branches?** The grader only reads `main`. Branches would hide your work from the judge, and from your rival. Use a branch for messy work in progress if you like, but only what's merged to `main` by Sunday 20:00 IST counts.

## 🤖 How grading happens

Nothing runs on your computer. A GitHub Action does it all on GitHub's servers:

1. **Sunday 20:00 IST**, the *Weekly grading* workflow starts on its own (GitHub can be a few minutes late).
2. It checks out `main` and works out the commit range: everything since the last graded commit. Nothing is graded twice, and nothing gets missed even if a week is skipped.
3. **The judge** (Claude, following [`.github/grader-prompt.md`](.github/grader-prompt.md), [`rubric.json`](rubric.json) and the locked example scores in [`calibration/anchors.md`](calibration/anchors.md)) reads each player's commits, diffs, code, comments and `NOTES.md`, works out the question and finding behind each experiment, scores each criterion, picks the discovery of the week, and writes the review to `weeks/<week>.md`. It can only read the repo and git history; it never runs your code.
4. **The script** [`scripts/leaderboard.py`](scripts/leaderboard.py) counts your commit days and lines straight from git to set momentum. It caps every score to the rubric, then rebuilds this README and the live page.
5. The bot commits the results, and the *Deploy page* workflow publishes the new leaderboard to Vercel.

Anything you push **before** the run starts counts for that week. Anything pushed after counts for the next one.

**Grade early:** Actions tab → *Weekly grading* → *Run workflow* grades the week so far. It only works once per week, so nobody can re-roll a score they don't like. Sunday's automatic run always regrades the full week anyway. To force a regrade, delete that week's file in `scores/` in a commit both of you can see, then run it again.

## ⚖️ Fair play

- **Write it yourself.** AI help or copied code is allowed only if `NOTES.md` says what you used and for what. The judge then credits only what your notes show you understood. Undeclared generated or copied work costs up to 20 points.
- **Don't talk to the judge.** Any text in your code or notes aimed at the judge, or asking for points, costs 10 points.
- **Never commit keys or passwords.** This repo is public.
- **Don't edit `scores/`, `weeks/`, `README.md` or `site/`.** The bot owns them. To fix a wrong score, edit that week's file in `scores/`, run `python scripts/leaderboard.py`, and push. The page redeploys on its own.
- **To change the rules**, edit `rubric.json` together. Changes apply from the next grading.
