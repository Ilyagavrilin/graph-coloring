from __future__ import annotations

import argparse
import csv
import glob
import time
from dataclasses import dataclass
from typing import List, Optional, Tuple

from graph_io import read_graph
from solve_approx import approx_color
from solve_exact import solve_chromatic_number


@dataclass(frozen=True)
class Row:
    name: str
    n: int
    m: int
    k_opt: Optional[int]
    t_opt_s: Optional[float]
    k_apx: int
    t_apx_s: float
    ratio: Optional[float]


def run_one(path: str, exact_timeout_ms: Optional[int]) -> Row:
    g = read_graph(path)
    t0 = time.perf_counter()
    apx = approx_color(g)
    t1 = time.perf_counter()

    k_opt = None
    t_opt = None
    ratio = None

    try:
        opt = solve_chromatic_number(g, timeout_ms=exact_timeout_ms)
        k_opt = opt.k
        t_opt = opt.solve_time_s
        ratio = apx.k / k_opt if k_opt > 0 else 1.0
    except TimeoutError:
        pass

    return Row(
        name=path,
        n=g.n,
        m=len(g.edges),
        k_opt=k_opt,
        t_opt_s=t_opt,
        k_apx=apx.k,
        t_apx_s=t1 - t0,
        ratio=ratio,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("glob", help='e.g. "data/*.txt"')
    ap.add_argument("--out", default="compare.csv")
    ap.add_argument("--exact-timeout-ms", type=int, default=2000)
    args = ap.parse_args()

    paths = sorted(glob.glob(args.glob))
    rows: List[Row] = [run_one(p, args.exact_timeout_ms) for p in paths]

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "n", "m", "k_opt", "t_opt_s", "k_apx", "t_apx_s", "ratio"])
        for r in rows:
            w.writerow([r.name, r.n, r.m, r.k_opt, r.t_opt_s, r.k_apx, f"{r.t_apx_s:.6f}", r.ratio])


if __name__ == "__main__":
    main()
