"""The 16x16 canvas: pixel helpers, and a window that mirrors the Ditoo and takes keyboard input."""
import pygame

SIZE = 16
CELL = 24
BG = (0, 0, 0)

DIGITS = [
    "111101101101111", "010110010010111", "111001111100111", "111001111001111",
    "101101111001001", "111100111001111", "111100111101111", "111001001001001",
    "111101111101111", "111101111001111",
]


def blank():
    return [[BG] * SIZE for _ in range(SIZE)]


def flat(px):
    return [c for row in px for c in row]


def art(rows, colors):
    """16 strings of 16 characters to pixels; characters missing from colors are background."""
    return [[colors.get(ch, BG) for ch in row] for row in rows]


def number_pixels(value, color):
    """value (0-9999) centred in a 3x5 font."""
    px = blank()
    text = str(min(value, 9999))
    x0 = (SIZE - (4 * len(text) - 1)) // 2
    y0 = (SIZE - 5) // 2
    for i, ch in enumerate(text):
        glyph = DIGITS[int(ch)]
        for row in range(5):
            for col in range(3):
                if glyph[row * 3 + col] == "1":
                    px[y0 + row][x0 + i * 4 + col] = color
    return px


class Screen:
    def __init__(self, device):
        pygame.init()
        self.window = pygame.display.set_mode((SIZE * CELL, SIZE * CELL))
        self.clock = pygame.time.Clock()
        self.device = device
        self.caption = None

    def present(self, px, caption):
        if not self.device.link:
            caption += "  [Ditoo not connected]"
        if caption != self.caption:
            pygame.display.set_caption(caption)
            self.caption = caption
        self.window.fill((20, 20, 20))
        for y, row in enumerate(px):
            for x, color in enumerate(row):
                pygame.draw.rect(self.window, color, (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))
        pygame.display.flip()
        self.device.show(flat(px))
        self.device.update()
        self.clock.tick(60)

    def close(self):
        self.device.close()
        pygame.quit()
