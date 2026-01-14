from __future__ import annotations

import argparse
import time
from dataclasses import dataclass
from typing import List, Tuple

from graph_io import Graph, read_graph


@dataclass(frozen=True)
class ApproxColoringResult:
    k: int
    colors: List[int]
    solve_time_s: float


def welsh_powell_order(g: Graph) -> List[int]:
    adj = g.adjacency_lists()
    deg = [(len(adj[i]), i) for i in range(g.n)]
    deg.sort(reverse=True)
    return [i for _, i in deg]


def greedy_coloring_with_order(g: Graph, order: List[int]) -> Tuple[int, List[int]]:
    adj = g.adjacency_lists()
    colors = [-1] * g.n
    used = [False] * (g.n + 1)

    max_color = -1
    for v in order:
        for u in adj[v]:
            c = colors[u]
            if c >= 0:
                used[c] = True

        c = 0
        while used[c]:
            c += 1
        colors[v] = c
        if c > max_color:
            max_color = c

        for u in adj[v]:
            cu = colors[u]
            if cu >= 0:
                used[cu] = False

    return max_color + 1, colors


def approx_color(g: Graph) -> ApproxColoringResult:
    t0 = time.perf_counter()
    if g.n == 0:
        return ApproxColoringResult(k=0, colors=[], solve_time_s=0.0)

    order = welsh_powell_order(g)
    k, colors = greedy_coloring_with_order(g, order)
    t1 = time.perf_counter()
    return ApproxColoringResult(k=k, colors=colors, solve_time_s=t1 - t0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("graph_path")
    ap.add_argument("--print-time", action="store_true")
    args = ap.parse_args()

    g = read_graph(args.graph_path)
    res = approx_color(g)

    print(res.k)
    if g.n:
        print(" ".join(map(str, res.colors)))

    if args.print_time:
        import sys

        sys.stderr.write(f"time_s={res.solve_time_s:.6f}\n")


if __name__ == "__main__":
    main()
