"""Game shell: pygame init, state stack, main loop."""

import os
import sys
import pygame

import settings as S
import save as save_mod
import audio
from states import MenuState, ExperimentState, LevelIntroState


class Game:
    def __init__(self, cli_seed=None, headless=False, experiment=False, csv_path=None,
                 seconds=5.0, smoke=False):
        self.cli_seed = cli_seed
        self.headless = headless
        self.experiment = experiment
        self.csv_path = csv_path or S.CSV_FILE
        self.seconds = seconds
        self.smoke = smoke
        self.run_score = 0

        pygame.init()
        pygame.display.set_caption(S.TITLE)
        self.screen = pygame.display.set_mode((S.SCREEN_W, S.SCREEN_H))
        self.clock = pygame.time.Clock()

        self.save_data = save_mod.load(S.SAVE_FILE)
        audio.set_sound_on(self.save_data["settings"].get("sound_on", True))
        audio.init_audio()

        self.state_stack = []
        if experiment:
            self.push_state(ExperimentState(self))
        else:
            self.push_state(MenuState(self))

        self.running = True
        self._elapsed = 0.0

    # ---- state stack ----
    def change_state(self, state):
        if self.state_stack:
            self.state_stack[-1] = state
        else:
            self.state_stack.append(state)

    def push_state(self, state):
        self.state_stack.append(state)

    def pop_state(self):
        if len(self.state_stack) > 1:
            self.state_stack.pop()

    def quit(self):
        self.running = False

    # ---- score / run ----
    def start_new_run(self):
        self.run_score = 0
        self.save_data["total_runs"] += 1
        self.change_state(LevelIntroState(self, 1))

    def commit_score(self, score):
        is_record = score > self.save_data["high_score"]
        if is_record:
            self.save_data["high_score"] = score
        save_mod.save(S.SAVE_FILE, self.save_data)
        return is_record

    # ---- main loop ----
    def run(self):
        while self.running:
            dt = self.clock.tick(S.FPS) / 1000.0
            self._elapsed += dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    continue
                self.state_stack[-1].handle_event(event)
            self.state_stack[-1].update(dt)
            for s in self.state_stack:
                s.draw(self.screen)
            pygame.display.flip()

            if self.headless and self._elapsed >= self.seconds:
                self.running = False
            if self.smoke and self._elapsed >= 1.0:
                self.running = False
            # experiment mode: run_all is done at construction; export CSV
            # and exit after ~1 frame (works regardless of --headless)
            if self.experiment and not getattr(self, "_csv_exported", False):
                top = self.state_stack[-1]
                if hasattr(top, "runner"):
                    top.runner.export_csv(self.csv_path)
                    self._csv_exported = True
                    self.running = False

        # designer #5: unconditional final save
        save_mod.save(S.SAVE_FILE, self.save_data)
        pygame.quit()
