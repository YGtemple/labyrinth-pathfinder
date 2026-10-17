<div align="right">

**[English](README.md)** · [简体中文](README.zh-CN.md)

</div>

# labyrinth-pathfinder

A maze game with five pathfinding algorithms, plus a benchmark that measures them against each other.

<sub>Python · Pygame</sub>

---

## What this is

A playable maze, and next to it the algorithms that solve the same maze — so the difference between them stops being abstraction and becomes something you can watch.

Five algorithms are implemented:

| Algorithm | Character |
|---|---|
| BFS | shortest path guaranteed, explores evenly in every direction |
| DFS | dives deep, finds something fast, rarely the shortest |
| Dijkstra | shortest path, handles weighted cells |
| A\* | shortest path, guided toward the goal by a heuristic |
| Greedy best-first | fast, no guarantee of shortest |

## Why the numbers are in the repo

`benchmark_results.csv` holds measured results, not estimates. The point is that the complexity difference people quote from textbooks has a shape you can actually see:

- BFS and DFS touch a similar number of cells, but arrive at very different path lengths
- A\* reaches the goal having expanded fewer cells than Dijkstra on the same map
- Greedy is fastest and sometimes wrong

Running the benchmark yourself overwrites the file — every number was produced by this code, on this machine.

## Layout

```
algorithms.py         the five search implementations
maze.py               maze generation and cell topology
geom.py               coordinate helpers
player.py             player movement
enemy.py              patrol behaviour
hud.py                on-screen display
states.py             menu / play / pause / result states
game.py               main loop wiring
save.py               save and load
settings.py           constants
experiment.py         benchmark harness
benchmark_results.csv measured output
tests/
screenshots/
```

## Running it

```bash
pip install pygame
python main.py
```

Re-run the benchmark:

```bash
python experiment.py
```

## Notes

The game loop and the benchmark share `algorithms.py`, so what the benchmark measures is exactly what the player experiences — not a stripped-down copy written for a paper.

## License

MIT — see [LICENSE](LICENSE).
