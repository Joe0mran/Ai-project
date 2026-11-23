"""Owner: G2. Tests for Game: validation, messages, ai_move delay, turn order."""
# Run using: python -m unittest tests/test_controller.py

import unittest
import time
from game.board import State
from game.controller import Game, AI_MIN_DELAY, ERROR_MESSAGES

class FakeState:
    def __init__(self, winner_val=None):
        self.winner_val = winner_val

    def winner(self):
        return self.winner_val

class TestGameController(unittest.TestCase):
    def test_ai_min_delay_constant(self):
        self.assertEqual(AI_MIN_DELAY, 0.8)

    def test_error_messages_table(self):
        self.assertIn("OUT_OF_RANGE", ERROR_MESSAGES)
        self.assertEqual(
            ERROR_MESSAGES["OUT_OF_RANGE"], "Walls must be placed inside the board."
        )

    def test_is_over_returns_false_when_no_winner(self):
        fake_instance = FakeState(winner_val=None)
        game = Game(state=fake_instance)
        self.assertFalse(game.is_over())

    def test_is_over_returns_true_when_player_wins(self):
        fake_instance_p0 = FakeState(winner_val=0)
        game_p0 = Game(state=fake_instance_p0)
        self.assertTrue(game_p0.is_over())

        fake_instance_p1 = FakeState(winner_val=1)
        game_p1 = Game(state=fake_instance_p1)
        self.assertTrue(game_p1.is_over())

    def test_highlights(self):
        game = Game()
        destinations = game.highlights()
        self.assertEqual(set(destinations), {(7, 4), (8, 3), (8, 5)})

    def test_check_move(self):
        game = Game()
        accepted, msg = game.check_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertEqual(game.state.pos[0], (8, 4))  # Read-only check keeps state at (8, 4)

    def test_on_human_move_legal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertEqual(game.state.pos[0], (7, 4))
        self.assertEqual(game.state.turn, 1)

    def test_on_human_move_illegal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (0, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.pos[0], (8, 4))
        self.assertEqual(game.state.turn, 0)

    def test_turn_order_and_ai_move_delay(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(game.state.turn, 1)

        start_time = time.monotonic()
        move, stats = game.ai_move()
        elapsed = time.monotonic() - start_time

        self.assertGreaterEqual(elapsed, AI_MIN_DELAY)
        self.assertIsNotNone(move)
        self.assertEqual(game.state.turn, 0)

    def test_reset(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        self.assertEqual(game.state.turn, 1)
        game.reset()
        self.assertEqual(game.state.pos[0], (8, 4))
        self.assertEqual(game.state.turn, 0)

if __name__ == "__main__":
    unittest.main()