"""Enemy: A* chase with throttle. Plus static item entities."""

from player import Actor
from algorithms import find_path
from settings import REPATH_MIN_INTERVAL, REPATH_MAX_INTERVAL


class Enemy(Actor):
    def __init__(self, cell):
        super().__init__(cell)
        self.path = []
        self.repath_timer = 1.0  # force immediate repath on first update
        self.last_player_cell = None
        self.stun_timer = 0.0

    def repath(self, player_cell, maze):
        res = find_path(maze.grid, self.cell, player_cell, algo="astar_manhattan")
        self.path = res.path[1:] if res.path else []
        self.repath_timer = 0.0
        self.last_player_cell = player_cell

    def update(self, dt, player, maze):
        self.stun_timer = max(0.0, self.stun_timer - dt)
        if self.stun_timer > 0:
            super().update(dt)
            return

        self.repath_timer += dt
        player_moved = (player.cell != self.last_player_cell)
        need_repath = (not self.path) \
            or (player_moved and self.repath_timer >= REPATH_MIN_INTERVAL) \
            or (self.repath_timer >= REPATH_MAX_INTERVAL)

        if player.has_item("invis"):
            self.path = []
            self.last_player_cell = player.cell
        elif need_repath:
            self.repath(player.cell, maze)

        if self.arrived() and self.path:
            nxt = self.path.pop(0)
            self.move_to(nxt, maze)

        super().update(dt)


class StaticItem:
    """Base for chest/key/exit/stun ring markers. Just a position."""
    def __init__(self, cell, kind):
        self.cell = cell
        self.kind = kind  # 'chest', 'key', 'exit'
        self.active = True
