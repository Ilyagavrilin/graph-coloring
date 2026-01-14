# Part 1 — Exact graph coloring (chromatic number) via Z3

This repository contains an **exact (optimal)** solver for the chromatic number problem (minimum number of colors in a proper vertex coloring) implemented using the Z3 SMT solver.

## Graph format

Undirected simple graph in a text file:

```
n m
u1 v1
u2 v2
...
um vm
```

Vertices are `0..n-1` by default. Use `--one-based` if your instance uses `1..n`.

## Solution format

```
k
c0 c1 ... c{n-1}
```

Colors are integers in `[0, k-1]`.

## Quick instructions

```bash
nix develop

# generate a random graph
python src/gen_instances.py gnp 30 0.2 /tmp/g.txt --seed 1

# solve exactly
python src/solve_exact.py /tmp/g.txt --print-time

# check a saved solution
python src/solve_exact.py /tmp/g.txt > /tmp/sol.txt
python src/check_solution.py /tmp/g.txt /tmp/sol.txt
```

## Tests

Testing implemented with pytwest:

```bash
pytest
```

## Instances

The `instances/` folder contains a mix of small and medium graphs (random `G(n,p)`, cliques, bipartite graphs, cycles). 

Generate more instances:

```bash
python src/gen_instances.py gnp 120 0.25 instances/gnp_120_025_s0.txt --seed 0
```

## Benchmark

```bash
python src/bench.py instances/*.txt --csv results/bench.csv
```
