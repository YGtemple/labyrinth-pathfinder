"""State machine: 7 states. Event routed to top of stack only."""

import random
import pygame

import settings as S
import hud
import audio
import save as save_mod
from maze import Maze
from player import Player
from enemy import Enemy, StaticItem
from experiment import ExperimentRunner


class State:
    def __init__(self, game):
        self.game = game

    def handle_event(self, e):
        pass

    def update(self, dt):
        pass

    def draw(self, surf):
        pass


class MenuState(State):
    def update(self, dt):
        pass

    def draw(self, surf):
        hud.draw_menu(surf, self.game.save_data["high_score"],
                      self.game.save_data["total_runs"])

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.game.start_new_run()
            elif e.key == pygame.K_e:
                self.game.change_state(ExperimentState(self.game))
            elif e.key == pygame.K_q:
                self.game.quit()


class LevelIntroState(State):
    def __init__(self, game, level):
        super().__init__(game)
        self.level = level
        self.timer = S.LEVEL_INTRO_TIME

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.game.change_state(PlayState(self.game, self.level))

    def draw(self, surf):
        surf.fill(S.BLACK)
        hud.center_text(surf, f"STAGE {self.level}", size=48, y=S.SCREEN_H // 2 - 20)
        cfg = S.LEVELS[self.level]
        hud.center_text(surf, f"{cfg['size']}x{cfg['size']}  enemies:{cfg['enemies']}  "
                             f"chests:{cfg['chests']}", size=16,
                        y=S.SCREEN_H // 2 + 30, color=S.GREY)


class PlayState(State):
    def __init__(self, game, level):
        super().__init__(game)
        self.level = level
        cfg = S.LEVELS[level]
        size = cfg["size"]
        # seed
        if game.cli_seed is not None:
            self.level_seed = game.cli_seed * 100 + level
        else:
            self.level_seed = random.randint(0, 2 ** 31 - 1)
        self.maze = Maze(size, size, self.level_seed)
        self.maze.generate()
        if cfg["loop_ratio"] > 0:
            self.maze.carve_loops(cfg["loop_ratio"])

        # positions
        self.player = Player((1, 1))
        exit_cell = (size - 2, size - 2)
        self.key_cell = self.maze.deepest_cell((1, 1))
        occupied = {(1, 1), exit_cell, self.key_cell}

        # enemies
        self.enemies = []
        spawns = self.maze.random_floor_cells(cfg["enemies"], far_from=(1, 1),
                                               min_dist=6, occupied=occupied)
        for c in spawns:
            self.enemies.append(Enemy(c))
            occupied.add(c)

        # chests
        self.chests = []
        chest_cells = self.maze.random_floor_cells(cfg["chests"], far_from=(1, 1),
                                                    min_dist=4, occupied=occupied)
        for c in chest_cells:
            self.chests.append(StaticItem(c, "chest"))
            occupied.add(c)

        self.exit_cell = exit_cell
        self.score = game.run_score
        self.level_time = 0.0
        self.time_bonus_zeroed = False
        self.frozen = False  # designer #3: when frozen, draw static solid frame
        self.fog_explored = set()
        self._last_fog_cell = None
        if cfg["fog"]:
            self._update_fog()
        self._auto_rng = random.Random(self.level_seed * 31 + 7)
        self._level_cfg = cfg

    def _update_fog(self):
        px, py = self.player.cell
        for dy in range(-S.FOG_RADIUS, S.FOG_RADIUS + 1):
            for dx in range(-S.FOG_RADIUS, S.FOG_RADIUS + 1):
                cx, cy = px + dx, py + dy
                if self.maze.in_bounds(cx, cy):
                    self.fog_explored.add((cx, cy))

    def update(self, dt):
        if self.frozen:
            return
        self.level_time += dt
        keys = pygame.key.get_pressed()

        if self.game.headless:
            dx, dy = self._auto_rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            self.player.queue_move(dx, dy, self.maze)
            # also advance tween
            self.player.update(dt, [False] * 512, self.maze)
        else:
            self.player.update(dt, keys, self.maze)

        for e in self.enemies:
            e.update(dt, self.player, self.maze)

        self._handle_triggers()
        self._check_capture(dt)

        if self._level_cfg["fog"] and self.player.cell != self._last_fog_cell:
            self._last_fog_cell = self.player.cell
            self._update_fog()

        if self.level_time >= S.LEVEL_TIME_LIMIT:
            self.on_player_death(reason="time_up")

    def _handle_triggers(self):
        pc = self.player.cell
        # key
        if self.key_cell and pc == self.key_cell:
            self.player.keys += 1
            self.score += S.SCORE_KEY
            self.key_cell = None
            audio.play("key")
        # chests
        for c in self.chests:
            if c.active and c.cell == pc:
                c.active = False
                self.score += S.SCORE_CHEST
                if self._level_cfg["items"]:
                    kind = self.maze.rng.choice(self._level_cfg["items"])
                    self.player.add_item(kind)
                    if kind == "stun":
                        for e in self.enemies:
                            e.stun_timer = S.ITEM_DUR["stun"]
                audio.play("pickup")
        # exit
        if pc == self.exit_cell and self.player.keys >= 1:
            self._on_exit()

    def _on_exit(self):
        time_bonus = 0 if self.time_bonus_zeroed else max(0, int(S.LEVEL_TIME_LIMIT - self.level_time)) * S.SCORE_TIME_PER_SEC
        self.score += S.SCORE_CLEAR + time_bonus
        self.game.run_score = self.score
        next_level = self.level + 1
        self.game.change_state(LevelClearState(self.game, self, next_level))

    def _check_capture(self, dt):
        if self.player.invincible > 0:
            return
        for e in self.enemies:
            if e.cell == self.player.cell:
                self.player.hit(1)
                e.stun_timer = S.ENEMY_STUN_TIME
                self.time_bonus_zeroed = True
                audio.play("hit")
                if self.player.hp <= 0:
                    self.on_player_death(reason="hp")
                break

    def on_player_death(self, reason="hp"):
        self.frozen = True
        self.game.change_state(GameOverState(self.game, self.score, reason))

    def draw(self, surf):
        surf.fill(S.BLACK)
        fog = self.fog_explored if self._level_cfg["fog"] else None
        hud.draw_maze(surf, self.maze, fog_explored=fog)
        hud.draw_items(surf, self.key_cell, self.exit_cell, self.chests)
        for e in self.enemies:
            hud.draw_enemy(surf, e)
        self.player.frozen = self.frozen
        hud.draw_player(surf, self.player)
        hud.draw_hud(surf, self.player, self.level, self.score, self.level_time,
                     self.time_bonus_zeroed)

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_ESCAPE, pygame.K_p):
                self.game.push_state(PauseState(self.game))
            elif e.key == pygame.K_m:
                on = not audio.is_sound_on()
                audio.set_sound_on(on)
                self.game.save_data["settings"]["sound_on"] = on
                save_mod.save(S.SAVE_FILE, self.game.save_data)


class PauseState(State):
    def draw(self, surf):
        # Play already drawn by run() loop; overlay on top
        hud.draw_overlay_message(surf, "PAUSED", "[P/Esc] resume   [Q] quit to menu")

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_ESCAPE, pygame.K_p):
                self.game.pop_state()
            elif e.key == pygame.K_q:
                self.game.state_stack.clear()
                self.game.push_state(MenuState(self.game))


