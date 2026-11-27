"""Owner: G2. Tests for Game: validation, messages, ai_move delay, turn order."""
# Run using: python -m unittest tests.test_controller

import unittest
import time
import game.controller as controller
from game.board import State
from game.controller import Game, AI_MIN_DELAY, ERROR_MESSAGES
from ai.minimax import SearchStats


class FakeState:
    def __init__(self, winner_val = None):
        self.winner_val = winner_val
        self.turn = 0

    def winner(self):
        return self.winner_val


class TestGameController(unittest.TestCase):
    def test_ai_min_delay_constant(self):
        self.assertEqual(AI_MIN_DELAY, 0.8)

    def test_error_messages_table(self):
        self.assertEqual(ERROR_MESSAGES, {
            "OUT_OF_RANGE": "Walls must be placed inside the board.",
            "OVERLAPS": "That wall overlaps another wall.",
            "CROSSES": "That wall crosses another wall.",
            "NO_WALLS_LEFT": "You have no walls left.",
            "TRAPS_PLAYER_A": "That wall would completely block player A.",
            "TRAPS_PLAYER_B": "That wall would completely block player B.",
        })

    def test_is_over_returns_false_when_no_winner(self):
        game = Game(state = FakeState(winner_val = None))
        self.assertFalse(game.is_over())

    def test_is_over_returns_true_when_player_wins(self):
        self.assertTrue(Game(state = FakeState(winner_val = 0)).is_over())
        self.assertTrue(Game(state = FakeState(winner_val = 1)).is_over())

    def test_default_state_is_start_position(self):
        game = Game()
        self.assertEqual(game.state.pos, {0: (8, 4), 1: (0, 4)})
        self.assertEqual(game.state.turn, 0)

    def test_highlights(self):
        game = Game()
        destinations = game.highlights()
        self.assertIsInstance(destinations, list)
        self.assertEqual(set(destinations), {(7, 4), (8, 3), (8, 5)})

    def test_reset(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        self.assertEqual(game.state.turn, 1)
        game.reset()
        self.assertEqual(game.state.pos[0], (8, 4))
        self.assertEqual(game.state.turn, 0)


class TestOnHumanMovePawn(unittest.TestCase):
    def test_legal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertEqual(game.state.pos[0], (7, 4))
        self.assertEqual(game.state.turn, 1)

    def test_illegal_pawn_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("move", (0, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.pos[0], (8, 4))
        self.assertEqual(game.state.turn, 0)

    def test_malformed_move(self):
        game = Game()
        accepted, msg = game.on_human_move(("jump",))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.turn, 0)

    def test_second_human_move_before_the_ai_is_rejected(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        after_first = game.state
        accepted, msg = game.on_human_move(("move", (6, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertIs(game.state, after_first)

    def test_no_move_after_the_game_is_over(self):
        game = Game(state = FakeState(winner_val = 0))
        accepted, msg = game.on_human_move(("move", (7, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")


class TestOnHumanMoveWall(unittest.TestCase):
    def test_legal_wall_is_accepted(self):
        game = Game()
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertIn(("H", 3, 3), game.state.walls)
        self.assertEqual(game.state.walls_left[0], 9)
        self.assertEqual(game.state.turn, 1)

    def test_out_of_range_message(self):
        game = Game()
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 8, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "Walls must be placed inside the board.")
        self.assertIs(game.state, before)

    def test_no_walls_left_message(self):
        game = Game(state = State(walls_left = {0: 0, 1: 10}))
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "You have no walls left.")
        self.assertIs(game.state, before)

    def test_overlap_message(self):
        game = Game(state = State(walls = frozenset({("H", 3, 3)})))
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 3, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That wall overlaps another wall.")
        self.assertIs(game.state, before)

    def test_same_wall_twice_is_an_overlap(self):
        game = Game(state = State(walls = frozenset({("V", 2, 2)})))
        accepted, msg = game.on_human_move(("wall", ("V", 2, 2)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["OVERLAPS"])

    def test_unknown_error_code_falls_back_to_move_not_allowed(self):
        real_wall_error = controller.wall_error
        controller.wall_error = lambda state, wall: "SOMETHING_NEW"
        try:
            accepted, msg = Game().on_human_move(("wall", ("H", 3, 3)))
        finally:
            controller.wall_error = real_wall_error
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")


class TestCheckMove(unittest.TestCase):
    def test_legal_pawn_move_is_accepted_and_state_is_unchanged(self):
        game = Game()
        before = game.state
        accepted, msg = game.check_move(("move", (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertIs(game.state, before)
        self.assertEqual(game.state.pos[0], (8, 4))

    def test_illegal_pawn_move_is_rejected(self):
        accepted, msg = Game().check_move(("move", (0, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")

    def test_legal_wall_is_accepted_and_state_is_unchanged(self):
        game = Game()
        before = game.state
        self.assertEqual(game.check_move(("wall", ("H", 3, 3))), (True, ""))
        self.assertIs(game.state, before)

    def test_wall_error_gives_section_7_message(self):
        accepted, msg = Game().check_move(("wall", ("H", 8, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "Walls must be placed inside the board.")

    def test_rejected_when_it_is_not_the_human_turn(self):
        game = Game(state = State(turn = 1))
        self.assertEqual(game.check_move(("move", (1, 4))), (False, "That move isn't allowed."))

    def test_agrees_with_on_human_move(self):
        moves = [("move", (7, 4)), ("move", (0, 0)), ("wall", ("H", 3, 3)), ("wall", ("H", 8, 0)), ("jump",)]
        for move in moves:
            expected = Game().check_move(move)
            actual = Game().on_human_move(move)
            self.assertEqual(expected, actual)


class TestAiMove(unittest.TestCase):
    """Uses a fake best_move so these tests do not depend on L3 and L4 (the real engine is in test_integration.py)."""

    def setUp(self):
        self._real_best_move = controller.best_move
        self._real_delay = controller.AI_MIN_DELAY
        self.calls = []

        def fake_best_move(state, depth = 2):
            self.calls.append((state, depth))
            return ("move", (1, 4)), SearchStats(nodes = 5, depth = depth)

        controller.best_move = fake_best_move
        controller.AI_MIN_DELAY = 0.05

    def tearDown(self):
        controller.best_move = self._real_best_move
        controller.AI_MIN_DELAY = self._real_delay

    def ai_turn_game(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        return game

    def test_applies_the_move_and_gives_the_turn_back(self):
        game = self.ai_turn_game()
        move, stats = game.ai_move()
        self.assertEqual(move, ("move", (1, 4)))
        self.assertEqual(stats.nodes, 5)
        self.assertEqual(game.state.pos[1], (1, 4))
        self.assertEqual(game.state.turn, 0)

    def test_uses_default_depth(self):
        game = self.ai_turn_game()
        game.ai_move()
        self.assertEqual(self.calls[0][1], controller.DEFAULT_DEPTH)

    def test_takes_at_least_ai_min_delay(self):
        game = self.ai_turn_game()
        start = time.monotonic()
        game.ai_move()
        self.assertGreaterEqual(time.monotonic() - start, 0.05)

    def test_not_called_after_the_game_is_over(self):
        game = Game(state = FakeState(winner_val = 0))
        move, stats = game.ai_move()
        self.assertIsNone(move)
        self.assertEqual(self.calls, [])

    def test_not_called_on_the_human_turn(self):
        game = Game()
        before = game.state
        move, _ = game.ai_move()
        self.assertIsNone(move)
        self.assertEqual(self.calls, [])
        self.assertIs(game.state, before)

    def test_search_with_no_move_leaves_the_state_alone(self):
        controller.best_move = lambda state, depth = 2: (None, SearchStats())
        game = self.ai_turn_game()
        before = game.state
        move, _ = game.ai_move()
        self.assertIsNone(move)
        self.assertIs(game.state, before)

    def test_on_human_move_never_starts_the_ai(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()