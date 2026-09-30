"""All tunable constants. Read-only at runtime."""

# Window
SCREEN_W, SCREEN_H = 640, 640
HUD_H = 60
GRID_MAX = 25
FPS = 60
TITLE = "Labyrinth Pathfinder"

# Derived cell constants (CELL derived, not hardcoded)
CELL = (SCREEN_H - HUD_H) // GRID_MAX                # = 23
MAZE_OFFSET_X = (SCREEN_W - GRID_MAX * CELL) // 2    # = 32
MAZE_OFFSET_Y = HUD_H                                # = 60

# Experiment layout: separate smaller cell for side panel
EXP_CELL = 20
EXP_MAZE_W = 440          # maze area width on screen
EXP_PANEL_X = 450         # right panel left edge
EXP_PANEL_W = SCREEN_W - EXP_PANEL_X

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (120, 120, 120)
WALL_COLOR = (40, 40, 60)
PATH_COLOR = (200, 200, 180)
PLAYER_COLOR = (80, 200, 255)
ENEMY_COLOR = (255, 80, 80)
KEY_COLOR = (255, 215, 0)
EXIT_COLOR = (100, 255, 130)
CHEST_COLOR = (180, 120, 60)
FOG_DARK = (10, 10, 20)

# Movement (seconds)
MOVE_DURATION = 0.10
PLAYER_MOVE_COOLDOWN = 0.16
INVINCIBLE_TIME = 2.0
ENEMY_STUN_TIME = 1.5

# Speed item scaling (designer adjustment #2)
SPEED_COOLDOWN_MUL = 0.5
SPEED_TWEEN_MUL = 0.7

# Enemy repath
REPATH_MIN_INTERVAL = 0.2
REPATH_MAX_INTERVAL = 0.5

# Items
ITEM_DUR = {"speed": 5.0, "invis": 5.0, "stun": 3.0}

# Fog (binary)
FOG_RADIUS = 4

# Level
LEVEL_TIME_LIMIT = 90.0
LEVELS = {
    1: {"size": 15, "enemies": 1, "chests": 0, "items": [], "fog": False, "loop_ratio": 0.0},
    2: {"size": 21, "enemies": 1, "chests": 2, "items": ["speed", "invis"], "fog": False, "loop_ratio": 0.0},
    3: {"size": 25, "enemies": 2, "chests": 3, "items": ["speed", "invis", "stun"], "fog": True, "loop_ratio": 0.10},
}

# Experiment
EXP_STEP_PER_FRAME = 5
EXP_COLORS = {
    "bfs": (100, 180, 255),
    "dijkstra": (180, 120, 255),
    "astar_manhattan": (100, 255, 180),
    "astar_euclidean": (255, 200, 100),
    "greedy": (255, 120, 120),
}
ALGO_LIST = ["bfs", "dijkstra", "astar_manhattan", "astar_euclidean", "greedy"]

# Persistence
SAVE_FILE = "savegame.json"
CSV_FILE = "experiment_results.csv"

# Level intro card
LEVEL_INTRO_TIME = 1.5

# Scoring
SCORE_CHEST = 100
SCORE_KEY = 200
SCORE_CLEAR = 500
SCORE_TIME_PER_SEC = 10
