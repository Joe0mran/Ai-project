"""Owner: L1. Tests for State, can_step, apply, pawn_moves, legal_moves."""
import unittest

from game.board import START, WALLS_PER_PLAYER, State, can_step


class TestState(unittest.TestCase):
    def test_start_position(self):
        s = State()
        self.assertEqual(s.pos, dict(START))
        self.assertEqual(s.walls, frozenset())
        self.assertEqual(s.walls_left, {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER})
        self.assertEqual(s.turn, 0)

    def test_custom_positions_keep_other_defaults(self):
        s = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertEqual(s.pos, {0: (8, 4), 1: (7, 4)})
        self.assertEqual(s.walls, frozenset())
        self.assertEqual(s.walls_left, {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER})
        self.assertEqual(s.turn, 0)

    def test_custom_walls_and_turn(self):
        s = State(walls=frozenset({("H", 6, 4)}), turn=0)
        self.assertEqual(s.walls, frozenset({("H", 6, 4)}))
        self.assertEqual(s.pos, dict(START))
        self.assertEqual(s.turn, 0)

    def test_custom_walls_left(self):
        s = State(walls_left={0: 0, 1: 10})
        self.assertEqual(s.walls_left, {0: 0, 1: 10})
        self.assertEqual(s.pos, dict(START))

    def test_turn_can_be_one(self):
        s = State(turn=1)
        self.assertEqual(s.turn, 1)
        self.assertEqual(s.pos, dict(START))

    def test_constructor_copies_pos_dict(self):
        pos = {0: (8, 4), 1: (0, 4)}
        s = State(pos=pos)
        pos[0] = (0, 0)
        self.assertEqual(s.pos[0], (8, 4))

    def test_constructor_copies_walls_left_dict(self):
        walls_left = {0: 10, 1: 10}
        s = State(walls_left=walls_left)
        walls_left[0] = 0
        self.assertEqual(s.walls_left[0], 10)


class TestCanStep(unittest.TestCase):
    def test_down_from_bottom_edge_is_false(self):
        self.assertFalse(can_step(State(), (8, 4), "down"))

    def test_up_from_start_is_true(self):
        self.assertTrue(can_step(State(), (8, 4), "up"))

    def test_all_board_edges_block(self):
        s = State()
        self.assertFalse(can_step(s, (0, 4), "up"))
        self.assertFalse(can_step(s, (8, 4), "down"))
        self.assertFalse(can_step(s, (4, 0), "left"))
        self.assertFalse(can_step(s, (4, 8), "right"))

    def test_middle_cell_all_directions_open(self):
        s = State()
        for direction in ("up", "down", "left", "right"):
            self.assertTrue(can_step(s, (4, 4), direction))

    def test_horizontal_wall_blocks_down(self):
        s = State(walls=frozenset({("H", 7, 4)}))
        self.assertFalse(can_step(s, (7, 4), "down"))
        self.assertFalse(can_step(s, (7, 5), "down"))
        self.assertTrue(can_step(s, (7, 3), "down"))

    def test_horizontal_wall_blocks_up_from_below(self):
        s = State(walls=frozenset({("H", 7, 4)}))
        self.assertFalse(can_step(s, (8, 4), "up"))
        self.assertFalse(can_step(s, (8, 5), "up"))
        self.assertTrue(can_step(s, (8, 3), "up"))

    def test_vertical_wall_blocks_right(self):
        s = State(walls=frozenset({("V", 7, 4)}))
        self.assertFalse(can_step(s, (7, 4), "right"))
        self.assertFalse(can_step(s, (8, 4), "right"))
        self.assertTrue(can_step(s, (7, 5), "right"))

    def test_vertical_wall_blocks_left_from_right(self):
        s = State(walls=frozenset({("V", 7, 4)}))
        self.assertFalse(can_step(s, (7, 5), "left"))
        self.assertFalse(can_step(s, (8, 5), "left"))
        self.assertTrue(can_step(s, (7, 6), "left"))

    def test_ignores_pawns(self):
        s = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertTrue(can_step(s, (8, 4), "up"))

    def test_unknown_direction_raises(self):
        with self.assertRaises(ValueError):
            can_step(State(), (4, 4), "diagonal")
