import random
import unittest

import game as rules
from levels import LEVELS


def playing_game(x, y, vx, vy, bricks=None):
    game = rules.Game()
    game.state = "playing"
    game.ball_x, game.ball_y, game.vx, game.vy = x, y, vx, vy
    if bricks is not None:
        game.bricks = bricks
    return game


def landing_x(game):
    """Where a falling ball will reach the paddle, allowing for wall bounces."""
    frames = max(0, (game.ball_y - rules.PADDLE_Y) / -game.vy)
    low, high = rules.LEFT + rules.BALL_RADIUS, rules.RIGHT - rules.BALL_RADIUS
    width = high - low
    travelled = (game.ball_x + game.vx * frames - low) % (2 * width)
    return low + min(travelled, 2 * width - travelled)


FAR_BRICK = rules.Brick(300, 200, 1)  # keeps a test level from being "cleared"


class GameTests(unittest.TestCase):
    def test_side_wall_bounce(self):
        game = playing_game(rules.RIGHT - 12, 0, 5, 1)
        game.update(0)
        self.assertLess(game.vx, 0)

    def test_brick_takes_damage_then_breaks(self):
        brick = rules.Brick(0, 0, 2)
        game = playing_game(0, -24, 0, 6, [brick, FAR_BRICK])
        game.update(0)
        self.assertEqual(brick.hits, 1)
        self.assertLess(game.vy, 0)
        game.ball_y, game.vy = -24, 6
        game.update(0)
        self.assertNotIn(brick, game.bricks)
        self.assertEqual(game.score, 20)

    def test_paddle_edge_steers_ball(self):
        for offset in (-40, 40):
            game = playing_game(offset, rules.PADDLE_Y + 20, 0, -6)
            game.update(0)
            self.assertGreater(game.vy, 0)
            self.assertGreater(game.vx * offset, 0)

    def test_miss_costs_a_life_and_ends_game(self):
        game = playing_game(300, rules.BOTTOM - 8, 0, -6)
        game.update(0)
        self.assertEqual((game.lives, game.state), (2, "ready"))
        game.lives = 1
        game.state, game.ball_x, game.ball_y, game.vy = "playing", 300, rules.BOTTOM - 8, -6
        game.update(0)
        self.assertEqual(game.state, "lost")

    def test_clearing_levels_advances_then_wins(self):
        game = playing_game(0, -24, 0, 6, [rules.Brick(0, 0, 1)])
        game.update(0)
        self.assertEqual((game.level, game.state), (1, "ready"))
        game.load_level(len(LEVELS) - 1)
        game.bricks = [rules.Brick(0, 0, 1)]
        game.state, game.ball_y, game.vy = "playing", -24, 6
        game.update(0)
        self.assertEqual(game.state, "won")

    def test_pause_freezes_everything(self):
        game = playing_game(0, 0, 3, 3)
        game.toggle_pause()
        game.update(1)
        self.assertEqual((game.ball_x, game.paddle_x), (0, 0))

    def test_every_level_can_be_finished_by_a_perfect_player(self):
        random.seed(1)
        game = rules.Game()
        for _ in range(200_000):
            if game.state in ("won", "lost"):
                break
            game.launch()
            target = game.paddle_x
            if game.vy < 0:
                # Meet the ball where it will land, a bit off centre to vary the angle.
                aim_off = ((game.score // 30) % 9 - 4) * 12
                target = landing_x(game) - aim_off
            gap = target - game.paddle_x
            game.update(0 if abs(gap) < rules.PADDLE_SPEED else (1 if gap > 0 else -1))
        self.assertEqual(game.state, "won")


if __name__ == "__main__":
    unittest.main()
