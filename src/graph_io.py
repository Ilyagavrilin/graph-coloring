from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class Graph:
    n: int
    edges: List[Tuple[int, int]]  # undirected, stored as u < v

    def adjacency_lists(self) -> List[List[int]]:
        adj: List[List[int]] = [[] for _ in range(self.n)]
        for u, v in self.edges:
            adj[u].append(v)
            adj[v].append(u)
        for lst in adj:
            lst.sort()
        return adj


def read_graph(path: str, one_based: bool = False) -> Graph:
    with open(path, "r", encoding="utf-8") as f:
        header = f.readline().strip().split()
        if len(header) != 2:
            raise ValueError("Expected 'n m' on the first line")
        n, m = map(int, header)
        edges: List[Tuple[int, int]] = []
        seen = set()
        for i in range(m):
            line = f.readline()
            if not line:
                raise ValueError(f"Unexpected EOF while reading edge {i+1}/{m}")
            u, v = map(int, line.split())
            if one_based:
                u -= 1
                v -= 1
            if u == v:
                continue
            if not (0 <= u < n and 0 <= v < n):
                raise ValueError(f"Edge has vertex out of range: {u}, {v} for n={n}")
            a, b = (u, v) if u < v else (v, u)
            if (a, b) in seen:
                continue
            seen.add((a, b))
            edges.append((a, b))
        edges.sort()
        return Graph(n=n, edges=edges)


def write_graph(g: Graph, path: str, one_based: bool = False) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{g.n} {len(g.edges)}\n")
        for u, v in g.edges:
            if one_based:
                u += 1
                v += 1
            f.write(f"{u} {v}\n")
