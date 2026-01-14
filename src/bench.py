from __future__ import annotations

import argparse
import csv
import os
import time
from typing import List

from graph_io import read_graph
from solve_exact import solve_chromatic_number


def main() -> None:
    p = argparse.ArgumentParser(description="Benchmark exact solver on a set of instances.")
    p.add_argument("graphs", nargs="+", help="Graph files to solve")
    p.add_argument("--csv", required=True, help="Output CSV path")
    p.add_argument("--one-based", action="store_true")
    p.add_argument("--timeout-ms", type=int, default=None)

    args = p.parse_args()

    rows: List[dict] = []
    for path in args.graphs:
        g = read_graph(path, one_based=args.one_based)
        t0 = time.perf_counter()
        res = solve_chromatic_number(g, timeout_ms=args.timeout_ms)
        t1 = time.perf_counter()
        rows.append(
            {
                "file": os.path.basename(path),
                "n": g.n,
                "m": len(g.edges),
                "k": res.k,
                "time_total_s": t1 - t0,
                "time_solver_s": res.solve_time_s,
            }
        )

    os.makedirs(os.path.dirname(args.csv) or ".", exist_ok=True)
    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["file", "n", "m", "k", "time_total_s", "time_solver_s"])
        w.writeheader()
        for r in rows:
            w.writerow(r)


if __name__ == "__main__":
    main()
