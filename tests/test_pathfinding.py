import time
import unittest
from game import pathfinding
from game.board import State
from game.pathfinding import shortest_path, path_len_for
from game.rules import wall_error

class FakeState:
    """Minimal stand-in for State: only pos and walls are needed by BFS."""

    def __init__(self, pos = None, walls = None):
        self.pos = pos if pos is not None else {0: (8, 4), 1: (0, 4)}
        self.walls = frozenset(walls) if walls is not None else frozenset()


def fake_can_step(state, cell, direction) -> bool:
    """Local copy of the can_step rules (AI_GUIDE 3.3); ignores pawns."""
    r, c = cell
    if direction == "up":
        if r - 1 < 0:
            return False
        return ("H", r - 1, c) not in state.walls and ("H", r - 1, c - 1) not in state.walls
    if direction == "down":
        if r + 1 > 8:
            return False
        return ("H", r, c) not in state.walls and ("H", r, c - 1) not in state.walls
    if direction == "left":
        if c - 1 < 0:
            return False
        return ("V", r, c - 1) not in state.walls and ("V", r - 1, c - 1) not in state.walls
    if direction == "right":
        if c + 1 > 8:
            return False
        return ("V", r, c) not in state.walls and ("V", r - 1, c) not in state.walls
    return False


class TestShortestPath(unittest.TestCase):
    def setUp(self) -> None:
        self._real_can_step = pathfinding.can_step
        pathfinding.can_step = fake_can_step

    def tearDown(self) -> None:
        pathfinding.can_step = self._real_can_step

    def test_empty_board_player_0_path_has_nine_cells(self) -> None:
        path = pathfinding.shortest_path(FakeState(), 0)
        self.assertEqual(len(path), 9)

    def test_empty_board_player_0_starts_at_pawn_and_ends_in_row_0(self) -> None:
        path = pathfinding.shortest_path(FakeState(), 0)
        self.assertEqual(path[0], (8, 4))
        self.assertEqual(path[-1][0], 0)

    def test_empty_board_player_1_path_ends_in_row_8(self) -> None:
        path = pathfinding.shortest_path(FakeState(), 1)
        self.assertEqual(len(path), 9)
        self.assertEqual(path[0], (0, 4))
        self.assertEqual(path[-1][0], 8)

    def test_every_step_moves_exactly_one_cell_inside_the_board(self) -> None:
        path = pathfinding.shortest_path(FakeState(), 0)
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        for cell in path:
            self.assertTrue(0 <= cell[0] <= 8 and 0 <= cell[1] <= 8)

    def test_pawn_already_on_goal_row_returns_only_its_cell(self) -> None:
        state = FakeState(pos = {0: (0, 3), 1: (0, 4)})
        self.assertEqual(pathfinding.shortest_path(state, 0), [(0, 3)])

    def test_single_wall_in_front_forces_a_sidestep(self) -> None:
        state = FakeState(walls = {("H", 7, 4)})
        path = pathfinding.shortest_path(state, 0)
        self.assertEqual(len(path), 10)
        self.assertEqual(path[1], (8, 3))
        self.assertEqual(path[-1][0], 0)

    def test_barrier_with_one_gap_forces_detour_to_the_gap(self) -> None:
        walls = {("H", 3, 0), ("H", 3, 2), ("H", 3, 4), ("H", 3, 6)}
        path = pathfinding.shortest_path(FakeState(walls = walls), 0)
        self.assertEqual(len(path), 13)
        self.assertIn((4, 8), path)
        self.assertIn((3, 8), path)

    def test_pawns_are_ignored_by_the_search(self) -> None:
        state = FakeState(pos = {0: (8, 4), 1: (7, 4)})
        path = pathfinding.shortest_path(state, 0)
        self.assertEqual(len(path), 9)
        self.assertIn((7, 4), path)

    def test_fully_blocked_pawn_returns_none(self) -> None:
        state = FakeState(
            pos = {0: (8, 4), 1: (0, 0)},
            walls = {("V", 0, 0), ("H", 1, 0)},
        )
        self.assertIsNone(pathfinding.shortest_path(state, 1))

    def test_shortest_path_does_not_change_the_state(self) -> None:
        walls = frozenset({("H", 7, 4)})
        state = FakeState(walls = walls)
        pathfinding.shortest_path(state, 0)
        self.assertEqual(state.walls, walls)
        self.assertEqual(state.pos, {0: (8, 4), 1: (0, 4)})

