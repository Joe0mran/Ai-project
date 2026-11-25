"""Owner: L1. Tests for State, can_step, apply, pawn_moves, legal_moves."""
import unittest

from game.board import START, WALLS_PER_PLAYER, State, apply, can_step
from game.rules import legal_moves, pawn_moves, wall_error

class TestState(unittest.TestCase):
    def test_start_position(self) -> None:
        s = State()
        self.assertEqual(s.pos, dict(START))
        self.assertEqual(s.walls, frozenset())
        self.assertEqual(s.walls_left, {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER})
        self.assertEqual(s.turn, 0)

    def test_custom_positions_keep_other_defaults(self) -> None:
        s = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertEqual(s.pos, {0: (8, 4), 1: (7, 4)})
        self.assertEqual(s.walls, frozenset())
        self.assertEqual(s.walls_left, {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER})
        self.assertEqual(s.turn, 0)

    def test_custom_walls_and_turn(self) -> None:
        s = State(walls=frozenset({("H", 6, 4)}), turn=0)
        self.assertEqual(s.walls, frozenset({("H", 6, 4)}))
        self.assertEqual(s.pos, dict(START))
        self.assertEqual(s.turn, 0)

    def test_custom_walls_left(self) -> None:
        s = State(walls_left={0: 0, 1: 10})
        self.assertEqual(s.walls_left, {0: 0, 1: 10})
        self.assertEqual(s.pos, dict(START))

    def test_turn_can_be_one(self) -> None:
        s = State(turn=1)
        self.assertEqual(s.turn, 1)
        self.assertEqual(s.pos, dict(START))

    def test_constructor_copies_pos_dict(self) -> None:
        pos = {0: (8, 4), 1: (0, 4)}
        s = State(pos=pos)
        pos[0] = (0, 0)
        self.assertEqual(s.pos[0], (8, 4))

    def test_constructor_copies_walls_left_dict(self) -> None:
        walls_left = {0: 10, 1: 10}
        s = State(walls_left=walls_left)
        walls_left[0] = 0
        self.assertEqual(s.walls_left[0], 10)


class TestCanStep(unittest.TestCase):
    def test_down_from_bottom_edge_is_false(self) -> None:
        self.assertFalse(can_step(State(), (8, 4), "down"))

    def test_up_from_start_is_true(self) -> None:
        self.assertTrue(can_step(State(), (8, 4), "up"))

    def test_all_board_edges_block(self) -> None:
        s = State()
        self.assertFalse(can_step(s, (0, 4), "up"))
        self.assertFalse(can_step(s, (8, 4), "down"))
        self.assertFalse(can_step(s, (4, 0), "left"))
        self.assertFalse(can_step(s, (4, 8), "right"))

    def test_middle_cell_all_directions_open(self) -> None:
        s = State()
        for direction in ("up", "down", "left", "right"):
            self.assertTrue(can_step(s, (4, 4), direction))

    def test_horizontal_wall_blocks_down(self) -> None:
        s = State(walls=frozenset({("H", 7, 4)}))
        self.assertFalse(can_step(s, (7, 4), "down"))
        self.assertFalse(can_step(s, (7, 5), "down"))
        self.assertTrue(can_step(s, (7, 3), "down"))

    def test_horizontal_wall_blocks_up_from_below(self) -> None:
        s = State(walls=frozenset({("H", 7, 4)}))
        self.assertFalse(can_step(s, (8, 4), "up"))
        self.assertFalse(can_step(s, (8, 5), "up"))
        self.assertTrue(can_step(s, (8, 3), "up"))

    def test_vertical_wall_blocks_right(self) -> None:
        s = State(walls=frozenset({("V", 7, 4)}))
        self.assertFalse(can_step(s, (7, 4), "right"))
        self.assertFalse(can_step(s, (8, 4), "right"))
        self.assertTrue(can_step(s, (7, 5), "right"))

    def test_vertical_wall_blocks_left_from_right(self) -> None:
        s = State(walls=frozenset({("V", 7, 4)}))
        self.assertFalse(can_step(s, (7, 5), "left"))
        self.assertFalse(can_step(s, (8, 5), "left"))
        self.assertTrue(can_step(s, (7, 6), "left"))

    def test_ignores_pawns(self) -> None:
        s = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertTrue(can_step(s, (8, 4), "up"))

    def test_unknown_direction_raises(self) -> None:
        with self.assertRaises(ValueError):
            can_step(State(), (4, 4), "diagonal")


