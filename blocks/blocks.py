"""Falling blocks on the Ditoo's 16x16 display: a 10x16 well, the next piece and a level bar on the right."""
import argparse
import math
import random
import time

import pygame

from ditoo import device
from ditoo.screen import SIZE, Screen, art, blank, number_pixels

WIDTH, HEIGHT = 10, SIZE
COUNTDOWN = 3
CLEAR_FLASH = 0.3
POINTS = [0, 10, 30, 50, 80]
KICKS = [(0, 0), (-1, 0), (1, 0), (-2, 0), (2, 0), (0, -1)]
REPEAT_DELAY, REPEAT_RATE = 0.17, 0.05

SHAPES = {
    "I": ["....", "####", "....", "...."],
    "O": ["##", "##"],
    "T": [".#.", "###", "..."],
    "S": [".##", "##.", "..."],
    "Z": ["##.", ".##", "..."],
    "J": ["#..", "###", "..."],
    "L": ["..#", "###", "..."],
}
COLORS = {
    "I": (230, 40, 150),
    "O": (40, 110, 255),
    "T": (255, 200, 0),
    "S": (255, 100, 0),
    "Z": (0, 200, 120),
    "J": (150, 70, 255),
    "L": (0, 200, 230),
}
WALL = (35, 35, 35)
FLASH = (255, 255, 255)
DEAD = (200, 0, 0)
PROGRESS = (90, 90, 90)
SCORE = (255, 170, 0)
READY = (0, 200, 230)

ACTIONS = {
    pygame.K_LEFT: "left", pygame.K_a: "left",
    pygame.K_RIGHT: "right", pygame.K_d: "right",
    pygame.K_DOWN: "down", pygame.K_s: "down",
    pygame.K_UP: "cw", pygame.K_w: "cw", pygame.K_x: "cw",
    pygame.K_z: "ccw",
    pygame.K_SPACE: "drop",
}
REPEATING = {"left", "right", "down"}


def rotated(cells, n, clockwise):
    if clockwise:
        return frozenset((n - 1 - y, x) for x, y in cells)
    return frozenset((y, n - 1 - x) for x, y in cells)