class LevelClearState(State):
    def __init__(self, game, play_state, next_level):
        super().__init__(game)
        self.play = play_state
        self.next_level = next_level
        self.timer = 2.0

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            if self.next_level > 3:
                self.game.change_state(GameOverState(self.game, self.play.score, reason="all_clear"))
            else:
                self.game.change_state(LevelIntroState(self.game, self.next_level))

    def draw(self, surf):
        self.play.draw(surf)
        hud.draw_overlay_message(surf, "STAGE CLEAR", "Next stage soon...")


class GameOverState(State):
    def __init__(self, game, score, reason="hp"):
        super().__init__(game)
        self.score = score
        self.reason = reason
        self.new_record = self.game.commit_score(score)

    def draw(self, surf):
        surf.fill(S.BLACK)
        title = "GAME OVER" if self.reason == "hp" else ("TIME UP" if self.reason == "time_up" else "YOU WIN!")
        hud.center_text(surf, title, size=44, y=200)
        hud.center_text(surf, f"Score: {self.score}", size=28, y=280, color=S.KEY_COLOR)
        if self.new_record:
            hud.center_text(surf, "NEW RECORD!", size=20, y=330, color=S.EXIT_COLOR)
        hud.center_text(surf, "[R] Restart   [Esc] Menu", size=18, y=450, color=S.GREY)

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            # designer #7: headless does not auto-restart; R only responds to real key
            if not self.game.headless:
                if e.key == pygame.K_r:
                    self.game.start_new_run()
                elif e.key == pygame.K_ESCAPE:
                    self.game.state_stack.clear()
                    self.game.push_state(MenuState(self.game))


class ExperimentState(State):
    def __init__(self, game):
        super().__init__(game)
        # use fixed maze for experiment
        seed = game.cli_seed if game.cli_seed is not None else 0
        self.maze = Maze(21, 21, seed)
        self.maze.generate()
        self.runner = ExperimentRunner(self.maze, (1, 1), (19, 19))
        self.runner.run_all()
        self.frame = 0
        self.focus = None  # None = all paths, else algo string
        self._done = False

    def update(self, dt):
        if not self._done:
            self.frame += 1
            if self.runner.is_done(self.frame):
                self._done = True

    def draw(self, surf):
        surf.fill(S.BLACK)
        if self.focus is None:
            # default view: no explored tint; only draw 5 final paths when done
            paths = []
            if self._done:
                for algo in S.ALGO_LIST:
                    paths.append((S.EXP_COLORS[algo], self.runner.path_for(algo)))
            hud.draw_exp_clean(surf, self.maze, paths=paths)
        else:
            cells = self.runner.explored_up_to(self.focus, self.frame)
            path = self.runner.path_for(self.focus) if self._done else []
            hud.draw_exp_maze(surf, self.maze, cells, path,
                              S.EXP_COLORS[self.focus], alpha=140)
        hud.draw_exp_panel(surf, self.runner, self.focus)
        if self._done:
            hud.text(surf, "[Esc] menu", 10, S.SCREEN_H - 20, size=14, color=S.GREY)

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                self.game.state_stack.clear()
                self.game.push_state(MenuState(self.game))
            elif e.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                idx = e.key - pygame.K_1
                algo = S.ALGO_LIST[idx]
                self.focus = None if self.focus == algo else algo
            elif e.key == pygame.K_0:
                self.focus = None