class TestWinner(unittest.TestCase):
    def test_no_winner_at_start(self) -> None:
        self.assertIsNone(State().winner())

    def test_player0_wins_on_row0(self) -> None:
        s = State(pos={0: (0, 4), 1: (4, 4)})
        self.assertEqual(s.winner(), 0)

    def test_player1_wins_on_row8(self) -> None:
        s = State(pos={0: (4, 4), 1: (8, 4)})
        self.assertEqual(s.winner(), 1)

    def test_player0_not_winner_on_row1(self) -> None:
        s = State(pos={0: (1, 4), 1: (4, 4)})
        self.assertIsNone(s.winner())

    def test_player1_not_winner_on_row7(self) -> None:
        s = State(pos={0: (4, 4), 1: (7, 4)})
        self.assertIsNone(s.winner())

    def test_winner_ignores_turn(self) -> None:
        s = State(pos={0: (0, 4), 1: (4, 4)}, turn=1)
        self.assertEqual(s.winner(), 0)


class TestApply(unittest.TestCase):
    def test_apply_pawn_move_moves_the_pawn(self) -> None:
        s = State()
        s2 = apply(s, ("move", (7, 4)))
        self.assertEqual(s2.pos[0], (7, 4))
        self.assertEqual(s2.pos[1], (0, 4))
        self.assertEqual(s2.turn, 1)

    def test_apply_pawn_move_flips_turn(self) -> None:
        s = State(turn=1)
        s2 = apply(s, ("move", (1, 4)))
        self.assertEqual(s2.pos[1], (1, 4))
        self.assertEqual(s2.turn, 0)

    def test_apply_returns_new_state(self) -> None:
        s = State()
        s2 = apply(s, ("move", (7, 4)))
        self.assertIsNot(s2, s)
        self.assertEqual(s.pos[0], (8, 4))
        self.assertEqual(s.turn, 0)
        self.assertEqual(s2.pos[0], (7, 4))

    def test_apply_keeps_walls_and_walls_left(self) -> None:
        s = State(walls=frozenset({("H", 6, 4)}), walls_left={0: 9, 1: 10})
        s2 = apply(s, ("move", (7, 4)))
        self.assertEqual(s2.walls, frozenset({("H", 6, 4)}))
        self.assertEqual(s2.walls_left, {0: 9, 1: 10})

    def test_apply_does_not_change_other_pawn(self) -> None:
        s = State(pos={0: (8, 4), 1: (3, 3)})
        s2 = apply(s, ("move", (7, 4)))
        self.assertEqual(s2.pos[1], (3, 3))

    def test_apply_wall_adds_wall_and_reduces_walls_left(self) -> None:
        s = State()
        s2 = apply(s, ("wall", ("H", 6, 4)))
        self.assertEqual(s2.walls, frozenset({("H", 6, 4)}))
        self.assertEqual(s2.walls_left, {0: 9, 1: 10})
        self.assertEqual(s2.turn, 1)
        self.assertEqual(s2.pos, dict(START))

    def test_apply_wall_does_not_mutate_old_state(self) -> None:
        s = State()
        s2 = apply(s, ("wall", ("H", 6, 4)))
        self.assertEqual(s.walls, frozenset())
        self.assertEqual(s.walls_left, {0: 10, 1: 10})
        self.assertEqual(s.turn, 0)
        self.assertIsNot(s2, s)

    def test_apply_wall_is_seen_by_can_step_horizontal(self) -> None:
        s2 = apply(State(), ("wall", ("H", 7, 4)))
        self.assertFalse(can_step(s2, (7, 4), "down"))
        self.assertFalse(can_step(s2, (7, 5), "down"))
        self.assertFalse(can_step(s2, (8, 4), "up"))
        self.assertFalse(can_step(s2, (8, 5), "up"))
        self.assertTrue(can_step(s2, (7, 3), "down"))
        self.assertTrue(can_step(s2, (8, 3), "up"))

    def test_apply_wall_is_seen_by_can_step_vertical(self) -> None:
        s2 = apply(State(), ("wall", ("V", 7, 4)))
        self.assertFalse(can_step(s2, (7, 4), "right"))
        self.assertFalse(can_step(s2, (8, 4), "right"))
        self.assertFalse(can_step(s2, (7, 5), "left"))
        self.assertFalse(can_step(s2, (8, 5), "left"))
        self.assertTrue(can_step(s2, (7, 5), "right"))

    def test_apply_wall_by_player_one_reduces_only_theirs(self) -> None:
        s = State(turn=1)
        s2 = apply(s, ("wall", ("V", 6, 4)))
        self.assertEqual(s2.walls_left, {0: 10, 1: 9})
        self.assertEqual(s2.turn, 0)
        self.assertEqual(s2.pos, dict(START))

    def test_apply_jump_move_is_just_a_pawn_move(self) -> None:
        s = State(pos={0: (8, 4), 1: (7, 4)})
        s2 = apply(s, ("move", (6, 4)))
        self.assertEqual(s2.pos[0], (6, 4))
        self.assertEqual(s2.turn, 1)

    def test_apply_winning_move(self) -> None:
        s = State(pos={0: (1, 4), 1: (4, 4)})
        s2 = apply(s, ("move", (0, 4)))
        self.assertEqual(s2.winner(), 0)

