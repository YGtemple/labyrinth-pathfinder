# Labyrinth Pathfinder

A two-mode pygame graduation project: a real-time maze chase game plus a
side-by-side pathfinding comparison workbench (BFS / Dijkstra / A*-Manhattan /
A*-Euclidean / Greedy Best-First).

![menu](screenshots/01_menu.png)
![gameplay](screenshots/02_gameplay.png)
![experiment](screenshots/03_experiment.png)

## Features

- Procedurally generated mazes (recursive backtracker), seeded and reproducible.
- 3 stages: 15×15 → 21×21 → 25×25, with enemies, chests, items, fog-of-war.
- Grid-cell movement with smooth pixel tween; A*-throttled enemy chase.
- Items: speed boots, invisibility, stun watch.
- Experiment mode runs all 5 pathfinding algorithms on the same maze and
  exports a CSV (`nodes_explored`, `path_length`, `elapsed_us`, `is_optimal`).
- Zero external assets: all graphics are `pygame.draw` primitives; sound is
  procedurally synthesized square waves.
- Headless-friendly: full CLI for smoke tests, automated play, and CSV export.

## Install

```bash
python3 -m pip install -r requirements.txt
# tested on Python 3.12 / pygame 2.6.1
```

## Run

```bash
python main.py                                  # normal interactive play
python main.py --seed 42                        # fixed seed (reproducible)

# Headless / CI
SDL_VIDEODRIVER=dummy python main.py --smoke
SDL_VIDEODRIVER=dummy python main.py --headless --seconds 10
SDL_VIDEODRIVER=dummy python main.py --experiment --seed 42 --csv out.csv
```

### CLI flags

| flag | type | default | meaning |
|---|---|---|---|
| `--seed` | int | none | fixed RNG seed for mazes and auto-walk |
| `--headless` | flag | off | force dummy video driver, scripted autopilot |
| `--seconds` | float | 5.0 | headless run duration |
| `--smoke` | flag | off | import all modules and run 1 s, then exit |
| `--experiment` | flag | off | one-shot: run 5 algorithms, export CSV, exit |
| `--csv` | path | `experiment_results.csv` | CSV output path for `--experiment` |

## Controls

| key | action |
|---|---|
| WASD / Arrows | move |
| Enter / Space | start |
| P / Esc | pause / resume |
| M | toggle sound |
| R | restart on game-over screen |
| E | open experiment mode from menu |
| 1–5 | in experiment: focus that algorithm (toggle) |
| 0 | in experiment: show all paths |
| Q | quit to menu |

## Project layout

```
labyrinth_pathfinder/
├── main.py            # CLI entry, env bootstrap
├── settings.py        # all tunable constants
├── geom.py            # grid<->pixel math (pure)
├── game.py            # pygame init, state stack, main loop
├── states.py          # 7 FSM states
├── maze.py            # recursive-backtracker generator + loop carving
├── algorithms.py      # BFS/Dijkstra/A*/Greedy, pure, no pygame
├── player.py          # Actor base + Player
├── enemy.py           # Enemy + static items
├── experiment.py      # ExperimentRunner (run once, slice playback)
├── hud.py             # all drawing/text
├── save.py            # JSON save/load with corruption fallback
├── audio.py           # procedural square-wave SFX
├── screenshots/        # sample PNGs
└── tests/
    ├── selfcheck.py       # offline assertions
    └── make_screenshots.py # regenerate screenshots
```

## Tests / self-check

```bash
SDL_VIDEODRIVER=dummy python -m tests.selfcheck
```

This asserts: maze determinism under a fixed seed, valid borders/endpoints,
all 5 algorithms produce connected and adjacent paths, A* explores no more
nodes than BFS on a perfect maze, greedy explores ≤ BFS, carve_loops ratio
within tolerance, and corrupted `savegame.json` falls back to defaults.

## Screenshots

See `screenshots/01_menu.png`, `02_gameplay.png`, `03_experiment.png`.
Regenerate with `python tests/make_screenshots.py`.

## Acknowledgements

> This project was built from scratch as an undergraduate graduation design. No game code was copied from any existing repository; only conceptual references were consulted.
>
> I acknowledge the following open-source projects for inspiration and educational reference:
> - **pygame** (LGPL) — the game engine used;
> - **StanislavPetrovV/DOOM-style-Game** (MIT) — for its clean module layering reference;
> - **pygame/solarwolf** (LGPL) — official pygame example demonstrating a finite state machine;
> - **ChrisKneller/pygame-pathfinder** (GPL-3.0) — I read only its README to understand the visual concept of side-by-side pathfinding comparison. I did **not** read or reuse any source file (e.g. `grid.py`, `priority_queue.py`); all pathfinding implementations in this project follow the textbook descriptions in *Introduction to Algorithms* (CLRS). This repository is **not a fork** and does not inherit GPL-3.0; its algorithms are independently reimplemented from public textbook material.
> - **pygame as a runtime dependency**: pygame (LGPL) is used as an external library invoked as a normal Python dependency, not linked into a derived work. We do not modify or distribute pygame itself; per LGPL section 4, using an unmodified LGPL library at runtime does not impose LGPL obligations on this project.
>
> All maze generation, A*, BFS, Dijkstra, and greedy-best-first code in this project is my own implementation based on standard textbook algorithms.

## Academic integrity

- All gameplay, maze generation, and pathfinding code in this repository is
  original work written for this graduation design.
- Pathfinding algorithms are implemented from textbook definitions (BFS,
  Dijkstra, A* with Manhattan/Euclidean heuristics, Greedy Best-First).
- Third-party projects were consulted only for architectural inspiration and
  visual concept; no source files were copied.
