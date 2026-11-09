"""Real Box2D paddle contacts, scoring and virtual-display smoke tests."""
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import types
import unittest
from unittest.mock import MagicMock
import pygame
from game import Game
from settings import HEIGHT, PPM, PADDLE_HEIGHT, WIDTH
from main import main


def contact(first, second, touching=True):
    return types.SimpleNamespace(
        touching=touching,
        fixtureA=types.SimpleNamespace(body=first),
        fixtureB=types.SimpleNamespace(body=second),
    )


class PhysicsTests(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.game = Game()

    def tearDown(self):
        pygame.quit()

    def test_ball_scoring_and_center_reset(self):
        self.game.ball.body.position = (-1.0, 5.0)
        self.game.ball.update()
        self.assertEqual(self.game.scores[2], 1)
        self.assertAlmostEqual(self.game.ball.body.position.x, WIDTH / PPM / 2)
        self.game.ball.body.position = (WIDTH / PPM + 1, 5)
        self.game.ball.update()
        self.assertEqual(self.game.scores[1], 1)

    def test_hits_only_for_new_paddle_contact(self):
        self.game.ball.apply_hit_force = MagicMock()
        ball = self.game.ball.body
        left, right = [p.body for p in self.game.players]
        self.assertEqual(self.game.handle_collisions([contact(ball, left)]), 1)
        self.game.ball.apply_hit_force.assert_called_with((1.0, 0.0))
        self.assertEqual(self.game.handle_collisions([contact(ball, left)]), 0)
        self.assertEqual(self.game.handle_collisions([]), 0)
        self.assertEqual(self.game.handle_collisions([contact(right, ball)]), 1)
        self.game.ball.apply_hit_force.assert_called_with((-1.0, 0.0))

    def test_wall_and_non_touching_contact_are_silent(self):
        self.game.ball.apply_hit_force = MagicMock()
        wall = self.game.world.CreateStaticBody(position=(10, 10))
        ball = self.game.ball.body
        self.assertEqual(self.game.handle_collisions([contact(ball, wall)]), 0)
        self.assertEqual(self.game.handle_collisions([contact(ball, self.game.players[0].body, False)]), 0)
        self.game.ball.apply_hit_force.assert_not_called()

    def test_paddle_clamps_to_playfield(self):
        paddle = self.game.players[0]
        paddle.body.position = (paddle.body.position.x, -10)
        paddle.clamp_to_field()
        self.assertGreaterEqual(paddle.body.position.y, PADDLE_HEIGHT / 2)
        paddle.body.position = (paddle.body.position.x, HEIGHT / PPM + 10)
        paddle.clamp_to_field()
        self.assertLessEqual(paddle.body.position.y, HEIGHT / PPM - PADDLE_HEIGHT / 2)

    def test_virtual_display_one_frame(self):
        main(max_frames=1)


if __name__ == "__main__":
    unittest.main()
