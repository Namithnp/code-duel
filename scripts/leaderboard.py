"""Code Duel scorekeeper.

  python scripts/leaderboard.py                  rebuild README.md and site/index.html from scores/*.json
  python scripts/leaderboard.py stamp WEEK A..B  add git stats for commit range A..B to scores/WEEK.json
                                                 (the grading workflow runs this right after the judge)
"""
import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
MEDALS = ["🥇", "🥈", "🥉"]
MIN_DAY_LINES = 10  # a day counts toward momentum only if its commits add this many lines
LANGS = {
    ".py": "Python", ".ipynb": "Notebook", ".js": "JavaScript", ".mjs": "JavaScript", ".ts": "TypeScript",
    ".rs": "Rust", ".go": "Go", ".c": "C", ".h": "C", ".cpp": "C++", ".cc": "C++", ".hpp": "C++",
    ".java": "Java", ".kt": "Kotlin", ".cs": "C#", ".rb": "Ruby", ".lua": "Lua", ".hs": "Haskell",
    ".zig": "Zig", ".jl": "Julia", ".r": "R", ".sql": "SQL", ".sh": "Shell", ".ps1": "PowerShell",
    ".html": "HTML", ".css": "CSS", ".glsl": "Shaders", ".wgsl": "Shaders", ".asm": "Assembly", ".s": "Assembly",
    ".md": "Notes", ".txt": "Notes",
}


# ---------- reading untrusted judge output ----------

def clamp(value, hi):
    # the judge's output is untrusted: non-numbers count as 0, numbers are held to the rubric range
    try:
        return max(0, min(hi, round(float(value))))
    except (TypeError, ValueError):
        return 0


def text(value, limit=300):
    return value.strip()[:limit] if isinstance(value, str) else ""


def obj(value):
    return value if isinstance(value, dict) else {}


def momentum(active_days, hi):
    # 1 day = 5, 2+ days = 10: rewards coming back mid-week without turning it into a daily chore
    return min(hi, 5 * max(0, active_days))


def list_players(root):
    return sorted(d.name for d in (root / "players").iterdir() if d.is_dir() and not d.name.startswith("."))


def load_week(f, root, rubric, players):
    raw = obj(json.loads(f.read_text(encoding="utf-8")))
    judged, stats = obj(raw.get("players")), obj(raw.get("stats"))
    for name in judged:
        if name not in players:
            print(f"warning: {f.name} scores unknown player {name!r}, ignored", file=sys.stderr)

    w = {k: {} for k in ("scores", "penalty", "bonus", "experiments", "insight", "topics", "stats", "totals")}
    w["name"] = f.stem
    found = obj(raw.get("discovery"))
    w["discovery"] = {"player": found["player"], "text": text(found.get("text"), 500)} if found.get("player") in players else None

    for p in players:
        entry, st = obj(judged.get(p)), obj(stats.get(p))
        got = obj(entry.get("scores"))
        w["scores"][p] = {
            # shortcut: every auto criterion is momentum, add a "source" field if a second one appears
            c: momentum(int(st.get("active_days", 0)), spec["max"]) if spec.get("auto") else clamp(got.get(c), spec["max"])
            for c, spec in rubric["criteria"].items()
        }
        pen = obj(entry.get("penalty"))
        w["penalty"][p] = {"points": clamp(pen.get("points"), rubric["penalties"]["max"]), "reason": text(pen.get("reason"))}
        w["bonus"][p] = rubric["bonus"]["discovery"] if w["discovery"] and w["discovery"]["player"] == p else 0
        exps = entry.get("experiments") if isinstance(entry.get("experiments"), list) else []
        w["experiments"][p] = [{k: text(e.get(k)) for k in ("title", "path", "question", "finding")} for e in exps[:8] if isinstance(e, dict)]
        best = obj(entry.get("best_insight"))
        w["insight"][p] = {"text": text(best.get("text"), 500), "where": text(best.get("where"), 200)} if text(best.get("text")) else None
        topics = entry.get("topics") if isinstance(entry.get("topics"), list) else []
        w["topics"][p] = [t for t in (text(t, 40).lower() for t in topics[:6]) if t]
        w["stats"][p] = st
        w["totals"][p] = max(0, sum(w["scores"][p].values()) + w["bonus"][p] - w["penalty"][p]["points"])

    best = max(w["totals"].values(), default=0)
    top = [p for p in players if w["totals"][p] == best]
    w["winner"] = top[0] if best > 0 and len(top) == 1 else None
    review = root / "weeks" / f"{f.stem}.md"
    w["review"] = review.read_text(encoding="utf-8") if review.exists() else ""
    return w


