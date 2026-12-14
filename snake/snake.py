"""Snake on the Ditoo's 16x16 display."""
import argparse
import math
import random
import time

import pygame

from ditoo import device
from ditoo.screen import SIZE, Screen, art, blank, number_pixels

COUNTDOWN = 3

BODY = (0, 150, 40)
HEAD = (120, 255, 120)
FOOD = (255, 30, 30)
DEAD = (200, 0, 0)
SCORE = (255, 170, 0)

KEYS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


class Snake:
    def __init__(self):
        mid = SIZE // 2
        self.snake = [(mid, mid), (mid - 1, mid), (mid - 2, mid)]
        self.direction = (1, 0)
        self.turns = []
        self.score = 0
        self.dead = False
        self.won = False
        self.food = self.place_food()
        self.starts_at = time.monotonic() + COUNTDOWN

    @property
    def speed(self):
        return min(6 + self.score * 0.25, 14)

    def place_food(self):
        free = [(x, y) for x in range(SIZE) for y in range(SIZE) if (x, y) not in self.snake]
        if not free:
            self.won = True
            return None
        return random.choice(free)

    def steer(self, d):
        last = self.turns[-1] if self.turns else self.direction
        if d != last and d != (-last[0], -last[1]) and len(self.turns) < 2:
            self.turns.append(d)

    def step(self):
        if self.turns:
            self.direction = self.turns.pop(0)
        hx, hy = self.snake[0]
        head = (hx + self.direction[0], hy + self.direction[1])
        grow = head == self.food
        body = self.snake if grow else self.snake[:-1]
        if not (0 <= head[0] < SIZE and 0 <= head[1] < SIZE) or head in body:
            self.dead = True
            return
        self.snake = [head] + body
        if grow:
            self.score += 1
            self.food = self.place_food()

    def pixels(self, flash=False):
        px = blank()
        if self.food:
            px[self.food[1]][self.food[0]] = FOOD
        for i, (x, y) in enumerate(self.snake):
            px[y][x] = DEAD if flash else (HEAD if i == 0 else BODY)
        return px


ICON = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "..........BH.F..",
    "..........B.....",
    "...BBBBB..B.....",
    "...B...B..B.....",
    "...B...BBBB.....",
    "...B............",
    "...B............",
    "................",
    "................",
    "................",
    "................",
]


def icon():
    return art(ICON, {"B": BODY, "H": HEAD, "F": FOOD})


def play(screen):
    """Play until Esc/Q (returns False) or the window is closed (returns True)."""
    game = Snake()
    paused = False
    next_step = game.starts_at
    over_at = None
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                return False
            if game.dead or game.won:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    game, over_at, paused = Snake(), None, False
                    next_step = game.starts_at
            elif event.key == pygame.K_p:
                paused = not paused
            elif event.key in KEYS:
                game.steer(KEYS[event.key])

        now = time.monotonic()
        if now < game.starts_at:
            px, caption = number_pixels(math.ceil(game.starts_at - now), HEAD), "Snake - get ready"
        else:
            if not (paused or game.dead or game.won) and now >= next_step:
                game.step()
                next_step = now + 1 / game.speed
            if game.dead or game.won:
                over_at = over_at or now
                elapsed = now - over_at
                px = game.pixels(flash=int(elapsed * 5) % 2 == 0) if elapsed < 1.2 else number_pixels(game.score, SCORE)
                state = "you win!" if game.won else "game over"
                caption = f"Snake - {state}, score {game.score} - Space to restart"
            else:
                px = game.pixels()
                caption = f"Snake - score {game.score}" + (" - paused (P)" if paused else "")
        screen.present(px, caption)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Snake on a Divoom Ditoo")
    device.add_arguments(parser)
    screen = Screen(device.connect(parser.parse_args(argv)))
    try:
        play(screen)
    finally:
        screen.close()
