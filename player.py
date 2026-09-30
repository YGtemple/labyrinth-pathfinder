"""Actor base + Player. Grid-cell movement with pixel tween."""

import pygame
from settings import (MOVE_DURATION, PLAYER_MOVE_COOLDOWN, INVINCIBLE_TIME,
                      SPEED_COOLDOWN_MUL, SPEED_TWEEN_MUL, ITEM_DUR)
from geom import cell_to_pixel


class Actor:
    def __init__(self, cell):
        self.cell = cell
        ox, oy = cell_to_pixel(cell)
        self.prev_pixel = (ox, oy)
        self.target_pixel = (ox, oy)
        self.pixel = (ox, oy)
        self.move_t = 1.0
        self.move_duration = MOVE_DURATION

    def arrived(self):
        return self.move_t >= 1.0

    def queue_move(self, dx, dy, maze):
        if not self.arrived():
            return False
        nx, ny = self.cell[0] + dx, self.cell[1] + dy
        if maze.is_wall(nx, ny):
            return False
        self.prev_pixel = self.pixel
        self.cell = (nx, ny)
        ox, oy = cell_to_pixel(self.cell)
        self.target_pixel = (ox, oy)
        self.move_t = 0.0
        return True

    def move_to(self, cell, maze):
        dx = cell[0] - self.cell[0]
        dy = cell[1] - self.cell[1]
        return self.queue_move(dx, dy, maze)

    def update(self, dt):
        if self.move_t < 1.0:
            self.move_t = min(1.0, self.move_t + dt / self.move_duration)
            t = self.move_t
            self.pixel = (
                self.prev_pixel[0] + (self.target_pixel[0] - self.prev_pixel[0]) * t,
                self.prev_pixel[1] + (self.target_pixel[1] - self.prev_pixel[1]) * t,
            )


class Player(Actor):
    def __init__(self, cell):
        super().__init__(cell)
        self.hp = 3
        self.keys = 0
        self.invincible = 0.0
        self.cd = 0.0
        self.items = {}  # kind -> remaining seconds

    def has_item(self, kind):
        return self.items.get(kind, 0.0) > 0.0

    def add_item(self, kind):
        self.items[kind] = ITEM_DUR[kind]

    def hit(self, dmg=1):
        self.hp -= dmg
        self.invincible = INVINCIBLE_TIME

    def _cooldown(self):
        return PLAYER_MOVE_COOLDOWN * (SPEED_COOLDOWN_MUL if self.has_item("speed") else 1.0)

    def update(self, dt, keys, maze):
        # item timers
        for k in list(self.items.keys()):
            self.items[k] -= dt
            if self.items[k] <= 0:
                del self.items[k]
        self.invincible = max(0.0, self.invincible - dt)

        # speed tween override
        self.move_duration = MOVE_DURATION * (SPEED_TWEEN_MUL if self.has_item("speed") else 1.0)

        self.cd -= dt
        if self.cd > 0:
            super().update(dt)
            return
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = 1
        elif keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = 1
        if dx or dy:
            if self.queue_move(dx, dy, maze):
                self.cd = self._cooldown()
        super().update(dt)
