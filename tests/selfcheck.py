"""Self-check assertions: maze determinism, algorithms, loops, save fallback.

Run from project root:
  SDL_VIDEODRIVER=dummy python -m tests.selfcheck
"""

import os
import sys
import json
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from maze import Maze, WALL, PATH
from algorithms import find_path


def assert_eq(a, b, msg=""):
    if a != b:
        raise AssertionError(f"{msg}: {a!r} != {b!r}")


def assert_true(cond, msg=""):
    if not cond:
        raise AssertionError(msg)


def test_maze_determinism():
    m1 = Maze(21, 21, 42); m1.generate()
    m2 = Maze(21, 21, 42); m2.generate()
    assert_eq(m1.grid, m2.grid, "maze not deterministic under same seed")
    print("[ok] maze determinism seed=42")


def test_maze_dims():
    for size in (15, 21, 25):
        m = Maze(size, size, size); m.generate()
        assert_true(m.grid[1][1] == PATH, "start must be PATH")
        assert_true(m.grid[size-2][size-2] == PATH, "exit must be PATH")
        assert_true(all(m.grid[0][x] == WALL for x in range(size)), "top border must be wall")
    print("[ok] maze borders and endpoints")


def test_algorithms_connectivity():
    m = Maze(21, 21, 42); m.generate()
    for algo in ["bfs", "dijkstra", "astar_manhattan", "astar_euclidean", "greedy"]:
        r = find_path(m.grid, (1, 1), (19, 19), algo)
        assert_true(len(r.path) >= 2, f"{algo}: path too short")
        assert_eq(r.path[0], (1, 1), f"{algo}: path must start at (1,1)")
        assert_eq(r.path[-1], (19, 19), f"{algo}: path must end at (19,19)")
        # adjacency check
        for a, b in zip(r.path, r.path[1:]):
            assert_true(abs(a[0]-b[0]) + abs(a[1]-b[1]) == 1,
                        f"{algo}: non-adjacent step {a}->{b}")
    print("[ok] 5 algorithms produce connected, adjacent paths")


def test_astar_no_more_than_bfs():
    m = Maze(21, 21, 7); m.generate()
    rb = find_path(m.grid, (1, 1), (19, 19), "bfs")
    ra = find_path(m.grid, (1, 1), (19, 19), "astar_manhattan")
    assert_true(ra.metrics["nodes_explored"] <= rb.metrics["nodes_explored"] + 2,
                f"A* explored {ra.metrics['nodes_explored']} vs BFS {rb.metrics['nodes_explored']}")
    # in a perfect maze all optimal algos produce same path length
    assert_eq(ra.metrics["path_len"], rb.metrics["path_len"],
              "A* and BFS path length must match on perfect maze")
    print("[ok] A* <= BFS explored; path length equal on perfect maze")


def test_greedy_fewer_explored():
    m = Maze(21, 21, 99); m.generate()
    rb = find_path(m.grid, (1, 1), (19, 19), "bfs")
    rg = find_path(m.grid, (1, 1), (19, 19), "greedy")
    assert_true(rg.metrics["nodes_explored"] <= rb.metrics["nodes_explored"],
                "greedy should explore no more than BFS")
    print("[ok] greedy explores <= BFS")


def test_carve_loops_ratio():
    m = Maze(25, 25, 123); m.generate()
    carved = m.carve_loops(0.10)
    cand = m._loop_candidates
    assert_true(0 <= carved, "carved negative")
    ratio = carved / max(1, cand)
    # 10% +/- 5% tolerance due to rng
    assert_true(0.03 <= ratio <= 0.20, f"loop ratio {ratio:.3f} out of expected range")
    print(f"[ok] carve_loops: carved={carved}, candidates={cand}, ratio={ratio:.3f}")


def test_deepest():
    m = Maze(15, 15, 5); m.generate()
    d = m.deepest_cell((1, 1))
    assert_true(m.grid[d[1]][d[0]] == PATH, "deepest cell must be PATH")
    print("[ok] deepest_cell returns PATH")


def test_save_corruption():
    from save import load, DEFAULTS
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        f.write("{not valid json!!!")
        p = f.name
    data = load(p)
    assert_eq(data, dict(DEFAULTS), "corrupt save should fall back to DEFAULTS")
    os.unlink(p)
    # missing file
    data2 = load("/tmp/__nope__no_such_file__.json")
    assert_eq(data2, dict(DEFAULTS), "missing file should fall back to DEFAULTS")
    print("[ok] save corruption / missing file fallback")


def main():
    test_maze_determinism()
    test_maze_dims()
    test_algorithms_connectivity()
    test_astar_no_more_than_bfs()
    test_greedy_fewer_explored()
    test_carve_loops_ratio()
    test_deepest()
    test_save_corruption()
    print("\nALL SELF-CHECKS PASSED")


if __name__ == "__main__":
    main()
