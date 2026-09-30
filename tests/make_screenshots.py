"""Render 3 screenshots under SDL_VIDEODRIVER=dummy and save to ./screenshots/."""

import os, sys
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
import settings as S
from game import Game
from states import MenuState, PlayState, ExperimentState
import save as save_mod
import audio


def shot(game, state, name):
    game.state_stack.clear()
    game.state_stack.append(state)
    state.draw(game.screen)
    pygame.display.flip()
    pygame.image.save(game.screen, os.path.join("screenshots", name))
    print("wrote", name)


def main():
    pygame.init()
    pygame.display.set_caption(S.TITLE)
    screen = pygame.display.set_mode((S.SCREEN_W, S.SCREEN_H))
    game = Game.__new__(Game)
    game.cli_seed = 42
    game.headless = True
    game.experiment = False
    game.csv_path = S.CSV_FILE
    game.seconds = 5.0
    game.smoke = False
    game.screen = screen
    game.clock = pygame.time.Clock()
    game.save_data = save_mod.load(S.SAVE_FILE)
    game.state_stack = []
    game.run_score = 0
    game.running = True
    game._elapsed = 0.0
    audio.set_sound_on(True)

    # 1) menu
    shot(game, MenuState(game), "01_menu.png")

    # 2) play (L2 with chests/enemy/key)
    play = PlayState(game, 2)
    # force player near items for a richer screenshot
    play.player.cell = play.key_cell
    play.player.pixel = __import__("geom").cell_to_pixel(play.key_cell)
    shot(game, play, "02_gameplay.png")

    # 3) experiment
    exp = ExperimentState(game)
    # fast-forward playback
    exp.frame = exp.runner.max_frames()
    exp._done = True
    shot(game, exp, "03_experiment.png")

    pygame.quit()


if __name__ == "__main__":
    main()