class TestPathLenFor(unittest.TestCase):
    def setUp(self) -> None:
        self._real_can_step = pathfinding.can_step
        pathfinding.can_step = fake_can_step

    def tearDown(self) -> None:
        pathfinding.can_step = self._real_can_step

    def test_empty_board_both_players_have_length_8(self) -> None:
        self.assertEqual(pathfinding.path_len_for(FakeState(), 0), 8)
        self.assertEqual(pathfinding.path_len_for(FakeState(), 1), 8)

    def test_wall_in_front_adds_one_step(self) -> None:
        state = FakeState(walls = {("H", 7, 4)})
        self.assertEqual(pathfinding.path_len_for(state, 0), 9)

    def test_pawn_on_goal_row_has_length_0(self) -> None:
        state = FakeState(pos = {0: (0, 3), 1: (0, 4)})
        self.assertEqual(pathfinding.path_len_for(state, 0), 0)

    def test_blocked_pawn_returns_none(self) -> None:
        state = FakeState(
            pos = {0: (8, 4), 1: (0, 0)},
            walls = {("V", 0, 0), ("H", 1, 0)},
        )
        self.assertIsNone(pathfinding.path_len_for(state, 1))
class TestPathfindingSpeed(unittest.TestCase):
    def mid_game_state(self):
        walls = frozenset({("H", 4, 3), ("H", 4, 5), ("V", 5, 2), ("H", 2, 4), ("V", 3, 6), ("V", 6, 1), ("H", 6, 2)})
        return State(pos={0: (5, 4), 1: (3, 4)}, walls=walls, turn=0)

    def test_shortest_path_mid_game_board_has_path_for_both_players(self):
        s = self.mid_game_state()
        p0 = shortest_path(s, 0)
        p1 = shortest_path(s, 1)
        self.assertIsNotNone(p0)
        self.assertIsNotNone(p1)
        self.assertEqual(p0[0], (5, 4))
        self.assertEqual(p0[-1][0], 0)
        self.assertEqual(p1[-1][0], 8)

    def test_path_len_for_equals_len_of_path_minus_one(self):
        s = self.mid_game_state()
        self.assertEqual(path_len_for(s, 0), len(shortest_path(s, 0)) - 1)

    def test_shortest_path_pawn_already_on_goal_row_returns_single_cell(self):
        s = State(pos={0: (0, 4), 1: (3, 4)}, turn=0)
        self.assertEqual(shortest_path(s, 0), [(0, 4)])
        self.assertEqual(path_len_for(s, 0), 0)

    def test_shortest_path_1000_calls_under_generous_ceiling(self):
        s = self.mid_game_state()
        start = time.perf_counter()
        for _ in range(1000):
            shortest_path(s, 0)
        elapsed = time.perf_counter() - start
        print("\n1000 shortest_path calls: %.4f s (%.3f ms per call)" % (elapsed, elapsed))
        self.assertLess(elapsed, 2.0)
class TestReportExample(unittest.TestCase):
    """The blocked-wall picture in the report."""

    def test_first_wall_lengthens_the_path_to_ten(self):
        s = State(pos={0: (8, 0), 1: (0, 4)}, walls=frozenset({('H', 7, 0)}), turn=0)
        self.assertEqual(path_len_for(s, 0), 10)

    def test_second_wall_is_rejected_as_trapping_player_a(self):
        s = State(pos={0: (8, 0), 1: (0, 4)}, walls=frozenset({('H', 7, 0)}), turn=0)
        self.assertEqual(wall_error(s, ('V', 7, 1)), 'TRAPS_PLAYER_A')

    def test_both_walls_together_leave_no_path(self):
        s = State(pos={0: (8, 0), 1: (0, 4)},
                  walls=frozenset({('H', 7, 0), ('V', 7, 1)}), turn=0)
        self.assertIsNone(shortest_path(s, 0))
        self.assertIsNone(path_len_for(s, 0))

    def test_first_wall_alone_is_legal(self):
        s = State(pos={0: (8, 0), 1: (0, 4)}, turn=0)
        self.assertIsNone(wall_error(s, ('H', 7, 0)))