class TestPawnMoves(unittest.TestCase):
    def test_start_position_has_three_moves(self) -> None:
        self.assertEqual(set(pawn_moves(State())), {(7, 4), (8, 3), (8, 5)})

    def test_middle_cell_has_four_moves(self) -> None:
        s = State(pos={0: (4, 4), 1: (0, 4)})
        self.assertEqual(set(pawn_moves(s)), {(3, 4), (5, 4), (4, 3), (4, 5)})

    def test_player_one_start_has_three_moves(self) -> None:
        s = State(turn=1)
        self.assertEqual(set(pawn_moves(s)), {(1, 4), (0, 3), (0, 5)})

    def test_returns_a_list(self) -> None:
        self.assertIsInstance(pawn_moves(State()), list)

    def test_wall_blocks_a_step(self) -> None:
        s = State(walls=frozenset({("H", 7, 4)}))
        self.assertEqual(set(pawn_moves(s)), {(8, 3), (8, 5)})

    def test_corner_has_two_moves(self) -> None:
        s = State(pos={0: (0, 0), 1: (8, 8)})
        self.assertEqual(set(pawn_moves(s)), {(1, 0), (0, 1)})

    def test_does_not_step_onto_opponent(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertEqual(set(pawn_moves(state)), {(6, 4), (8, 3), (8, 5)})

class TestLegalMoves(unittest.TestCase):

    def test_start_position_has_131_moves(self) -> None:
        """Start position has 3 pawn moves and 128 wall moves."""
        self.assertEqual(len(legal_moves(State())), 131)

    def test_moves_use_tagged_tuple_format(self) -> None:
        """Pawn moves are ('move', cell) and walls are ('wall', wall)."""
        moves = legal_moves(State())
        self.assertIn(("move", (7, 4)), moves)
        self.assertIn(("move", (8, 3)), moves)
        self.assertIn(("move", (8, 5)), moves)
        self.assertIn(("wall", ("H", 0, 0)), moves)
        self.assertIn(("wall", ("V", 7, 7)), moves)
        for move in moves:
            self.assertIn(move[0], ("move", "wall"))

    def test_diagonal_pawn_moves_included(self) -> None:
        """Diagonal jumps from pawn_moves appear as ('move', cell)."""
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({("H", 6, 4)}))
        moves = legal_moves(state)
        self.assertIn(("move", (7, 3)), moves)
        self.assertIn(("move", (7, 5)), moves)

    def test_no_wall_moves_when_no_walls_left(self) -> None:
        """A player with no walls left gets only pawn moves."""
        state = State(walls_left={0: 0, 1: 10})
        moves = legal_moves(state)
        self.assertEqual(len(moves), 3)
        for move in moves:
            self.assertEqual(move[0], "move")

    def test_overlapping_wall_not_included(self) -> None:
        """Walls that overlap or cross an existing wall are not listed."""
        state = State(walls=frozenset({("H", 7, 4)}))
        moves = legal_moves(state)
        self.assertNotIn(("wall", ("H", 7, 4)), moves)
        self.assertNotIn(("wall", ("H", 7, 3)), moves)
        self.assertNotIn(("wall", ("H", 7, 5)), moves)
        self.assertNotIn(("wall", ("V", 7, 4)), moves)
        self.assertIn(("wall", ("H", 0, 0)), moves)

    def test_every_returned_move_is_legal(self) -> None:
        """Every returned move is legal in the state it came from."""
        state = State(walls=frozenset({("H", 7, 4), ("V", 0, 4)}))
        for move in legal_moves(state):
            if move[0] == "move":
                self.assertIn(move[1], pawn_moves(state))
            else:
                self.assertIsNone(wall_error(state, move[1]))

    def test_does_not_change_the_state(self) -> None:
        """legal_moves does not change the state."""
        state = State(walls=frozenset({("H", 7, 4)}), walls_left={0: 5, 1: 10})
        pos = dict(state.pos)
        walls = state.walls
        walls_left = dict(state.walls_left)
        turn = state.turn
        legal_moves(state)
        self.assertEqual(state.pos, pos)
        self.assertEqual(state.walls, walls)
        self.assertEqual(state.walls_left, walls_left)
        self.assertEqual(state.turn, turn)

        
