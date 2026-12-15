import unittest

from game.board import State
from game.rules import pawn_moves, wall_error
from ai.candidates import walls_near, candidate_moves


class TestWallsNear(unittest.TestCase):

    def test_count_at_top_edge(self) -> None:
        self.assertEqual(len(walls_near((0, 4))), 30)

    def test_count_at_top_left_corner(self) -> None:
        self.assertEqual(len(walls_near((0, 0))), 18)

    def test_count_in_middle(self) -> None:
        self.assertEqual(len(walls_near((4, 4))), 50)

    def test_radius_zero_returns_two_slots_at_matching_coordinates(self) -> None:
        expected = {("H", 4, 4), ("V", 4, 4)}
        self.assertEqual(set(walls_near((4, 4), radius = 0)), expected)

    def test_negative_radius_returns_no_slots(self) -> None:
        self.assertEqual(walls_near((4, 4), radius = -1), [])

    def test_slots_have_valid_orientations_and_coordinates(self) -> None:
        slots = walls_near((0, 0))

        self.assertEqual(len(slots), len(set(slots)))

        for orientation, row, col in slots:
            self.assertIn(orientation, ("H", "V"))
            self.assertIn(row, range(8))
            self.assertIn(col, range(8))


class TestCandidateMoves(unittest.TestCase):

    def test_returns_pawn_moves_as_move_tuples(self) -> None:
        state = State()

        expected = {
            ("move", cell)
            for cell in pawn_moves(state)
        }

        actual = {
            move
            for move in candidate_moves(state)
            if move[0] == "move"
        }

        self.assertEqual(actual, expected)

    def test_includes_walls_near_both_pawns(self) -> None:
        state = State()
        moves = set(candidate_moves(state))

        self.assertIn(("wall", ("H", 6, 4)), moves)
        self.assertIn(("wall", ("H", 0, 4)), moves)

    def test_filters_overlapping_wall_candidates(self) -> None:
        state = State(
            walls=frozenset({("H", 7, 4)})
        )

        moves = set(candidate_moves(state))

        self.assertNotIn(("wall", ("H", 7, 4)), moves)
        self.assertNotIn(("wall", ("H", 7, 3)), moves)
        self.assertNotIn(("wall", ("H", 7, 5)), moves)

    def test_returns_only_legal_moves(self) -> None:
        state = State()

        for move_type, value in candidate_moves(state):
            if move_type == "move":
                self.assertIn(value, pawn_moves(state))

            elif move_type == "wall":
                self.assertIsNone(wall_error(state, value))

            else:
                self.fail("Unknown move type returned.")

    def test_candidate_moves_contain_no_duplicates(self) -> None:
        state = State()

        moves = candidate_moves(state)

        self.assertEqual(len(moves), len(set(moves)))

    def test_overlapping_pawn_neighborhoods_do_not_duplicate_walls(self) -> None:
        state = State(
            pos={0: (4, 4), 1: (5, 4)}
        )

        moves = candidate_moves(state)
        shared_wall = ("wall", ("H", 3, 4))

        self.assertEqual(moves.count(shared_wall), 1)

    def test_no_wall_moves_when_current_player_has_no_walls(self) -> None:
        state = State(
            walls_left={0: 0, 1: 10}
        )

        moves = candidate_moves(state)

        expected = {
            ("move", cell)
            for cell in pawn_moves(state)
        }

        self.assertEqual(set(moves), expected)

    def test_start_position_has_53_candidate_moves(self) -> None:
        state = State()
        moves = candidate_moves(state)

        self.assertEqual(len(moves), 53)
        self.assertLess(len(moves), 131)
