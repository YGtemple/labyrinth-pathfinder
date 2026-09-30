"""Pathfinding algorithms: BFS, Dijkstra, A* (2 heuristics), Greedy.

Pure Python, no pygame. Grid is a 2D list of int (WALL=0, PATH=1).
All functions return PathResult(path, explored, metrics).
"""

import heapq
import math
from collections import deque
from dataclasses import dataclass, field

WALL = 0


@dataclass
class PathResult:
    path: list = field(default_factory=list)
    explored: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _neighbors(grid, cur):
    h, w = len(grid), len(grid[0])
    x, y = cur
    out = []
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < w and 0 <= ny < h and grid[ny][nx] != WALL:
            out.append((nx, ny))
    return out


def _reconstruct(came_from, start, goal):
    if goal not in came_from:
        return []
    path = [goal]
    cur = goal
    while cur != start:
        cur = came_from[cur]
        path.append(cur)
    path.reverse()
    return path


def _bfs(grid, start, goal):
    frontier = deque([start])
    came_from = {start: None}
    explored = []
    while frontier:
        cur = frontier.popleft()
        explored.append(cur)
        if cur == goal:
            break
        for nb in _neighbors(grid, cur):
            if nb not in came_from:
                came_from[nb] = cur
                frontier.append(nb)
    return _reconstruct(came_from, start, goal), explored, True


def _dijkstra(grid, start, goal):
    pq = [(0, start)]
    g = {start: 0}
    came_from = {start: None}
    explored = []
    closed = set()
    INF = 1 << 30
    while pq:
        cost, cur = heapq.heappop(pq)
        if cur in closed:
            continue
        closed.add(cur)
        explored.append(cur)
        if cur == goal:
            break
        for nb in _neighbors(grid, cur):
            ng = cost + 1
            if ng < g.get(nb, INF):
                g[nb] = ng
                came_from[nb] = cur
                heapq.heappush(pq, (ng, nb))
    return _reconstruct(came_from, start, goal), explored, True


def _astar(grid, start, goal, h):
    pq = [(h(start, goal), 0, start)]
    g = {start: 0}
    came_from = {start: None}
    explored = []
    closed = set()
    INF = 1 << 30
    while pq:
        f, cost, cur = heapq.heappop(pq)
        if cur in closed:
            continue
        closed.add(cur)
        explored.append(cur)
        if cur == goal:
            break
        for nb in _neighbors(grid, cur):
            ng = cost + 1
            if ng < g.get(nb, INF):
                g[nb] = ng
                came_from[nb] = cur
                heapq.heappush(pq, (ng + h(nb, goal), ng, nb))
    return _reconstruct(came_from, start, goal), explored, True


def _greedy(grid, start, goal, h):
    pq = [(h(start, goal), start)]
    came_from = {start: None}
    explored = []
    closed = set()
    while pq:
        _, cur = heapq.heappop(pq)
        if cur in closed:
            continue
        closed.add(cur)
        explored.append(cur)
        if cur == goal:
            break
        for nb in _neighbors(grid, cur):
            if nb not in closed:
                came_from[nb] = cur
                heapq.heappush(pq, (h(nb, goal), nb))
    return _reconstruct(came_from, start, goal), explored, False


def find_path(grid, start, goal, algo):
    if algo == "bfs":
        path, explored, opt = _bfs(grid, start, goal)
    elif algo == "dijkstra":
        path, explored, opt = _dijkstra(grid, start, goal)
    elif algo == "astar_manhattan":
        path, explored, opt = _astar(grid, start, goal, manhattan)
    elif algo == "astar_euclidean":
        path, explored, opt = _astar(grid, start, goal, euclidean)
    elif algo == "greedy":
        path, explored, opt = _greedy(grid, start, goal, manhattan)
    else:
        raise ValueError(f"unknown algo: {algo}")
    metrics = {
        "nodes_explored": len(explored),
        "path_len": max(0, len(path) - 1),
        "optimal": opt,
    }
    return PathResult(path=path, explored=explored, metrics=metrics)
