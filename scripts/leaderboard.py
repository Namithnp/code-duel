"""Rebuild the README leaderboard and site/index.html from scores/*.json. Run: python scripts/leaderboard.py"""
import json
import sys
from pathlib import Path

START, END = "<!-- LEADERBOARD:START -->", "<!-- LEADERBOARD:END -->"
MEDALS = ["🥇", "🥈", "🥉"]


def clamp(value, hi):
    # the judge's output is untrusted: non-numbers count as 0, numbers are held to the rubric range
    try:
        return max(0, min(hi, round(float(value))))
    except (TypeError, ValueError):
        return 0


def load_weeks(root, rubric, players):
    weeks = []
    for f in sorted((root / "scores").glob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        week = {}
        for name, entry in raw.get("players", {}).items():
            if name not in players:
                print(f"warning: {f.name} scores unknown player {name!r}, ignored", file=sys.stderr)
                continue
            got = (entry or {}).get("scores") or {}
            week[name] = {c: clamp(got.get(c), spec["max"]) for c, spec in rubric.items()}
        review = root / "weeks" / f"{f.stem}.md"
        weeks.append((f.stem, week, review.read_text(encoding="utf-8") if review.exists() else ""))
    return weeks


def summarize(players, weeks, rubric):
    """Everything the README and the page show, computed once."""
    out_weeks = []
    for name, week, review in weeks:
        scores = {p: week.get(p, {c: 0 for c in rubric}) for p in players}
        totals = {p: sum(scores[p].values()) for p in players}
        best = max(totals.values(), default=0)
        top = [p for p in players if totals[p] == best]
        winner = top[0] if best > 0 and len(top) == 1 else None
        out_weeks.append({"name": name, "scores": scores, "totals": totals, "winner": winner, "review": review})
    standings = [{
        "player": p,
        "total": sum(w["totals"][p] for w in out_weeks),
        "wins": sum(w["winner"] == p for w in out_weeks),
        "last": out_weeks[-1]["totals"][p] if out_weeks else None,
    } for p in players]
    standings.sort(key=lambda s: (-s["total"], -s["wins"], s["player"]))
    return {"players": players, "rubric": rubric, "standings": standings, "weeks": out_weeks}


def render_readme(s):
    players, cols = s["players"], " | ".join(s["players"])
    out = ["## 🏆 Standings", "", "| Rank | Player | Points | Weeks won | Last week |", "|---|---|---:|---:|---:|"]
    for i, r in enumerate(s["standings"]):
        last = "-" if r["last"] is None else r["last"]
        out.append(f"| {MEDALS[i] if i < len(MEDALS) else i + 1} | **{r['player']}** | {r['total']} | {r['wins']} | {last} |")
    if not s["weeks"]:
        return "\n".join(out + ["", "_No weeks graded yet. The first grading runs Sunday 20:00 IST._"])

    w = s["weeks"][-1]
    out += ["", f"## 🔍 Latest week: {w['name']}", "", f"| Criterion | {cols} |", "|---|" + "---:|" * len(players)]
    for c, spec in s["rubric"].items():
        out.append(f"| {c} (/{spec['max']}) | " + " | ".join(str(w["scores"][p][c]) for p in players) + " |")
    out.append("| **total** | " + " | ".join(f"**{w['totals'][p]}**" for p in players) + " |")
    out += ["", f"Full review: [weeks/{w['name']}.md](weeks/{w['name']}.md)"]

    out += ["", "## 📅 Week by week", "", f"| Week | {cols} | Winner |", "|---|" + "---:|" * len(players) + "---|"]
    for w in reversed(s["weeks"]):
        scores = " | ".join(str(w["totals"][p]) for p in players)
        out.append(f"| [{w['name']}](weeks/{w['name']}.md) | {scores} | {w['winner'] or 'draw'} |")
    return "\n".join(out)


def main(root=Path(__file__).resolve().parent.parent):
    rubric = json.loads((root / "rubric.json").read_text(encoding="utf-8"))["criteria"]
    players = sorted(d.name for d in (root / "players").iterdir() if d.is_dir() and not d.name.startswith("."))
    s = summarize(players, load_weeks(root, rubric, players), rubric)

    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit("README.md is missing the leaderboard markers")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    readme.write_text(f"{head}{START}\n{render_readme(s)}\n{END}{tail}", encoding="utf-8")

    # "</" escaped so review text can never close the <script> it is embedded in
    data = json.dumps(s, ensure_ascii=False).replace("</", "<\\/")
    template = (root / "site" / "template.html").read_text(encoding="utf-8")
    (root / "site" / "index.html").write_text(template.replace("__DATA__", data, 1), encoding="utf-8")


if __name__ == "__main__":
    main()
