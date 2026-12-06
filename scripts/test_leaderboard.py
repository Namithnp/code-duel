"""Self-check for leaderboard.py. Run: python scripts/test_leaderboard.py"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

import leaderboard as lb

RUBRIC = {
    "criteria": {"a": {"max": 10, "title": "A", "summary": "a"}, "m": {"max": 10, "auto": True, "title": "M", "summary": "m"}},
    "bonus": {"discovery": 5, "summary": "b"},
    "penalties": {"max": 20, "rules": ["r"]},
}


def git(root, *args, date=None):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    if date:
        env |= {"GIT_AUTHOR_DATE": f"{date}T12:00:00+05:30", "GIT_COMMITTER_DATE": f"{date}T12:00:00+05:30"}
    return subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True, text=True).stdout.strip()


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    root = Path(d)
    git(root, "init", "-q")
    for p in ("alice", "bob"):
        (root / "players" / p).mkdir(parents=True)
        (root / "players" / p / ".gitkeep").touch()
    for sub in ("scores", "weeks", "site"):
        (root / sub).mkdir()
    (root / "rubric.json").write_text(json.dumps(RUBRIC))
    (root / "README.md").write_text(f"top\n{lb.START}\nold\n{lb.END}\nbottom\n")
    (root / "site/template.html").write_text("<script>const D = __DATA__;</script>")
    git(root, "add", ".")
    git(root, "commit", "-qm", "setup", date="2026-11-30")
    base = git(root, "rev-parse", "HEAD")
    # alice adds 12 lines on two days inside W49 (Nov 30 - Dec 6), 3 on a third (under the threshold),
    # and 12 on a day backdated out of the week; bob adds nothing
    for day, n in (("2026-12-01", 12), ("2026-12-02", 12), ("2026-12-03", 3), ("2026-11-20", 12)):
        (root / "players/alice" / f"{day}.py").write_text("x = 1\n" * n)
        git(root, "add", ".")
        git(root, "commit", "-qm", day, date=day)
    head = git(root, "rev-parse", "HEAD")

    # judge output with every kind of junk: over-max score, a self-awarded momentum, a huge penalty,
    # malformed entries, a script-breaking quote, a misspelt player
    (root / "scores/2026-W49.json").write_text(json.dumps({"players": {
        "alice": {"scores": {"a": 99, "m": 10}, "penalty": {"points": 50, "reason": "x"},
                  "experiments": [{"title": "t"}, "junk"], "topics": ["Hashing", 3],
                  "best_insight": {"text": "nice </script><script>alert(1)</script>", "where": "f:1"}},
        "bob": "not an object",
        "Alice": {"scores": {"a": 10}},
    }, "discovery": {"player": "bob", "text": "found it"}}))

    lb.stamp(root, "2026-W49", f"{base}..{head}")
    st = json.loads((root / "scores/2026-W49.json").read_text())
    assert st["graded_to"] == head
    assert st["stats"]["alice"] == {
        "commits": 4, "lines_added": 39, "lines_deleted": 0, "files": 4, "active_days": 2,
        "days": {"2026-12-01": 12, "2026-12-02": 12, "2026-12-03": 3, "2026-11-20": 12}, "languages": {"Python": 39},
    }, st["stats"]["alice"]
    assert st["stats"]["bob"]["commits"] == 0

    lb.build(root)
    out = (root / "README.md").read_text(encoding="utf-8")
    page = (root / "site/index.html").read_text(encoding="utf-8")
    assert out.startswith("top\n") and out.endswith("bottom\n") and "old" not in out and "Alice" not in out
    assert page.count("</script>") == 1, "judge text must not be able to close the data <script>"
    s = json.loads(page.removeprefix("<script>const D = ").removesuffix(";</script>"))
    w = s["weeks"][0]
    # alice: 99 clamps to 10; the judge's momentum is ignored and git's 2 in-week days give 10; penalty clamps to 20
    assert w["scores"]["alice"] == {"a": 10, "m": 10} and w["penalty"]["alice"]["points"] == 20, w
    assert lb.momentum(1, 10) == 5 and lb.momentum(0, 10) == 0 and lb.momentum(4, 10) == 10
    assert w["totals"]["alice"] == 0, "a total never goes below zero"
    assert w["experiments"]["alice"] == [{"title": "t", "path": "", "question": "", "finding": ""}]
    assert w["topics"]["alice"] == ["hashing"]
    # bob: a garbage entry scores zero, but the discovery bonus still lands and wins the week
    assert w["totals"]["bob"] == 5 and w["winner"] == "bob"
    bob, alice = s["standings"]
    assert bob["player"] == "bob" and bob["streak"] == 1 and bob["discoveries"] == 1
    assert alice["active_days"] == 2 and alice["lines"] == 39 and alice["languages"] == [["Python", 39]]
    lb.build(root)
    assert (root / "README.md").read_text(encoding="utf-8") == out, "second run must not change anything"

# ranking: x has more points (170 vs 100) but y won more weeks (2 vs 1), so y ranks first
def wk(x, y):
    return {"name": "W", "totals": {"x": x, "y": y}, "winner": "x" if x > y else "y", "scores": {"x": {"a": 0}, "y": {"a": 0}},
            "stats": {"x": {}, "y": {}}, "topics": {"x": [], "y": []}, "experiments": {"x": [], "y": []}, "bonus": {"x": 0, "y": 0}}
ranked = lb.summarize(["x", "y"], [wk(90, 10), wk(40, 45), wk(40, 45)], {"criteria": {"a": {"max": 10}}})["standings"]
assert [r["player"] for r in ranked] == ["y", "x"], ranked

print("ok")
