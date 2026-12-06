"""Self-check for leaderboard.py. Run: python scripts/test_leaderboard.py"""
import json
import tempfile
from pathlib import Path

import leaderboard as lb

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    for p in ("alice", "bob"):
        (root / "players" / p).mkdir(parents=True)
    (root / "scores").mkdir()
    (root / "rubric.json").write_text(json.dumps({"criteria": {"a": {"max": 10}, "b": {"max": 5}}}))
    (root / "README.md").write_text(f"top\n{lb.START}\nold\n{lb.END}\nbottom\n")
    (root / "site").mkdir()
    (root / "site/template.html").write_text("<script>const D = __DATA__;</script>")
    (root / "weeks").mkdir()
    (root / "weeks/2026-W01.md").write_text("# Week\nnice </script><script>alert(1)</script>", encoding="utf-8")
    # W01: alice's 99 clamps to 10 and junk counts 0 (alice 10 vs bob 7); a misspelt player is dropped
    (root / "scores/2026-W01.json").write_text(json.dumps({"players": {
        "alice": {"scores": {"a": 99, "b": "lots"}},
        "bob": {"scores": {"a": 3, "b": 4}},
        "Alice": {"scores": {"a": 10}},
    }}))
    # W02: alice missing entirely, so 0 for her
    (root / "scores/2026-W02.json").write_text(json.dumps({"players": {"bob": {"scores": {"a": 10, "b": 5}}}}))

    lb.main(root)
    out = (root / "README.md").read_text(encoding="utf-8")
    assert out.startswith("top\n") and out.endswith("bottom\n") and "old" not in out
    assert "| 🥇 | **bob** | 22 | 1 | 15 |" in out, out
    assert "| 🥈 | **alice** | 10 | 1 | 0 |" in out, out
    assert "| [2026-W01](weeks/2026-W01.md) | 10 | 7 | alice |" in out, out
    assert "Alice" not in out
    page = (root / "site/index.html").read_text(encoding="utf-8")
    assert page.count("</script>") == 1, "review text must not be able to close the data <script>"
    data = json.loads(page.removeprefix("<script>const D = ").removesuffix(";</script>"))
    assert data["standings"][0] == {"player": "bob", "total": 22, "wins": 1, "last": 15}
    assert data["weeks"][1]["scores"]["alice"] == {"a": 0, "b": 0} and "alert" in data["weeks"][0]["review"]
    lb.main(root)
    assert (root / "README.md").read_text(encoding="utf-8") == out, "second run must not change anything"

print("ok")
