"""Owner: L2. Tests for wall_error (one test per error code)."""
import unittest
from game.board import State
from game.rules import wall_cells, wall_error


class FakeState:
    """Minimal state with only the fields wall_error reads."""

    def __init__(self, walls = frozenset(), walls_left = None, turn = 0):
        self.pos = {0: (8, 4), 1: (0, 4)}
        self.walls = walls
        if walls_left is None:
            walls_left = {0: 10, 1: 10}
        self.walls_left = walls_left
        self.turn = turn

class TestWallCells(unittest.TestCase):
    def test_wall_cells_horizontal(self) -> None:
        self.assertEqual(wall_cells(('H', 3, 4)), ((3, 4), (3, 5)))

    def test_wall_cells_vertical(self) -> None:
        self.assertEqual(wall_cells(('V', 3, 4)), ((3, 4), (4, 4)))

    def test_wall_cells_at_last_slot(self) -> None:
        self.assertEqual(wall_cells(('H', 7, 7)), ((7, 7), (7, 8)))


class TestOutOfRange(unittest.TestCase):
    def test_column_8_is_out_of_range(self) -> None:
        self.assertEqual(wall_error(FakeState(), ('H', 0, 8)), 'OUT_OF_RANGE')

    def test_row_8_is_out_of_range(self) -> None:
        self.assertEqual(wall_error(FakeState(), ('V', 8, 0)), 'OUT_OF_RANGE')

    def test_negative_row_is_out_of_range(self) -> None:
        self.assertEqual(wall_error(FakeState(), ('H', -1, 0)), 'OUT_OF_RANGE')

    def test_bad_orientation_is_out_of_range(self) -> None:
        self.assertEqual(wall_error(FakeState(), ('X', 0, 0)), 'OUT_OF_RANGE')


class TestNoWallsLeft(unittest.TestCase):
    def test_player_0_with_no_walls_is_rejected(self) -> None:
        state = FakeState(walls_left = {0: 0, 1: 10}, turn = 0)
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'NO_WALLS_LEFT')

    def test_only_the_player_to_move_counts(self) -> None:
        state = FakeState(walls_left = {0: 0, 1: 10}, turn = 1)
        self.assertIsNone(wall_error(state, ('H', 3, 3)))


class TestOverlaps(unittest.TestCase):
    def test_same_wall_twice_overlaps(self) -> None:
        state = FakeState(walls = frozenset({('H', 2, 2)}))
        self.assertEqual(wall_error(state, ('H', 2, 2)), 'OVERLAPS')

    def test_h_wall_overlaps_right_neighbour(self) -> None:
        state = FakeState(walls = frozenset({('H', 0, 0)}))
        self.assertEqual(wall_error(state, ('H', 0, 1)), 'OVERLAPS')

    def test_h_wall_overlaps_left_neighbour(self) -> None:
        state = FakeState(walls = frozenset({('H', 0, 1)}))
        self.assertEqual(wall_error(state, ('H', 0, 0)), 'OVERLAPS')

    def test_v_wall_overlaps_wall_below(self) -> None:
        state = FakeState(walls = frozenset({('V', 1, 0)}))
        self.assertEqual(wall_error(state, ('V', 0, 0)), 'OVERLAPS')

    def test_v_wall_overlaps_wall_above(self) -> None:
        state = FakeState(walls = frozenset({('V', 0, 0)}))
        self.assertEqual(wall_error(state, ('V', 1, 0)), 'OVERLAPS')

    def test_h_walls_two_slots_apart_do_not_overlap(self) -> None:
        state = FakeState(walls = frozenset({('H', 0, 0)}))
        self.assertIsNone(wall_error(state, ('H', 0, 2)))

    def test_other_orientation_in_next_slot_is_not_overlap(self) -> None:
        state = FakeState(walls = frozenset({('V', 3, 3)}))
        self.assertIsNone(wall_error(state, ('H', 3, 4)))