class Piece:
    def __init__(self, kind):
        rows = SHAPES[kind]
        self.kind, self.n = kind, len(rows)
        self.cells = frozenset((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "#")
        self.x = (WIDTH - self.n) // 2
        self.y = -min(y for _, y in self.cells)

    def blocks(self, cells=None, dx=0, dy=0):
        return [(self.x + x + dx, self.y + y + dy) for x, y in (cells or self.cells)]


class Blocks:
    def __init__(self):
        self.board = [[None] * WIDTH for _ in range(HEIGHT)]
        self.bag = []
        self.next = self._draw()
        self.piece = None
        self.lines = self.score = 0
        self.over = False
        self.clearing = []
        self.clear_until = 0.0
        self.starts_at = time.monotonic() + COUNTDOWN
        self.spawn()

    @property
    def level(self):
        return 1 + self.lines // 10

    @property
    def gravity(self):
        return max(0.08, 0.8 * 0.85 ** (self.level - 1))

    def _draw(self):
        if not self.bag:
            self.bag = list(SHAPES)
            random.shuffle(self.bag)
        return self.bag.pop()

    def fits(self, blocks):
        return all(0 <= x < WIDTH and y < HEIGHT and (y < 0 or self.board[y][x] is None) for x, y in blocks)

    def spawn(self):
        self.piece = Piece(self.next)
        self.next = self._draw()
        if not self.fits(self.piece.blocks()):
            self.over = True

    def move(self, dx, dy):
        if self.piece and self.fits(self.piece.blocks(dx=dx, dy=dy)):
            self.piece.x += dx
            self.piece.y += dy
            return True
        return False

    def rotate(self, clockwise=True):
        if not self.piece:
            return False
        cells = rotated(self.piece.cells, self.piece.n, clockwise)
        for dx, dy in KICKS:
            if self.fits(self.piece.blocks(cells, dx, dy)):
                self.piece.cells = cells
                self.piece.x += dx
                self.piece.y += dy
                return True
        return False

    def fall(self):
        """Move down a row, locking the piece if it has landed."""
        if self.piece and not self.move(0, 1):
            self.lock()

    def hard_drop(self):
        while self.move(0, 1):
            pass
        self.lock()

    def lock(self):
        if not self.piece:
            return
        color = COLORS[self.piece.kind]
        for x, y in self.piece.blocks():
            if y < 0:
                self.over = True
            else:
                self.board[y][x] = color
        self.piece = None
        if self.over:
            return
        self.clearing = [y for y, row in enumerate(self.board) if all(row)]
        if self.clearing:
            self.clear_until = time.monotonic() + CLEAR_FLASH
        else:
            self.spawn()

    def update(self, now):
        """Remove flashing full rows once the flash is over."""
        if self.clearing and now >= self.clear_until:
            cleared = len(self.clearing)
            self.score += POINTS[cleared] * self.level
            kept = [row for y, row in enumerate(self.board) if y not in self.clearing]
            self.board = [[None] * WIDTH for _ in range(cleared)] + kept
            self.lines += cleared
            self.clearing = []
            self.spawn()

    def pixels(self, flash=False):
        px = blank()
        for y in range(HEIGHT):
            px[y][WIDTH] = WALL
            for x in range(WIDTH):
                if self.board[y][x]:
                    px[y][x] = DEAD if flash else self.board[y][x]
        for y in self.clearing:
            px[y][:WIDTH] = [FLASH] * WIDTH
        if self.piece:
            for x, y in self.piece.blocks():
                if y >= 0:
                    px[y][x] = COLORS[self.piece.kind]

        nxt = Piece(self.next)
        xs = [x for x, _ in nxt.cells]
        ys = [y for _, y in nxt.cells]
        x0 = WIDTH + 1 + (5 - (max(xs) - min(xs) + 1)) // 2 - min(xs)
        y0 = 1 - min(ys)
        for x, y in nxt.cells:
            px[y0 + y][x0 + x] = COLORS[self.next]
        for i in range(self.lines % 10):
            for x in range(WIDTH + 2, WIDTH + 5):
                px[HEIGHT - 1 - i][x] = PROGRESS
        return px


def act(game, action):
    """Apply a key action; True when it moved the piece down (which restarts the gravity timer)."""
    if action == "left":
        game.move(-1, 0)
    elif action == "right":
        game.move(1, 0)
    elif action == "cw":
        game.rotate(True)
    elif action == "ccw":
        game.rotate(False)
    elif action == "down":
        game.fall()
        return True
    elif action == "drop":
        game.hard_drop()
        return True
    return False


ICON = [
    "................",
    "................",
    "......TTT.......",
    ".......T........",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...I.......OO...",
    "...I.JJJ...OO...",
    "...I...JSS.LLL..",
    "...IZZ.SS..L....",
    ".....ZZ.........",
]


def icon():
    return art(ICON, COLORS)


def play(screen):
    """Play until Esc/Q (returns False) or the window is closed (returns True)."""
    game = Blocks()
    paused = False
    next_fall = game.starts_at + game.gravity
    over_at = None
    held = {}
    while True:
        now = time.monotonic()
        playing = now >= game.starts_at and not (paused or game.over)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
            if event.type == pygame.KEYUP:
                held.pop(ACTIONS.get(event.key), None)
                continue
            if event.type != pygame.KEYDOWN:
                continue
            if event.key in (pygame.K_ESCAPE, pygame.K_q):
                return False
            if game.over:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE) and over_at and now - over_at > 1:
                    game, over_at, paused, held = Blocks(), None, False, {}
                    next_fall = game.starts_at + game.gravity
            elif event.key == pygame.K_p:
                paused = not paused
            elif playing and event.key in ACTIONS:
                action = ACTIONS[event.key]
                if act(game, action):
                    next_fall = now + game.gravity
                if action in REPEATING:
                    held[action] = now + REPEAT_DELAY

        if playing:
            for action, at in list(held.items()):
                if now >= at:
                    if act(game, action):
                        next_fall = now + game.gravity
                    held[action] = now + REPEAT_RATE
            game.update(now)
            if now >= next_fall:
                game.fall()
                next_fall = now + game.gravity

        if now < game.starts_at:
            px, caption = number_pixels(math.ceil(game.starts_at - now), READY), "Blocks - get ready"
        elif game.over:
            over_at = over_at or now
            elapsed = now - over_at
            px = game.pixels(flash=int(elapsed * 5) % 2 == 0) if elapsed < 1.2 else number_pixels(game.score, SCORE)
            caption = f"Blocks - game over, score {game.score}, lines {game.lines} - Enter to restart"
        else:
            px = game.pixels()
            caption = (f"Blocks - score {game.score}  lines {game.lines}  level {game.level}"
                       + (" - paused (P)" if paused else ""))
        screen.present(px, caption)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Falling blocks on a Divoom Ditoo")
    device.add_arguments(parser)
    screen = Screen(device.connect(parser.parse_args(argv)))
    try:
        play(screen)
    finally:
        screen.close()
