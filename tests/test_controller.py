"""Owner: G2. Tests for Game: validation, messages, ai_move delay, turn order.
Run: python -m unittest tests.test_controller
"""
import unittest

import game.controller as controller
from game.board import State
from game.controller import Game, AI_MIN_DELAY, ERROR_MESSAGES


class FakeState:
    """Stand-in with only winner(), for is_over tests."""

    def __init__(self, winner_val = None):
        self.winner_val = winner_val

    def winner(self) -> int:
        """Return the preset winner, or None."""
        return self.winner_val


def fake_pawn_moves(state) -> list:
    """Stub for L1's pawn_moves: the 3 start moves of player 0 (AI_GUIDE 3.5)."""
    return [(7, 4), (8, 3), (8, 5)]


def fake_apply(state, move) -> State:
    """Stub for L1's apply: moves the pawn of the player to move and switches the turn."""
    pos = dict(state.pos)
    pos[state.turn] = move[1]
    return State(pos = pos, walls = state.walls, walls_left = state.walls_left, turn = 1 - state.turn)


class TestGameController(unittest.TestCase):
    def test_ai_min_delay_constant(self):
        self.assertEqual(AI_MIN_DELAY, 0.8)

    def test_default_state_is_start_position(self):
        game = Game()
        self.assertEqual(game.state.pos, {0: (8, 4), 1: (0, 4)})
        self.assertEqual(game.state.turn, 0)

    def test_is_over_returns_false_when_no_winner(self):
        game = Game(state = FakeState(winner_val = None))
        self.assertFalse(game.is_over())

    def test_is_over_returns_true_when_player_wins(self):
        self.assertTrue(Game(state = FakeState(winner_val = 0)).is_over())
        self.assertTrue(Game(state = FakeState(winner_val = 1)).is_over())

    def test_error_messages_table_matches_contract_section_7(self):
        self.assertEqual(ERROR_MESSAGES, {
            "OUT_OF_RANGE": "Walls must be placed inside the board.",
            "OVERLAPS": "That wall overlaps another wall.",
            "CROSSES": "That wall crosses another wall.",
            "NO_WALLS_LEFT": "You have no walls left.",
            "TRAPS_PLAYER_A": "That wall would completely block player A.",
            "TRAPS_PLAYER_B": "That wall would completely block player B.",
        })


class TestOnHumanMovePawn(unittest.TestCase):
    """Uses stubs for pawn_moves and apply until L1 merges them (Day 3 / Day 5)."""

    def setUp(self):
        self._real_pawn_moves = controller.pawn_moves
        self._real_apply = controller.apply
        controller.pawn_moves = fake_pawn_moves
        controller.apply = fake_apply

    def tearDown(self):
        controller.pawn_moves = self._real_pawn_moves
        controller.apply = self._real_apply

    def test_on_human_move_accepts_legal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertEqual(game.state.pos[0], (7, 4))
        self.assertEqual(game.state.turn, 1)

    def test_on_human_move_rejects_illegal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (0, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.pos[0], (8, 4))
        self.assertEqual(game.state.turn, 0)

    def test_on_human_move_rejects_malformed_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("jump",))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.turn, 0)


if __name__ == "__main__":
    unittest.main()
