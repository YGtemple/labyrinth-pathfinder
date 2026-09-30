"""Maze generation: recursive backtracker + loop carving. Pure Python, no pygame."""

import random
from collections import deque

WALL = 0
PATH = 1


class Maze:
    def __init__(self, width, height, seed):
        assert width % 2 == 1 and height % 2 == 1, "maze dims must be odd"
        self.width = width
        self.height = height
        self.seed = seed
        self.rng = random.Random(seed)
        self.grid = [[WALL] * width for _ in range(height)]

    # ---------- generation ----------
    def generate(self):
        grid = self.grid
        rng = self.rng
        stack = [(1, 1)]
        grid[1][1] = PATH
        while stack:
            x, y = stack[-1]
            candidates = []
            for dx, dy in [(2, 0), (-2, 0), (0, 2), (0, -2)]:
                nx, ny = x + dx, y + dy
                if 0 < nx < self.width - 1 and 0 < ny < self.height - 1 and grid[ny][nx] == WALL:
                    candidates.append((nx, ny, dx, dy))
            if candidates:
                nx, ny, dx, dy = rng.choice(candidates)
                grid[y + dy // 2][x + dx // 2] = PATH
                grid[ny][nx] = PATH
                stack.append((nx, ny))
            else:
                stack.pop()
        return self

    def carve_loops(self, ratio):
        """Carve `ratio` fraction of eligible interior walls (designer #8).

        A wall is eligible if it separates two PATH cells on opposite sides
        (pure horizontal OR pure vertical, not both).
        Returns number carved.
        """
        candidates = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] != WALL:
                    continue
                horiz = (self.grid[y][x - 1] == PATH and self.grid[y][x + 1] == PATH)
                vert = (self.grid[y - 1][x] == PATH and self.grid[y + 1][x] == PATH)
                if horiz != vert:  # exactly one direction
                    candidates.append((x, y))
        carved = 0
        for (x, y) in candidates:
            if self.rng.random() < ratio:
                self.grid[y][x] = PATH
                carved += 1
        self._loop_carved = carved
        self._loop_candidates = len(candidates)
        return carved

    # ---------- queries ----------
    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_wall(self, x, y):
        if not self.in_bounds(x, y):
            return True
        return self.grid[y][x] == WALL

    def neighbors(self, x, y):
        out = []
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = x + dx, y + dy
            if not self.is_wall(nx, ny):
                out.append((nx, ny))
        return out

    def deepest_cell(self, start):
        """BFS from start, return the PATH cell with max BFS distance."""
        visited = {start}
        q = deque([(start, 0)])
        far, far_d = start, 0
        while q:
            (x, y), d = q.popleft()
            if d > far_d:
                far, far_d = (x, y), d
            for nb in self.neighbors(x, y):
                if nb not in visited:
                    visited.add(nb)
                    q.append((nb, d + 1))
        return far

    def random_floor_cells(self, n, far_from=None, min_dist=0, occupied=frozenset()):
        """Pick n random PATH cells, avoiding occupied and optionally far from a start."""
        cells = []
        for y in range(1, self.height - 1):
            for x in range(1, self.width - 1):
                if self.grid[y][x] == WALL:
                    continue
                if (x, y) in occupied:
                    continue
                if far_from is not None:
                    d = abs(x - far_from[0]) + abs(y - far_from[1])
                    if d < min_dist:
                        continue
                cells.append((x, y))
        self.rng.shuffle(cells)
        return cells[:n]