class TestCheckOrder(unittest.TestCase):
    def test_out_of_range_comes_before_no_walls_left(self) -> None:
        state = FakeState(walls_left = {0: 0, 1: 10})
        self.assertEqual(wall_error(state, ('H', 0, 8)), 'OUT_OF_RANGE')

    def test_no_walls_left_comes_before_overlaps(self) -> None:
        state = FakeState(walls = frozenset({('H', 0, 0)}), walls_left = {0: 0, 1: 10})
        self.assertEqual(wall_error(state, ('H', 0, 0)), 'NO_WALLS_LEFT')


class TestLegalWall(unittest.TestCase):
    def test_legal_wall_returns_none(self) -> None:
        self.assertIsNone(wall_error(FakeState(), ('H', 3, 3)))


class TestWallErrorCrossing(unittest.TestCase):
    """Tests for the CROSSES rule and the legal-wall case of wall_error."""

    def test_wall_error_returns_crosses_for_h_over_existing_v(self):
        state = State(walls=frozenset({('V', 3, 3)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'CROSSES')

    def test_wall_error_returns_crosses_for_v_over_existing_h(self):
        state = State(walls=frozenset({('H', 3, 3)}))
        self.assertEqual(wall_error(state, ('V', 3, 3)), 'CROSSES')

    def test_wall_error_returns_crosses_at_board_corner_slot(self):
        state = State(walls=frozenset({('V', 7, 7)}))
        self.assertEqual(wall_error(state, ('H', 7, 7)), 'CROSSES')

    def test_wall_error_returns_overlaps_for_same_wall_twice(self):
        state = State(walls=frozenset({('H', 3, 3)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'OVERLAPS')

    def test_wall_error_returns_none_for_different_centre(self):
        state = State(walls=frozenset({('V', 3, 4)}))
        self.assertIsNone(wall_error(state, ('H', 3, 3)))

    def test_wall_error_returns_none_for_legal_wall_on_empty_board(self):
        self.assertIsNone(wall_error(State(), ('H', 3, 3)))
        self.assertIsNone(wall_error(State(), ('V', 0, 0)))


class TestWallErrorTraps(unittest.TestCase):
    """No-trapping rule of wall_error."""

    def test_wall_that_closes_player_a_in_returns_traps_player_a(self):
        s = State(walls=frozenset({("H", 7, 3), ("V", 7, 4)}), turn=0)
        self.assertEqual(wall_error(s, ("V", 7, 2)), "TRAPS_PLAYER_A")

    def test_wall_that_closes_player_b_in_returns_traps_player_b(self):
        s = State(walls=frozenset({("H", 0, 3), ("V", 0, 4)}), turn=0)
        self.assertEqual(wall_error(s, ("V", 0, 2)), "TRAPS_PLAYER_B")

    def test_wall_that_leaves_a_path_returns_none(self):
        s = State(walls=frozenset({("H", 7, 3), ("V", 7, 4)}), turn=0)
        self.assertIsNone(wall_error(s, ("V", 7, 1)))

    def test_trap_is_checked_for_player_b_when_player_b_moves(self):
        s = State(walls=frozenset({("H", 0, 3), ("V", 0, 4)}), turn=1)
        self.assertEqual(wall_error(s, ("V", 0, 2)), "TRAPS_PLAYER_B")

    def test_overlap_is_reported_before_trap(self):
        s = State(walls=frozenset({("H", 7, 3), ("V", 7, 4), ("V", 7, 2)}), turn=0)
        self.assertEqual(wall_error(s, ("V", 7, 2)), "OVERLAPS")

    def test_wall_error_does_not_change_the_state(self):
        walls = frozenset({("H", 7, 3), ("V", 7, 4)})
        s = State(walls=walls, turn=0)
        wall_error(s, ("V", 7, 2))
        self.assertEqual(s.walls, walls)
        self.assertEqual(s.walls_left, {0: 10, 1: 10})
        self.assertEqual(s.turn, 0)


if __name__ == '__main__':
    unittest.main()
