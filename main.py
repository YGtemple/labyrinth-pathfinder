#!/usr/bin/env python3
"""Labyrinth Pathfinder - entry point.

CLI:
  python main.py                          # normal launch
  python main.py --seed 42                # fixed seed
  python main.py --smoke                  # 1s smoke test
  SDL_VIDEODRIVER=dummy python main.py --headless --seconds 10
  SDL_VIDEODRIVER=dummy python main.py --experiment --seed 42 --csv out.csv
"""

import os
import sys
import argparse


def bootstrap_env(headless):
    # designer #6: only force dummy video driver when headless; audio dummy by default
    if headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--headless", action="store_true")
    p.add_argument("--seconds", type=float, default=5.0)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--experiment", action="store_true")
    p.add_argument("--csv", type=str, default="experiment_results.csv")
    args = p.parse_args()

    bootstrap_env(args.headless or args.smoke)

    from game import Game
    g = Game(cli_seed=args.seed, headless=args.headless or args.smoke,
             experiment=args.experiment, csv_path=args.csv,
             seconds=args.seconds, smoke=args.smoke)
    g.run()


if __name__ == "__main__":
    main()
