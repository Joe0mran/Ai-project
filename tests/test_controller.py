"""Owner: G2. Tests for Game: validation, messages, ai_move delay, turn order.
Run: python -m unittest tests.test_controller
"""
import unittest

import game.controller as controller
from game.board import State
from game.controller import Game, AI_MIN_DELAY, ERROR_MESSAGES
import time
from ai.minimax import SearchStats
from game.controller import Game, AI_MIN_DELAY, ERROR_MESSAGES, MOVE_NOT_ALLOWED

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
    """Stub for L1's apply: moves the pawn or places the wall of the player to move, and switches the turn."""
    pos = dict(state.pos)
    walls = set(state.walls)
    walls_left = dict(state.walls_left)
    if move[0] == "wall":
        walls.add(move[1])
        walls_left[state.turn] -= 1
    else:
        pos[state.turn] = move[1]
    return State(pos = pos, walls = frozenset(walls), walls_left = walls_left, turn = 1 - state.turn)


def fake_wall_error(state, wall):
    """Stub for L2's wall_error: only the first three codes (AI_GUIDE 3.4)."""
    orientation, r, c = wall
    if orientation not in ("H", "V") or not (0 <= r <= 7 and 0 <= c <= 7):
        return "OUT_OF_RANGE"
    if state.walls_left[state.turn] == 0:
        return "NO_WALLS_LEFT"
    for placed in state.walls:
        o, pr, pc = placed
        if o != orientation:
            continue
        if orientation == "H" and pr == r and abs(pc - c) <= 1:
            return "OVERLAPS"
        if orientation == "V" and pc == c and abs(pr - r) <= 1:
            return "OVERLAPS"
    return None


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


