import unittest

from ditoo.screen import SIZE
from snake.snake import Snake


class SnakeTest(unittest.TestCase):
    def setUp(self):
        self.game = Snake()
        self.game.food = (0, 0)

    def test_eating_grows_and_scores(self):
        hx, hy = self.game.snake[0]
        self.game.food = (hx + 1, hy)
        self.game.step()
        self.assertEqual((self.game.score, len(self.game.snake)), (1, 4))

    def test_cannot_reverse_into_itself(self):
        self.game.steer((-1, 0))
        self.game.step()
        self.assertFalse(self.game.dead)
        self.assertEqual(self.game.direction, (1, 0))

    def test_hitting_the_wall_ends_the_game(self):
        for _ in range(SIZE):
            self.game.step()
        self.assertTrue(self.game.dead)


if __name__ == "__main__":
    unittest.main()
