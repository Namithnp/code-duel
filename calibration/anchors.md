# Calibration anchors

These five example experiments have **locked scores**. They're the judge's fixed scale: every week's work is scored against them, never against the judge's own earlier weeks, so the scale doesn't drift.

Don't edit this file casually. If you both agree the scale is wrong, change it in one commit and note the date. Scores before that date stay as they were.

Scores are curiosity /15 · dissection /25 · insight /25 · play /15 · craft /10. Momentum is computed from git and isn't anchored.

---

## A1. The textbook build: 21 / 90

`bst.py`: a binary search tree with insert, delete, search and in-order traversal, full type hints, and 12 unit tests. Docstrings say things like `"""Insert a node into the tree."""`. No NOTES.

| curiosity | dissection | insight | play | craft |
|---|---|---|---|---|
| 3 | 4 | 2 | 2 | 10 |

Why: it's correct and tidy, but it's an exercise with no question behind it. Nothing was measured or broken, and the comments restate the code. Polish only earns craft.

---

## A2. Notebook theatre: 25 / 90

`NOTES.md` says: "Dict lookup is 3.2x faster than list search at n=1000; past n=50,000 the gap explodes to 400x because of cache misses." The code (`compare.py`) builds a dict and a list and searches each once, but it never times anything or prints a number.

| curiosity | dissection | insight | play | craft |
|---|---|---|---|---|
| 8 | 6 | 5 | 3 | 3 |

Why: the question is decent, but the numbers come from nowhere. Under the evidence rule, the unbacked claims earn nothing. The cache-miss explanation is asserted, not shown.

---

## A3. Solid probe: 63 / 90

`float_sum.py` (45 lines) adds `0.1` ten million times three ways (naive loop, `math.fsum`, hand-written Kahan summation) and prints the error of each next to the exact answer. A comment reads: `# expected naive to be off in the 6th decimal; it's off in the 4th. Error grows ~linearly with n, see table at the bottom`. NOTES records the wrong guess and why Kahan's compensation term fixes it.

| curiosity | dissection | insight | play | craft |
|---|---|---|---|---|
| 11 | 18 | 19 | 6 | 9 |

Why: a real question and real measurements, and a wrong guess honestly kept and explained. It isn't top band, because the question is well-trodden and the probe stopped once the first answer came back.

---

## A4. Deep dissection: 79 / 90

`nfa_regex/`: a 120-line regex engine using Thompson's construction. It's fed the pattern `(a+)+$` against `"a"*30 + "b"`, which makes Python's `re` hang, and both are timed for n = 10..30, with the timings printed and plotted. Comments explain why the NFA stays linear: `# the set of live states never exceeds len(pattern), that's the whole trick`. NOTES has the first, wrong theory (memoisation), the moment it broke, and a follow-up question about lookahead.

| curiosity | dissection | insight | play | craft |
|---|---|---|---|---|
| 14 | 23 | 22 | 12 | 8 |

Why: it rebuilt something to understand it, broke the real thing on purpose, and measured both. The writing would teach the other player something. A surprise led to a second question.

---

## A5. The playful toy: 47 / 90

`life_emoji.py`: Conway's Game of Life drawn in the terminal with emoji. A glider gun is then abused as a clock: each glider that reaches the edge increments a counter. The comments are light (`# 30 gens per glider, found by trial`) and there's no NOTES.

| curiosity | dissection | insight | play | craft |
|---|---|---|---|---|
| 9 | 9 | 7 | 14 | 8 |

Why: genuinely playful and original, and the clock hack is a nice twist. But there's little dissection beyond trial and error, and almost nothing written down. Fun alone doesn't win weeks.
