"""ExperimentRunner: run all 5 pathfinding algorithms once, collect metrics, slice playback."""

import csv
import time
from algorithms import find_path
from settings import ALGO_LIST, EXP_STEP_PER_FRAME


class ExperimentRunner:
    def __init__(self, maze, start, goal):
        self.maze = maze
        self.start = start
        self.goal = goal
        self.results = {}

    def run_all(self):
        for algo in ALGO_LIST:
            t0 = time.perf_counter_ns()
            res = find_path(self.maze.grid, self.start, self.goal, algo=algo)
            t1 = time.perf_counter_ns()
            res.metrics["elapsed_us"] = (t1 - t0) // 1000
            self.results[algo] = res

    def explored_up_to(self, algo, frame_idx):
        n = frame_idx * EXP_STEP_PER_FRAME
        return self.results[algo].explored[:n]

    def path_for(self, algo):
        return self.results[algo].path

    def is_done(self, frame_idx):
        return all(
            frame_idx * EXP_STEP_PER_FRAME >= len(r.explored)
            for r in self.results.values()
        )

    def max_frames(self):
        return max(len(r.explored) for r in self.results.values()) // EXP_STEP_PER_FRAME + 1

    def export_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["algo", "maze_width", "maze_height", "seed",
                        "start_x", "start_y", "goal_x", "goal_y",
                        "nodes_explored", "path_length", "elapsed_us", "is_optimal"])
            for algo in ALGO_LIST:
                r = self.results[algo]
                m = r.metrics
                w.writerow([algo, self.maze.width, self.maze.height, self.maze.seed,
                            self.start[0], self.start[1], self.goal[0], self.goal[1],
                            m["nodes_explored"], m["path_len"], m["elapsed_us"],
                            1 if m["optimal"] else 0])
