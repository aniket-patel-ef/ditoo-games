#!/usr/bin/env python3
"""Pick a game on the Ditoo: left/right to choose, Enter to play. Esc in a game comes back here."""
import argparse

import pygame

from blocks import blocks
from ditoo import device
from ditoo.screen import Screen
from snake import snake

GAMES = [("Snake", snake), ("Blocks", blocks)]
ARROW = (70, 70, 70)
ARROWS = [(1, 7), (0, 8), (1, 9), (14, 7), (15, 8), (14, 9)]


def menu_pixels(game):
    px = game.icon()
    for x, y in ARROWS:
        px[y][x] = ARROW
    return px


def main(argv=None):
    parser = argparse.ArgumentParser(description="Snake and falling blocks on a Divoom Ditoo")
    device.add_arguments(parser)
    args, _ = parser.parse_known_args(argv)
    screen = Screen(device.connect(args))
    choice = 0
    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    return
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    choice = (choice - 1) % len(GAMES)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    choice = (choice + 1) % len(GAMES)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if GAMES[choice][1].play(screen):
                        return
            name, game = GAMES[choice]
            screen.present(menu_pixels(game), f"Ditoo Games: {name}  (← → choose, Enter to play, Esc to quit)")
    finally:
        screen.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
