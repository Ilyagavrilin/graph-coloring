from __future__ import annotations

import argparse
import sys
from typing import List, Tuple

from graph_io import read_graph


def read_solution(path: str) -> Tuple[int, List[int]]:
    with open(path, "r", encoding="utf-8") as f:
        first = f.readline()
        if not first:
            raise ValueError("Empty solution file")
        k = int(first.strip())
        rest = f.read().strip().split()
        colors = list(map(int, rest)) if rest else []
    return k, colors


def check(graph_path: str, solution_path: str, one_based: bool = False) -> None:
    g = read_graph(graph_path, one_based=one_based)
    k, colors = read_solution(solution_path)

    if g.n == 0:
        if k != 0:
            raise ValueError("For n=0 expected k=0")
        if colors:
            raise ValueError("For n=0 expected no colors")
        return

    if len(colors) != g.n:
        raise ValueError(f"Expected {g.n} colors, got {len(colors)}")
    if k <= 0:
        raise ValueError("k must be positive for n>0")

    max_c = max(colors)
    min_c = min(colors)
    if min_c < 0:
        raise ValueError("Color values must be non-negative")
    if max_c >= k:
        raise ValueError(f"Color {max_c} is outside range [0, {k-1}]")

    for u, v in g.edges:
        if colors[u] == colors[v]:
            raise ValueError(f"Edge ({u},{v}) has same color {colors[u]}")


def main() -> None:
    p = argparse.ArgumentParser(description="Check a graph coloring solution.")
    p.add_argument("graph", help="Graph file")
    p.add_argument("solution", help="Solution file (k then colors)")
    p.add_argument("--one-based", action="store_true", help="Interpret input vertices as 1-based")
    args = p.parse_args()

    try:
        check(args.graph, args.solution, one_based=args.one_based)
    except Exception as e:
        sys.stderr.write(f"WRONG: {e}\n")
        sys.exit(1)

    print("OK")


if __name__ == "__main__":
    main()
