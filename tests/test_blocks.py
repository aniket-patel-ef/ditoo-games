import unittest

from blocks.blocks import HEIGHT, WIDTH, Blocks, Piece

GREY = (9, 9, 9)


class BlocksTest(unittest.TestCase):
    def setUp(self):
        self.game = Blocks()

    def test_hard_drop_lands_on_the_floor(self):
        self.game.piece = Piece("O")
        self.game.hard_drop()
        self.assertEqual([x for x in range(WIDTH) if self.game.board[HEIGHT - 1][x]], [4, 5])

    def test_full_row_flashes_then_clears_and_scores(self):
        game = self.game
        game.board[HEIGHT - 1] = [None if x in (4, 5) else GREY for x in range(WIDTH)]
        game.piece = Piece("O")
        game.hard_drop()
        self.assertEqual(game.clearing, [HEIGHT - 1])
        game.update(float("inf"))
        self.assertEqual((game.lines, game.score), (1, 10))
        self.assertEqual([x for x in range(WIDTH) if game.board[HEIGHT - 1][x]], [4, 5])

    def test_rotation_kicks_away_from_the_wall(self):
        game = self.game
        game.piece = Piece("I")
        self.assertTrue(game.rotate())
        while game.move(1, 0):
            pass
        self.assertTrue(game.rotate())
        self.assertTrue(all(0 <= x < WIDTH for x, _ in game.piece.blocks()))

    def test_blocked_spawn_ends_the_game(self):
        self.game.board[0] = [GREY] * WIDTH
        self.game.spawn()
        self.assertTrue(self.game.over)


if __name__ == "__main__":
    unittest.main()