class TestStraightJump(unittest.TestCase):
    def test_jump_up_over_adjacent_opponent(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertEqual(set(pawn_moves(state)), {(6, 4), (8, 3), (8, 5)})

    def test_jump_blocked_by_wall_between_players(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({('H', 7, 4)}))
        self.assertEqual(set(pawn_moves(state)), {(8, 3), (8, 5)})

    def test_jump_blocked_by_wall_behind_opponent(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({('H', 6, 4)}))
        self.assertEqual(set(pawn_moves(state)), {(8, 3), (8, 5), (7, 3), (7, 5)})

    def test_jump_right_over_adjacent_opponent(self) -> None:
        state = State(pos={0: (4, 4), 1: (4, 5)})
        self.assertEqual(set(pawn_moves(state)), {(3, 4), (5, 4), (4, 3), (4, 6)})

    def test_no_jump_when_opponent_on_board_edge(self) -> None:
        state = State(pos={0: (1, 4), 1: (0, 4)})
        self.assertEqual(set(pawn_moves(state)), {(2, 4), (1, 3), (1, 5), (0, 3), (0, 5)})

    def test_jump_for_player_one(self) -> None:
        state = State(pos={0: (1, 4), 1: (2, 4)}, turn=1)
        self.assertEqual(set(pawn_moves(state)), {(0, 4), (3, 4), (2, 3), (2, 5)})


class TestDiagonalJump(unittest.TestCase):
    def test_guide_diagonal_example(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({('H', 6, 4)}))
        self.assertEqual(set(pawn_moves(state)), {(8, 3), (8, 5), (7, 3), (7, 5)})

    def test_straight_jump_still_works(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)})
        self.assertEqual(set(pawn_moves(state)), {(6, 4), (8, 3), (8, 5)})

    def test_one_diagonal_blocked_by_wall(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({('H', 6, 4), ('V', 6, 3)}))
        self.assertEqual(set(pawn_moves(state)), {(8, 3), (8, 5), (7, 5)})

    def test_diagonal_horizontal_player_one(self) -> None:
        state = State(pos={0: (4, 5), 1: (4, 4)}, walls=frozenset({('V', 4, 5)}), turn=1)
        self.assertEqual(set(pawn_moves(state)), {(3, 4), (5, 4), (4, 3), (3, 5), (5, 5)})

    def test_opponent_on_edge_gives_diagonals(self) -> None:
        state = State(pos={0: (1, 4), 1: (0, 4)})
        self.assertEqual(set(pawn_moves(state)), {(2, 4), (1, 3), (1, 5), (0, 3), (0, 5)})

    def test_both_diagonals_blocked(self) -> None:
        state = State(pos={0: (8, 4), 1: (7, 4)}, walls=frozenset({('H', 6, 4), ('V', 6, 3), ('V', 6, 4)}))
        self.assertEqual(set(pawn_moves(state)), {(8, 3), (8, 5)})

    def test_no_diagonal_when_no_opponent_adjacent(self) -> None:
        state = State(pos={0: (8, 4), 1: (0, 4)})
        self.assertEqual(set(pawn_moves(state)), {(7, 4), (8, 3), (8, 5)})