class TestOnHumanMoveWall(unittest.TestCase):
    """Uses stubs for wall_error and apply until L2 and L1 merge the real ones (Day 4 / Day 5)."""

    def setUp(self):
        self._real_wall_error = controller.wall_error
        self._real_apply = controller.apply
        controller.wall_error = fake_wall_error
        controller.apply = fake_apply

    def tearDown(self):
        controller.wall_error = self._real_wall_error
        controller.apply = self._real_apply

    def test_on_human_move_accepts_legal_wall(self):
        game = Game()
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")
        self.assertIn(("H", 3, 3), game.state.walls)
        self.assertEqual(game.state.walls_left[0], 9)
        self.assertEqual(game.state.turn, 1)

    def test_out_of_range_gives_section_7_message(self):
        game = Game()
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 8, 0)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["OUT_OF_RANGE"])
        self.assertEqual(msg, "Walls must be placed inside the board.")
        self.assertIs(game.state, before)

    def test_no_walls_left_gives_section_7_message(self):
        game = Game(state = State(walls_left = {0: 0, 1: 10}))
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["NO_WALLS_LEFT"])
        self.assertEqual(msg, "You have no walls left.")
        self.assertIs(game.state, before)

    def test_overlap_gives_section_7_message(self):
        game = Game(state = State(walls = frozenset({("H", 3, 3)})))
        before = game.state
        accepted, msg = game.on_human_move(("wall", ("H", 3, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["OVERLAPS"])
        self.assertEqual(msg, "That wall overlaps another wall.")
        self.assertIs(game.state, before)

    def test_same_wall_twice_is_an_overlap(self):
        game = Game(state = State(walls = frozenset({("V", 2, 2)})))
        accepted, msg = game.on_human_move(("wall", ("V", 2, 2)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["OVERLAPS"])

    def test_rejected_wall_does_not_use_up_a_wall(self):
        game = Game()
        game.on_human_move(("wall", ("H", 8, 0)))
        self.assertEqual(game.state.walls_left[0], 10)
        self.assertEqual(game.state.turn, 0)

    def test_unknown_error_code_falls_back_to_move_not_allowed(self):
        controller.wall_error = lambda state, wall: "SOMETHING_NEW"
        game = Game()
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.turn, 0)

    def test_no_wall_is_accepted_after_the_game_is_over(self):
        game = Game(state = FakeState(winner_val = 0))
        accepted, msg = game.on_human_move(("wall", ("H", 3, 3)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")


class TestHighlights(unittest.TestCase):
    """Uses a stub for pawn_moves until L1 merges the real one."""

    def setUp(self):
        self._real_pawn_moves = controller.pawn_moves
        controller.pawn_moves = fake_pawn_moves

    def tearDown(self):
        controller.pawn_moves = self._real_pawn_moves

    def test_highlights_returns_the_pawn_move_cells(self):
        cells = Game().highlights()
        self.assertIsInstance(cells, list)
        self.assertEqual(set(cells), {(7, 4), (8, 3), (8, 5)})

    def test_highlights_asks_pawn_moves_about_the_current_state(self):
        seen = []

        def record_pawn_moves(state):
            seen.append(state)
            return [(7, 4)]

        controller.pawn_moves = record_pawn_moves
        game = Game()
        self.assertEqual(game.highlights(), [(7, 4)])
        self.assertEqual(len(seen), 1)
        self.assertIs(seen[0], game.state)

    def test_highlights_does_not_change_the_state(self):
        game = Game()
        before = game.state
        game.highlights()
        self.assertIs(game.state, before)
        self.assertEqual(game.state.turn, 0)

class TestCheckMove(unittest.TestCase):
    def test_legal_pawn_move_returns_true(self) -> None:
        game = Game()
        accepted, msg = game.check_move(('move', (7, 4)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")

    def test_illegal_pawn_move_returns_false(self) -> None:
        game = Game()
        accepted, msg = game.check_move(('move', (6, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, MOVE_NOT_ALLOWED)

    def test_legal_wall_returns_true(self) -> None:
        game = Game()
        accepted, msg = game.check_move(('wall', ('H', 3, 3)))
        self.assertTrue(accepted)
        self.assertEqual(msg, "")

    def test_illegal_wall_returns_error_message(self) -> None:
        game = Game()
        accepted, msg = game.check_move(('wall', ('H', 8, 8)))
        self.assertFalse(accepted)
        self.assertEqual(msg, ERROR_MESSAGES["OUT_OF_RANGE"])

    def test_check_move_does_not_change_state(self) -> None:
        game = Game()
        game.check_move(('move', (7, 4)))
        game.check_move(('wall', ('H', 3, 3)))
        self.assertEqual(game.state.pos, {0: (8, 4), 1: (0, 4)})
        self.assertEqual(game.state.turn, 0)
        self.assertEqual(game.state.walls, frozenset())

    def test_check_move_after_game_over_returns_false(self) -> None:
        game = Game()
        game.state = State(pos={0: (0, 4), 1: (8, 4)})
        accepted, msg = game.check_move(('move', (7, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, MOVE_NOT_ALLOWED)


class TestAiMove(unittest.TestCase):
    def setUp(self) -> None:
        self._real_best_move = controller.best_move
        self.calls = []
        def fake_best_move(state, depth=2, weights=None, prune=True, time_limit=None) -> tuple:
            self.calls.append(state)
            return ('move', (7, 4)), SearchStats(nodes=1, depth=2, seconds=0.0)
        controller.best_move = fake_best_move

    def tearDown(self) -> None:
        controller.best_move = self._real_best_move

    def test_ai_move_applies_the_move_and_returns_it(self) -> None:
        game = Game()
        move, stats = game.ai_move()
        self.assertEqual(move, ('move', (7, 4)))
        self.assertEqual(game.state.pos[0], (7, 4))
        self.assertEqual(game.state.turn, 1)
        self.assertEqual(len(self.calls), 1)
        self.assertIsInstance(stats, SearchStats)

        def test_ai_move_takes_at_least_ai_min_delay(self) -> None:
            game = Game()
            start = time.monotonic()
            game.ai_move()
            elapsed = time.monotonic() - start
            self.assertGreaterEqual(elapsed, AI_MIN_DELAY * 0.95)

    def test_ai_move_does_not_call_best_move_after_game_over(self) -> None:
        game = Game()
        game.state = State(pos={0: (0, 4), 1: (8, 4)})
        move, stats = game.ai_move()
        self.assertEqual(len(self.calls), 0)
        self.assertIsNone(move)
