"""Owner: L2. Tests for shortest_path and path_len_for."""
from __future__ import annotations

import unittest
from pathlib import Path
from typing import Any

from game.board import can_step
from game.pathfinding import shortest_path

Cell = tuple[int, int]


class FakeState:
    def __init__(self, pos=None, walls=None):
        self.pos = pos if pos is not None else {0: (8, 4), 1: (0, 4)}
        self.walls = walls if walls is not None else frozenset()


def direction_of(a: Cell, b: Cell) -> str:
    return {(-1, 0): "up", (1, 0): "down", (0, -1): "left", (0, 1): "right"}[
        (b[0] - a[0], b[1] - a[1])
    ]


def assert_legal_walk(tc: unittest.TestCase, state: Any, path: list[Cell]) -> None:
    """Every hop is one orthogonal step that can_step allows."""
    for a, b in zip(path, path[1:]):
        tc.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
        tc.assertTrue(can_step(state, a, direction_of(a, b)), f"{a}->{b} blocked")


class TestShortestPath(unittest.TestCase):
    def test_empty_board_player0(self) -> None:
        state = FakeState()
        path = shortest_path(state, 0)
        assert path is not None
        self.assertEqual(len(path), 9)
        self.assertEqual(len(path) - 1, 8)
        self.assertEqual(path[0], (8, 4))
        self.assertEqual(path[-1][0], 0)
        assert_legal_walk(self, state, path)

    def test_empty_board_player1(self) -> None:
        state = FakeState()
        path = shortest_path(state, 1)
        assert path is not None
        self.assertEqual(len(path), 9)
        self.assertEqual(len(path) - 1, 8)
        self.assertEqual(path[0], (0, 4))
        self.assertEqual(path[-1][0], 8)
        assert_legal_walk(self, state, path)

    def test_start_included_off_center(self) -> None:
        state = FakeState(pos={0: (6, 2), 1: (3, 7)})
        p0 = shortest_path(state, 0)
        p1 = shortest_path(state, 1)
        assert p0 is not None and p1 is not None
        self.assertEqual(p0[0], (6, 2))
        self.assertEqual(p1[0], (3, 7))
        self.assertEqual(len(p0), 7)  # row 6 -> 0
        self.assertEqual(len(p1), 6)  # row 3 -> 8

    def test_already_on_goal_row(self) -> None:
        state = FakeState(pos={0: (0, 3), 1: (8, 5)})
        self.assertEqual(shortest_path(state, 0), [(0, 3)])
        self.assertEqual(shortest_path(state, 1), [(8, 5)])

    def test_horizontal_wall_forces_detour(self) -> None:
        # ('H', 3, 3) blocks rows 3<->4 at columns 3 and 4.
        walls = frozenset({("H", 3, 3)})
        state = FakeState(walls=walls)
        path = shortest_path(state, 0)
        assert path is not None
        self.assertEqual(len(path), 10)  # 8 forward + 1 sidestep = 9 steps
        self.assertEqual(path[-1][0], 0)
        assert_legal_walk(self, state, path)

    def test_vertical_walls_do_not_block_vertical_movement(self) -> None:
        walls = frozenset(("V", r, 3) for r in range(8))
        state = FakeState(walls=walls)
        path = shortest_path(state, 0)
        assert path is not None
        self.assertEqual(len(path), 9)
        assert_legal_walk(self, state, path)

    def test_full_barrier_returns_none(self) -> None:
        # Rows 3<->4 sealed across all 9 columns.
        walls = frozenset(("H", 3, c) for c in (0, 2, 4, 6, 7))
        state = FakeState(walls=walls)
        self.assertIsNone(shortest_path(state, 0))
        self.assertIsNone(shortest_path(state, 1))

    def test_gap_in_barrier_is_found(self) -> None:
        # Columns 0..7 sealed; column 8 is the only opening.
        walls = frozenset(("H", 3, c) for c in (0, 2, 4, 6))
        state = FakeState(walls=walls)
        path = shortest_path(state, 0)
        assert path is not None
        self.assertIn((4, 8), path)
        self.assertIn((3, 8), path)
        self.assertEqual(len(path), 13)  # 4 sideways + 8 up = 12 steps
        assert_legal_walk(self, state, path)

    def test_boxed_in_returns_none(self) -> None:
        walls = frozenset({("H", 7, 4), ("V", 7, 3), ("V", 7, 4)})
        self.assertIsNone(shortest_path(FakeState(walls=walls), 0))

    def test_pawns_are_ignored(self) -> None:
        state = FakeState(pos={0: (8, 4), 1: (7, 4)})
        path = shortest_path(state, 0)
        assert path is not None
        self.assertEqual(len(path), 9)
        self.assertIn((7, 4), path)

    def test_no_ai_or_ui_imports(self) -> None:
        src = (
            Path(__file__).resolve().parent.parent / "game" / "pathfinding.py"
        ).read_text(encoding="utf-8")
        for banned in ("import ai", "from ai", "import ui", "from ui"):
            self.assertNotIn(banned, src)


if __name__ == "__main__":
    unittest.main()
