"""All text/overlay rendering. English only (default font has no CJK)."""

import pygame
from settings import (SCREEN_W, SCREEN_H, HUD_H, WHITE, BLACK, GREY,
                      PLAYER_COLOR, ENEMY_COLOR, KEY_COLOR, EXIT_COLOR,
                      CHEST_COLOR, FOG_DARK, WALL_COLOR, PATH_COLOR, CELL,
                      MAZE_OFFSET_X, MAZE_OFFSET_Y, EXP_CELL, EXP_PANEL_X,
                      EXP_COLORS, ALGO_LIST, FOG_RADIUS, LEVEL_TIME_LIMIT)
from geom import cell_to_pixel, cell_center


_font_cache = {}


def _font(size):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.SysFont("arial", size)
    return _font_cache[size]


def text(surf, s, x, y, size=18, color=WHITE, center=False):
    img = _font(size).render(str(s), True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    surf.blit(img, rect)


def center_text(surf, s, size=32, y=None, color=WHITE):
    if y is None:
        y = SCREEN_H // 2
    text(surf, s, SCREEN_W // 2, y, size=size, color=color, center=True)


def draw_hud(surf, player, level, score, level_time, time_bonus_zeroed):
    pygame.draw.rect(surf, (20, 20, 30), (0, 0, SCREEN_W, HUD_H))
    text(surf, f"LV {level}", 10, 10, size=20)
    text(surf, f"HP {player.hp}", 10, 36, size=16, color=PLAYER_COLOR)
    text(surf, f"Score {score}", 90, 10, size=20)
    text(surf, f"Keys {player.keys}", 90, 36, size=16, color=KEY_COLOR)
    remain = max(0, LEVEL_TIME_LIMIT - level_time)
    text(surf, f"Time {remain:0.0f}s", 220, 10, size=20)
    # active items
    x = 330
    for kind, left in player.items.items():
        text(surf, f"{kind[:3].upper()} {left:0.0f}", x, 36, size=14, color=(180, 255, 180))
        x += 80
    if player.invincible > 0:
        text(surf, "INV", 220, 36, size=14, color=(255, 200, 200))


def draw_maze(surf, maze, fog_explored=None):
    for cy in range(maze.height):
        for cx in range(maze.width):
            px, py = cell_to_pixel((cx, cy))
            rect = pygame.Rect(px, py, CELL, CELL)
            if fog_explored is not None and (cx, cy) not in fog_explored:
                pygame.draw.rect(surf, FOG_DARK, rect)
            elif maze.is_wall(cx, cy):
                pygame.draw.rect(surf, WALL_COLOR, rect)
            else:
                pygame.draw.rect(surf, PATH_COLOR, rect)


def draw_player(surf, player):
    cx, cy = int(player.pixel[0] + CELL // 2), int(player.pixel[1] + CELL // 2)
    frozen = getattr(player, "frozen", False)
    # blink during invincibility (unless frozen -> draw solid)
    if not frozen and player.invincible > 0 and int(player.invincible * 10) % 2 == 0:
        return
    pygame.draw.circle(surf, PLAYER_COLOR, (cx, cy), CELL // 2 - 2)


def draw_enemy(surf, enemy):
    cx, cy = int(enemy.pixel[0] + CELL // 2), int(enemy.pixel[1] + CELL // 2)
    pygame.draw.circle(surf, ENEMY_COLOR, (cx, cy), CELL // 2 - 2)


def draw_items(surf, key_pos, exit_pos, chests):
    if key_pos:
        px, py = cell_center(key_pos)
        pygame.draw.circle(surf, KEY_COLOR, (px, py), CELL // 3)
    if exit_pos:
        px, py = cell_center(exit_pos)
        pygame.draw.rect(surf, EXIT_COLOR, (px - CELL // 3, py - CELL // 3, CELL * 2 // 3, CELL * 2 // 3))
    for c in chests:
        if not c.active:
            continue
        px, py = cell_center(c.cell)
        pygame.draw.rect(surf, CHEST_COLOR, (px - CELL // 3, py - CELL // 3, CELL * 2 // 3, CELL * 2 // 3))


# ---------- experiment rendering ----------

def draw_exp_maze(surf, maze, explored_cells, path, color, alpha=140):
    """Draw maze with one algo's explored cells tinted and final path."""
    base = pygame.Surface((maze.width * EXP_CELL, maze.height * EXP_CELL), pygame.SRCALPHA)
    for cy in range(maze.height):
        for cx in range(maze.width):
            rect = pygame.Rect(cx * EXP_CELL, cy * EXP_CELL, EXP_CELL, EXP_CELL)
            if maze.is_wall(cx, cy):
                base.fill(WALL_COLOR, rect)
            else:
                base.fill(PATH_COLOR, rect)
    # explored tint
    overlay = pygame.Surface((maze.width * EXP_CELL, maze.height * EXP_CELL), pygame.SRCALPHA)
    for (cx, cy) in explored_cells:
        rect = pygame.Rect(cx * EXP_CELL, cy * EXP_CELL, EXP_CELL, EXP_CELL)
        overlay.fill((*color, alpha), rect)
    base.blit(overlay, (0, 0))
    # path line
    if path and len(path) > 1:
        pts = [cell_center(c, exp=True) for c in path]
        pygame.draw.lines(base, color, False, pts, 2)
    surf.blit(base, (0, 60))


def draw_exp_clean(surf, maze, paths=None):
    """Draw maze with no explored tint; optionally overlay multiple 2px paths.

    paths: list of (color, path) tuples.
    """
    base = pygame.Surface((maze.width * EXP_CELL, maze.height * EXP_CELL), pygame.SRCALPHA)
    for cy in range(maze.height):
        for cx in range(maze.width):
            rect = pygame.Rect(cx * EXP_CELL, cy * EXP_CELL, EXP_CELL, EXP_CELL)
            if maze.is_wall(cx, cy):
                base.fill(WALL_COLOR, rect)
            else:
                base.fill(PATH_COLOR, rect)
    if paths:
        for color, path in paths:
            if path and len(path) > 1:
                pts = [cell_center(c, exp=True) for c in path]
                pygame.draw.lines(base, color, False, pts, 2)
    surf.blit(base, (0, 60))


def draw_exp_panel(surf, runner, focus_algo):
    pygame.draw.rect(surf, (20, 20, 30), (EXP_PANEL_X, 60, SCREEN_W - EXP_PANEL_X, SCREEN_H - 60))
    text(surf, "ALGORITHMS", EXP_PANEL_X + 10, 75, size=18, color=WHITE)
    y = 110
    for i, algo in enumerate(ALGO_LIST, 1):
        color = EXP_COLORS[algo]
        # focus indicator
        mark = ">" if focus_algo == algo else " "
        pygame.draw.rect(surf, color, (EXP_PANEL_X + 10, y, 14, 14))
        text(surf, f"{mark}{i}. {algo}", EXP_PANEL_X + 30, y - 2, size=14)
        r = runner.results.get(algo)
        if r:
            m = r.metrics
            text(surf, f"nodes {m['nodes_explored']}", EXP_PANEL_X + 30, y + 16, size=12, color=GREY)
            text(surf, f"len   {m['path_len']}", EXP_PANEL_X + 30, y + 30, size=12, color=GREY)
            text(surf, f"us    {m['elapsed_us']}", EXP_PANEL_X + 30, y + 44, size=12, color=GREY)
        y += 70
    text(surf, "1-5 focus | 0 all paths", EXP_PANEL_X + 10, SCREEN_H - 30, size=12, color=GREY)


def draw_menu(surf, high_score, total_runs):
    surf.fill(BLACK)
    center_text(surf, "LABYRINTH PATHFINDER", size=36, y=180)
    center_text(surf, "Escape. Collect the key. Reach the exit.", size=16, y=225, color=GREY)
    center_text(surf, f"High Score: {high_score}", size=20, y=300, color=KEY_COLOR)
    center_text(surf, f"Total Runs: {total_runs}", size=16, y=330, color=GREY)
    center_text(surf, "[Enter] Start   [E] Experiment   [Q] Quit", size=18, y=450)
    center_text(surf, "WASD/Arrows move   P pause   M sound", size=14, y=490, color=GREY)


def draw_overlay_message(surf, title, subtitle=None):
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surf.blit(overlay, (0, 0))
    center_text(surf, title, size=44, y=SCREEN_H // 2 - 20, color=WHITE)
    if subtitle:
        center_text(surf, subtitle, size=18, y=SCREEN_H // 2 + 30, color=GREY)