# ---------- git stats (run by the workflow, trusted) ----------

def git_stats(root, rng, player, week):
    year, num = (int(x) for x in week.split("-W"))
    monday = date.fromisocalendar(year, num, 1)
    in_week = {(monday + timedelta(days=i)).isoformat() for i in range(7)}
    out = subprocess.run(
        ["git", "log", "--no-merges", "--numstat", "--date=short", "--format=@%ad", rng, "--", f"players/{player}/"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    commits, added, deleted, files, days, langs, day = 0, 0, 0, set(), {}, {}, None
    for line in out.splitlines():
        if line.startswith("@"):
            commits, day = commits + 1, line[1:]
            continue
        parts = line.split("\t")
        if len(parts) != 3:
            continue
        a, d = (int(n) if n.isdigit() else 0 for n in parts[:2])  # binary files show "-"
        added, deleted = added + a, deleted + d
        files.add(parts[2])
        days[day] = days.get(day, 0) + a
        lang = LANGS.get(Path(parts[2].rstrip("}")).suffix.lower(), "Other")
        langs[lang] = langs.get(lang, 0) + a
    return {
        "commits": commits, "lines_added": added, "lines_deleted": deleted, "files": len(files),
        # only days inside the graded week count, so backdated commits earn nothing
        "active_days": sum(v >= MIN_DAY_LINES for d, v in days.items() if d in in_week), "days": days, "languages": langs,
    }


def stamp(root, week, rng):
    f = root / "scores" / f"{week}.json"
    data = obj(json.loads(f.read_text(encoding="utf-8")))
    data["range"], data["graded_to"] = rng, rng.split("..")[1]
    data["stats"] = {p: git_stats(root, rng, p, week) for p in list_players(root)}
    f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------- analytics ----------

def tally(pairs):
    out = {}
    for k, v in pairs:
        out[k] = out.get(k, 0) + v
    return out


def summarize(players, weeks, rubric, repo=None):
    standings = []
    for p in players:
        totals = [w["totals"][p] for w in weeks]
        streak = 0
        for w in reversed(weeks):
            if w["winner"] != p:
                break
            streak += 1
        best = max(weeks, key=lambda w: w["totals"][p], default=None)
        days = tally(kv for w in weeks for kv in obj(w["stats"][p].get("days")).items())
        langs = tally(kv for w in weeks for kv in obj(w["stats"][p].get("languages")).items())
        topics = tally((t, 1) for w in weeks for t in w["topics"][p])
        standings.append({
            "player": p,
            "total": sum(totals),
            "wins": sum(w["winner"] == p for w in weeks),
            "last": totals[-1] if totals else None,
            "avg": round(sum(totals) / len(totals), 1) if totals else 0,
            "best": {"week": best["name"], "points": best["totals"][p]} if best else None,
            "streak": streak,
            "discoveries": sum(w["bonus"][p] > 0 for w in weeks),
            "commits": sum(w["stats"][p].get("commits", 0) for w in weeks),
            "lines": sum(w["stats"][p].get("lines_added", 0) for w in weeks),
            "active_days": sum(w["stats"][p].get("active_days", 0) for w in weeks),
            "experiments": sum(len(w["experiments"][p]) for w in weeks),
            "days": days,
            "languages": sorted(langs.items(), key=lambda kv: -kv[1]),
            "topics": sorted(topics.items(), key=lambda kv: (-kv[1], kv[0])),
            "profile": {c: round(sum(w["scores"][p][c] for w in weeks) / len(weeks), 1) if weeks else 0 for c in rubric["criteria"]},
        })
    # league table: weeks won decide the rank, points only break ties, so one blowout week can't bury the season
    standings.sort(key=lambda s: (-s["wins"], -s["total"], s["player"]))
    return {"players": players, "rubric": rubric, "standings": standings, "weeks": weeks, "repo": repo, "min_day_lines": MIN_DAY_LINES}


# ---------- outputs ----------

def render_readme(s):
    players, cols, rubric = s["players"], " | ".join(s["players"]), s["rubric"]
    out = ["## 🏆 Standings", "", "_Ranked by weeks won; total points break ties._", "",
           "| Rank | Player | Weeks won | Points | Avg / week | Win streak |", "|---|---|---:|---:|---:|---:|"]
    for i, r in enumerate(s["standings"]):
        out.append(f"| {MEDALS[i] if i < len(MEDALS) else i + 1} | **{r['player']}** | {r['wins']} | {r['total']} | {r['avg']} | {r['streak']} |")

    if s["weeks"]:
        w = s["weeks"][-1]
        out += ["", f"## 🔍 Latest week: {w['name']}", "", f"| | {cols} |", "|---|" + "---:|" * len(players)]
        for c, spec in rubric["criteria"].items():
            out.append(f"| {spec['title']} (/{spec['max']}) | " + " | ".join(str(w["scores"][p][c]) for p in players) + " |")
        out.append("| 🔬 Discovery bonus | " + " | ".join(f"+{w['bonus'][p]}" if w["bonus"][p] else "-" for p in players) + " |")
        out.append("| Penalty | " + " | ".join(f"-{w['penalty'][p]['points']}" if w["penalty"][p]["points"] else "-" for p in players) + " |")
        out.append("| **Total** | " + " | ".join(f"**{w['totals'][p]}**" for p in players) + " |")
        if w["discovery"]:
            out += ["", f"**🔬 Discovery of the week ({w['discovery']['player']}):** {w['discovery']['text']}"]
        out += ["", f"Full review: [weeks/{w['name']}.md](weeks/{w['name']}.md)"]

        out += ["", "## 📅 Week by week", "", f"| Week | {cols} | Winner |", "|---|" + "---:|" * len(players) + "---|"]
        for w in reversed(s["weeks"]):
            scores = " | ".join(str(w["totals"][p]) for p in players)
            out.append(f"| [{w['name']}](weeks/{w['name']}.md) | {scores} | {w['winner'] or 'draw'} |")
    else:
        out += ["", "_No weeks graded yet. The first grading runs Sunday 20:00 IST._"]

    out += ["", "## 📏 Scoring", "", "| Criterion | Max | What it rewards |", "|---|---:|---|"]
    for spec in rubric["criteria"].values():
        out.append(f"| **{spec['title']}** | {spec['max']} | {spec['summary']} |")
    out.append(f"| **🔬 Discovery bonus** | +{rubric['bonus']['discovery']} | {rubric['bonus']['summary']} |")
    out.append(f"| **Penalties** | up to -{rubric['penalties']['max']} | {' '.join(rubric['penalties']['rules'])} |")
    out += ["", "The judge's full band descriptions are in [`rubric.json`](rubric.json)."]
    return "\n".join(out)


def repo_url(root):
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=root, capture_output=True, text=True)
    url = r.stdout.strip().removesuffix(".git")
    return url if url.startswith("https://github.com/") else None


def build(root):
    rubric = json.loads((root / "rubric.json").read_text(encoding="utf-8"))
    players = list_players(root)
    weeks = [load_week(f, root, rubric, players) for f in sorted((root / "scores").glob("*.json"))]
    s = summarize(players, weeks, rubric, repo_url(root))

    readme = root / "README.md"
    text_ = readme.read_text(encoding="utf-8")
    if START not in text_ or END not in text_:
        sys.exit("README.md is missing the leaderboard markers")
    head, rest = text_.split(START, 1)
    tail = rest.split(END, 1)[1]
    readme.write_text(f"{head}{START}\n{render_readme(s)}\n{END}{tail}", encoding="utf-8")

    # "</" escaped so judge text can never close the <script> it is embedded in
    data = json.dumps(s, ensure_ascii=False).replace("</", "<\\/")
    template = (root / "site" / "template.html").read_text(encoding="utf-8")
    (root / "site" / "index.html").write_text(template.replace("__DATA__", data, 1), encoding="utf-8")


def main(argv, root=Path(__file__).resolve().parent.parent):
    if argv[:1] == ["stamp"] and len(argv) == 3:
        stamp(root, argv[1], argv[2])
    elif not argv:
        build(root)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
