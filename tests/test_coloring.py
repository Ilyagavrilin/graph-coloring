import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _py(*args: str) -> list[str]:
    return [sys.executable, *args]


def run_capture(*args: str, stdin: str | None = None) -> str:
    p = subprocess.run(
        _py(*args),
        input=stdin,
        text=True,
        cwd=str(ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return p.stdout


def solve_exact(instance: str) -> str:
    return run_capture("src/solve_exact.py", instance)


def solve_approx(instance: str) -> str:
    return run_capture("src/solve_approx.py", instance)


def read_graph(instance: str) -> tuple[int, list[tuple[int, int]]]:
    path = ROOT / instance
    with open(path, "r", encoding="utf-8") as f:
        first = f.readline().strip().split()
        n = int(first[0])
        m = int(first[1])
        edges: list[tuple[int, int]] = []
        for _ in range(m):
            u, v = map(int, f.readline().split())
            edges.append((u, v))
    return n, edges


def parse_solution(sol_text: str, n: int) -> tuple[int, list[int]]:
    toks = sol_text.split()
    if not toks:
        raise AssertionError("empty solution")
    k = int(toks[0])
    colors = list(map(int, toks[1:]))
    if n == 0:
        if colors:
            raise AssertionError("expected no colors for n=0")
        return k, colors
    if len(colors) != n:
        raise AssertionError(f"expected {n} colors, got {len(colors)}")
    return k, colors


def check_solution(instance: str, sol_text: str) -> None:
    n, edges = read_graph(instance)
    k, colors = parse_solution(sol_text, n)
    if n == 0:
        return
    if k < 1:
        raise AssertionError("k must be >= 1")
    for c in colors:
        if c < 0 or c >= k:
            raise AssertionError("color out of range")
    for u, v in edges:
        if colors[u] == colors[v]:
            raise AssertionError(f"edge conflict on ({u},{v})")


def parse_k(sol_text: str) -> int:
    lines = [ln.strip() for ln in sol_text.splitlines() if ln.strip()]
    if not lines:
        raise AssertionError("empty solution")
    return int(lines[0])


def test_exact_known_small():
    inst_k3 = "tests/k3.txt"
    inst_c4 = "tests/c4.txt"
    inst_c5 = "tests/c5.txt"
    inst_empty = "tests/empty5.txt"

    sol = solve_exact(inst_k3)
    check_solution(inst_k3, sol)
    assert parse_k(sol) == 3

    sol = solve_exact(inst_c4)
    check_solution(inst_c4, sol)
    assert parse_k(sol) == 2

    sol = solve_exact(inst_c5)
    check_solution(inst_c5, sol)
    assert parse_k(sol) == 3

    sol = solve_exact(inst_empty)
    check_solution(inst_empty, sol)
    assert parse_k(sol) == 1


def test_approx_outputs_valid_coloring():
    for inst in ["tests/k3.txt", "tests/c4.txt", "tests/c5.txt", "tests/empty5.txt"]:
        sol = solve_approx(inst)
        check_solution(inst, sol)
        assert parse_k(sol) >= 1


def test_approx_on_k3_is_optimal():
    sol = solve_approx("tests/k3.txt")
    assert parse_k(sol) == 3
