from __future__ import annotations

import argparse
import random
from typing import List, Tuple

from graph_io import Graph, write_graph


def erdos_renyi(n: int, p: float, seed: int) -> Graph:
    rng = random.Random(seed)
    edges: List[Tuple[int, int]] = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                edges.append((u, v))
    return Graph(n=n, edges=edges)


def clique(n: int) -> Graph:
    edges = [(u, v) for u in range(n) for v in range(u + 1, n)]
    return Graph(n=n, edges=edges)


def cycle(n: int) -> Graph:
    edges: List[Tuple[int, int]] = []
    if n <= 1:
        return Graph(n=n, edges=[])
    for i in range(n):
        u, v = i, (i + 1) % n
        a, b = (u, v) if u < v else (v, u)
        edges.append((a, b))
    edges = sorted(set(edges))
    return Graph(n=n, edges=edges)


def complete_bipartite(a: int, b: int) -> Graph:
    n = a + b
    edges = [(u, a + v) for u in range(a) for v in range(b)]
    edges = [(min(u, v), max(u, v)) for u, v in edges]
    edges.sort()
    return Graph(n=n, edges=edges)


def main() -> None:
    p = argparse.ArgumentParser(description="Generate graph instances for coloring.")
    sub = p.add_subparsers(dest="kind", required=True)

    sp = sub.add_parser("gnp", help="Erdos-Renyi G(n,p)")
    sp.add_argument("n", type=int)
    sp.add_argument("p", type=float)
    sp.add_argument("out", help="Output path")
    sp.add_argument("--seed", type=int, default=0)

    sp = sub.add_parser("clique", help="Complete graph K_n")
    sp.add_argument("n", type=int)
    sp.add_argument("out")

    sp = sub.add_parser("cycle", help="Cycle C_n")
    sp.add_argument("n", type=int)
    sp.add_argument("out")

    sp = sub.add_parser("kbip", help="Complete bipartite K_{a,b}")
    sp.add_argument("a", type=int)
    sp.add_argument("b", type=int)
    sp.add_argument("out")

    p.add_argument("--one-based", action="store_true", help="Write vertices as 1-based")

    args = p.parse_args()

    if args.kind == "gnp":
        g = erdos_renyi(args.n, args.p, args.seed)
        out = args.out
    elif args.kind == "clique":
        g = clique(args.n)
        out = args.out
    elif args.kind == "cycle":
        g = cycle(args.n)
        out = args.out
    elif args.kind == "kbip":
        g = complete_bipartite(args.a, args.b)
        out = args.out
    else:
        raise AssertionError("unknown kind")

    write_graph(g, out, one_based=args.one_based)


if __name__ == "__main__":
    main()
