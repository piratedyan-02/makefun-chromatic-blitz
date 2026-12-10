#!/usr/bin/env python3
"""Exact chromatic-number batch solver for make.fun bounty
"Chromatic Blitz: Fastest Graph Coloring Solver"
(u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639, $10,
closes 2026-12-15 06:00 UTC / 13:00 WIB), by @piratedyan-02.

Reads a batch from stdin: first integer T, then per graph a line with
N and M, then M lines of edges `u v`. Writes one line per graph: the
exact chromatic number (minimum colors so no edge joins two vertices
of the same color). Pure Python standard library, no network.

If /input/ holds *.in files, each is solved to /output/<id>.out
instead (the graded harness layout); otherwise stdin is solved to
stdout.

Method (per graph):
  * split into connected components; the answer is the max over
    components (isolated vertices need 1 color);
  * per component: greedy largest-degree-first coloring gives an upper
    bound; a bitmask branch-and-bound max clique gives a lower bound;
  * if the bounds meet, that is the answer; otherwise decide
    k-colorability for k from the lower bound upward with a DSATUR
    search (most-saturated uncolored vertex first, forward checking
    that every uncolored vertex keeps an available color).
All choices are deterministic: fixed tie-breaks, no randomness, no
wall-clock budgets.
"""

import os
import sys

sys.setrecursionlimit(10000)


def popcount(x):
    return bin(x).count("1")


def greedy_upper_bound(adj, verts):
    """Largest-degree-first greedy coloring; returns number of colors."""
    order = sorted(verts, key=lambda v: (-popcount(adj[v]), v))
    color = {}
    used = 0
    for v in order:
        taken = 0
        nbrs = adj[v]
        for u in verts:
            if (nbrs >> u) & 1 and u in color:
                taken |= 1 << color[u]
        c = 0
        while (taken >> c) & 1:
            c += 1
        color[v] = c
        if c + 1 > used:
            used = c + 1
    return used


def max_clique_size(adj, verts):
    """Bitmask branch-and-bound maximum clique (Tomita MCQ style).

    `adj` is the global adjacency list; `verts` is the component's
    vertex list. Returns the size of a largest clique.
    """
    index = {v: i for i, v in enumerate(verts)}
    n = len(verts)
    mask = [0] * n
    for i, v in enumerate(verts):
        m = 0
        for j, u in enumerate(verts):
            if i != j and (adj[v] >> u) & 1:
                m |= 1 << j
        mask[i] = m
    # Greedy coloring bound order: color the candidate set, then expand
    # from the highest color class downward.
    best = [1]

    def color_sort(cands):
        """Return (order, bounds): vertices ordered by greedy color
        number, bounds[i] = color number of order[i]."""
        order = []
        bounds = []
        remaining = list(cands)
        color_no = 0
        while remaining:
            color_no += 1
            this_color = []
            rest = []
            for v in remaining:
                conflict = False
                for u in this_color:
                    if (mask[v] >> u) & 1:
                        conflict = True
                        break
                if conflict:
                    rest.append(v)
                else:
                    this_color.append(v)
            for v in this_color:
                order.append(v)
                bounds.append(color_no)
            remaining = rest
        return order, bounds

    def expand(cands, size):
        order, bounds = color_sort(cands)
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best[0]:
                return
            v = order[i]
            new_cands = [u for u in order[:i] if (mask[v] >> u) & 1]
            if new_cands:
                expand(new_cands, size + 1)
            elif size + 1 > best[0]:
                best[0] = size + 1

    expand(list(range(n)), 0)
    return best[0]


def k_colorable(adj, verts, k):
    """DSATUR decision: can `verts` be colored with k colors?"""
    n = len(verts)
    index = {v: i for i, v in enumerate(verts)}
    nbr = []
    for v in verts:
        m = 0
        for u in verts:
            if u != v and (adj[v] >> u) & 1:
                m |= 1 << index[u]
        nbr.append(m)
    degree = [popcount(m) for m in nbr]
    color = [-1] * n
    color_mask = [0] * k  # color_mask[c] = bitmask of vertices with color c
    uncolored = (1 << n) - 1

    def search(uncolored, colored_count):
        if uncolored == 0:
            return True
        # Pick the uncolored vertex with the most distinctly colored
        # neighbours (saturation); ties: highest degree, lowest index.
        best_v = -1
        best_sat = -1
        best_deg = -1
        m = uncolored
        while m:
            bit = m & -m
            v = bit.bit_length() - 1
            m ^= bit
            sat = 0
            for c in range(k):
                if nbr[v] & color_mask[c]:
                    sat += 1
            if sat > best_sat or (sat == best_sat and degree[v] > best_deg):
                best_v, best_sat, best_deg = v, sat, degree[v]
        v = best_v
        forbidden = 0
        for c in range(k):
            if nbr[v] & color_mask[c]:
                forbidden |= 1 << c
        for c in range(k):
            if (forbidden >> c) & 1:
                continue
            color_mask[c] |= 1 << v
            color[v] = c
            ok = True
            # Forward check: every uncolored vertex must keep at
            # least one available color.
            rest = uncolored ^ (1 << v)
            mm = rest
            while mm and ok:
                bit = mm & -mm
                u = bit.bit_length() - 1
                mm ^= bit
                avail = False
                for cc in range(k):
                    if not (nbr[u] & color_mask[cc]):
                        avail = True
                        break
                if not avail:
                    ok = False
            if ok and search(rest, colored_count + 1):
                return True
            color_mask[c] ^= 1 << v
            color[v] = -1
        return False

    return search(uncolored, 0)


def chromatic_number(n, edges):
    """Exact chromatic number of a graph with n vertices, edge list."""
    if n == 0:
        return 0
    if not edges:
        return 1
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    # Connected components.
    seen = [False] * n
    answer = 1
    for start in range(n):
        if seen[start]:
            continue
        stack = [start]
        seen[start] = True
        comp = []
        while stack:
            v = stack.pop()
            comp.append(v)
            m = adj[v]
            while m:
                bit = m & -m
                u = bit.bit_length() - 1
                m ^= bit
                if not seen[u]:
                    seen[u] = True
                    stack.append(u)
        comp.sort()
        if len(comp) == 1:
            continue
        sub = {v: adj[v] for v in comp}
        ub = greedy_upper_bound(sub, comp)
        lb = max_clique_size(sub, comp)
        if lb < ub:
            k = lb
            while k < ub and not k_colorable(sub, comp, k):
                k += 1
            ans = k
        else:
            ans = ub
        if ans > answer:
            answer = ans
    return answer


def solve_text(text):
    tokens = list(map(int, text.split()))
    if not tokens:
        return ""
    t = tokens[0]
    pos = 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(tokens):
            break
        n, m = tokens[pos], tokens[pos + 1]
        pos += 2
        edges = []
        for _ in range(m):
            if pos + 1 >= len(tokens):
                break
            edges.append((tokens[pos], tokens[pos + 1]))
            pos += 2
        out.append(str(chromatic_number(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if names:
            os.makedirs(out_dir, exist_ok=True)
            for name in names:
                with open(os.path.join(in_dir, name)) as f:
                    text = f.read()
                result = solve_text(text)
                stem = name[:-3]
                with open(os.path.join(out_dir, stem + ".out"), "w") as f:
                    f.write(result)
            return
    sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
