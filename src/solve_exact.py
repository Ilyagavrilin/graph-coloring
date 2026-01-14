from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

from z3 import Int, Solver, sat, set_param
# remove parallelism for now
# set_param("parallel.enable", True)
# set_param("smt.threads", 8)
from graph_io import Graph, read_graph


@dataclass(frozen=True)
class ColoringResult:
    k: int
    colors: List[int]
    solve_time_s: float


def greedy_coloring(g: Graph) -> Tuple[int, List[int]]:
    adj = g.adjacency_lists()
    order = sorted(range(g.n), key=lambda v: len(adj[v]), reverse=True)

    colors = [-1] * g.n
    for v in order:
        used = set()
        for u in adj[v]:
            c = colors[u]
            if c != -1:
                used.add(c)
        c = 0
        while c in used:
            c += 1
        colors[v] = c

    k = max(colors) + 1 if g.n else 0
    return k, colors


def solve_k_coloring(g: Graph, k: int, timeout_ms: Optional[int] = None) -> Optional[List[int]]:
    n = g.n
    col = [Int(f"c_{i}") for i in range(n)]

    s = Solver()
    if timeout_ms is not None:
        s.set("timeout", timeout_ms)

    for i in range(n):
        s.add(col[i] >= 0)
        s.add(col[i] < k)

    for u, v in g.edges:
        s.add(col[u] != col[v])

    if s.check() != sat:
        return None

    m = s.model()
    out = [m.evaluate(col[i]).as_long() for i in range(n)]
    return out


def solve_chromatic_number(g: Graph, timeout_ms: Optional[int] = None) -> ColoringResult:
    start = time.perf_counter()

    ub, greedy_colors = greedy_coloring(g)
    if ub == 0:
        return ColoringResult(k=0, colors=[], solve_time_s=0.0)

    lb = 1 if len(g.edges) == 0 else 2
    best_colors = greedy_colors
    best_k = ub

    for k in range(lb, ub + 1):
        colors = solve_k_coloring(g, k, timeout_ms=timeout_ms)
        if colors is not None:
            best_k = k
            best_colors = colors
            break

    end = time.perf_counter()
    return ColoringResult(k=best_k, colors=best_colors, solve_time_s=end - start)


def main() -> None:
    p = argparse.ArgumentParser(description="Exact chromatic number solver (Z3).")
    p.add_argument("graph", help="Path to graph file (n m; edges).")
    p.add_argument("--one-based", action="store_true", help="Interpret vertices in input as 1-based.")
    p.add_argument("--timeout-ms", type=int, default=None, help="Z3 timeout per k-coloring attempt.")
    p.add_argument("--print-time", action="store_true", help="Print solve time to stderr.")

    args = p.parse_args()
    g = read_graph(args.graph, one_based=args.one_based)
    res = solve_chromatic_number(g, timeout_ms=args.timeout_ms)

    print(res.k)
    if g.n:
        print(" ".join(map(str, res.colors)))

    if args.print_time:
        import sys

        sys.stderr.write(f"time_s={res.solve_time_s:.6f}\n")


if __name__ == "__main__":
    main()
