[![make.fun](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)
[![Rank](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639/piratedyan-02/makefun-chromatic-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)
[![Reward](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639/piratedyan-02/makefun-chromatic-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)

# Chromatic Blitz: Fastest Graph Coloring Solver

Entry for the make.fun bounty **"Chromatic Blitz: Fastest Graph Coloring Solver"**
($10, https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639),
by @piratedyan-02.

`main.py` (Python, standard library only) reads a batch of undirected
graphs and writes the exact chromatic number of each, one integer per
line. Input: line 1 is T, then per graph `N M` followed by M edge lines
`u v`. It also handles the graded layout: any `*.in` files in `/input/`
are solved to `/output/<id>.out`.

Method: split into connected components (answer is the max over
components); per component a greedy largest-degree-first coloring gives
an upper bound and a bitmask branch-and-bound max clique gives a lower
bound; if they differ, DSATUR branch-and-bound decides k-colorability
from the lower bound upward. Deterministic: fixed tie-breaks, no
randomness, no wall-clock budgets.

## Verification

```sh
python3 main.py < sample.txt | python3 check_sample.py
# Sample passed.
```

Cross-checked against a brute-force solver on 300 random small graphs
(0 mismatches) and a 20-graph stress batch (N 20–32) run twice with
identical output.

## Status

Entry prepared 2026-12-11. Handed-over only (graded and ranked, but
ineligible for the prize) — it still needs the user's approval, the
$1.75 USDC entry fee decision, and Phantom signing with wallet
BZqfVCmQQptUSuoCRB4dSgyiYzkkBqPvZ2HgiJWx25Cp before the deadline:
2026-12-15 06:00 UTC / 13:00 WIB.
