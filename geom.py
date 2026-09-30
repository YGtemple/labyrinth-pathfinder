"""Pure arithmetic grid<->pixel conversion. No pygame imports."""

from settings import CELL, MAZE_OFFSET_X, MAZE_OFFSET_Y, EXP_CELL, EXP_MAZE_W


def cell_to_pixel(cell, exp=False):
    """Grid (cx,cy) -> top-left pixel of that cell's rect."""
    cx, cy = cell
    if exp:
        return (cx * EXP_CELL, 60 + cy * EXP_CELL)
    return (MAZE_OFFSET_X + cx * CELL, MAZE_OFFSET_Y + cy * CELL)


def cell_center(cell, exp=False):
    px, py = cell_to_pixel(cell, exp=exp)
    if exp:
        return (px + EXP_CELL // 2, py + EXP_CELL // 2)
    return (px + CELL // 2, py + CELL // 2)


def maze_offset(exp=False):
    if exp:
        return (0, 60)
    return (MAZE_OFFSET_X, MAZE_OFFSET_Y)
