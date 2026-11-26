import random
import unittest
from game.board import State, apply
from game.pathfinding import shortest_path
from game.rules import wall_error
from game.controller import Game


def blocked_edges(wall) -> frozenset:
    """Return the two cell-to-cell edges a wall blocks (independent geometric check)."""
    orientation, r, c = wall
    if orientation == 'H':
        return frozenset({((r, c), (r + 1, c)), ((r, c + 1), (r + 1, c + 1))})
    return frozenset({((r, c), (r, c + 1)), ((r + 1, c), (r + 1, c + 1))})


class TestWallErrorOutOfRange(unittest.TestCase):
    def test_row_too_big_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('H', 8, 0)), 'OUT_OF_RANGE')

    def test_col_too_big_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('V', 0, 8)), 'OUT_OF_RANGE')

    def test_negative_index_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('V', -1, 0)), 'OUT_OF_RANGE')
        self.assertEqual(wall_error(State(), ('H', 0, -1)), 'OUT_OF_RANGE')

    def test_bad_orientation_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('X', 0, 0)), 'OUT_OF_RANGE')

    def test_boundary_slots_are_legal(self):
        for wall in (('H', 0, 0), ('H', 7, 7), ('V', 0, 0), ('V', 7, 7)):
            self.assertIsNone(wall_error(State(), wall))
    def test_wall_error_float_coordinate_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('H', 1.5, 2)), 'OUT_OF_RANGE')

    def test_wall_error_string_coordinate_is_out_of_range(self):
        self.assertEqual(wall_error(State(), ('H', 'a', 2)), 'OUT_OF_RANGE')


class TestWallErrorNoWallsLeft(unittest.TestCase):
    def test_player_with_no_walls_gets_no_walls_left(self):
        state = State(walls_left={0: 0, 1: 10}, turn=0)
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'NO_WALLS_LEFT')

    def test_other_players_empty_hand_does_not_matter(self):
        state = State(walls_left={0: 0, 1: 10}, turn=1)
        self.assertIsNone(wall_error(state, ('H', 3, 3)))

    def test_out_of_range_beats_no_walls_left(self):
        state = State(walls_left={0: 0, 1: 10}, turn=0)
        self.assertEqual(wall_error(state, ('H', 8, 0)), 'OUT_OF_RANGE')


class TestWallErrorOverlaps(unittest.TestCase):
    def test_same_wall_twice_overlaps(self):
        state = State(walls=frozenset({('H', 3, 3)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'OVERLAPS')
        state = State(walls=frozenset({('V', 3, 3)}))
        self.assertEqual(wall_error(state, ('V', 3, 3)), 'OVERLAPS')

    def test_horizontal_left_neighbour_overlaps(self):
        state = State(walls=frozenset({('H', 3, 2)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'OVERLAPS')

    def test_horizontal_right_neighbour_overlaps(self):
        state = State(walls=frozenset({('H', 3, 4)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'OVERLAPS')

    def test_vertical_upper_neighbour_overlaps(self):
        state = State(walls=frozenset({('V', 2, 3)}))
        self.assertEqual(wall_error(state, ('V', 3, 3)), 'OVERLAPS')

    def test_vertical_lower_neighbour_overlaps(self):
        state = State(walls=frozenset({('V', 4, 3)}))
        self.assertEqual(wall_error(state, ('V', 3, 3)), 'OVERLAPS')

    def test_walls_with_one_slot_gap_do_not_overlap(self):
        state = State(walls=frozenset({('H', 3, 5), ('V', 5, 3)}))
        self.assertIsNone(wall_error(state, ('H', 3, 3)))
        self.assertIsNone(wall_error(state, ('V', 3, 3)))

    def test_overlaps_is_reported_before_crosses(self):
        state = State(walls=frozenset({('H', 3, 4), ('V', 3, 3)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'OVERLAPS')


class TestWallErrorCrosses(unittest.TestCase):
    def test_horizontal_crossing_vertical(self):
        state = State(walls=frozenset({('V', 3, 3)}))
        self.assertEqual(wall_error(state, ('H', 3, 3)), 'CROSSES')

    def test_vertical_crossing_horizontal(self):
        state = State(walls=frozenset({('H', 3, 3)}))
        self.assertEqual(wall_error(state, ('V', 3, 3)), 'CROSSES')

    def test_different_centre_is_not_a_cross(self):
        state = State(walls=frozenset({('V', 3, 2)}))
        self.assertIsNone(wall_error(state, ('H', 3, 3)))


class TestWallErrorTraps(unittest.TestCase):
    def test_pawns_do_not_count_as_blockers(self):
        state = State(pos={0: (8, 4), 1: (7, 4)}, turn=0)
        self.assertIsNone(wall_error(state, ('H', 6, 4)))

    def test_player_a_is_reported_before_player_b(self):
        state = State(pos={0: (8, 0), 1: (0, 0)},
                      walls=frozenset({('H', 7, 0), ('H', 0, 0), ('V', 0, 1)}), turn=0)
        self.assertEqual(wall_error(state, ('V', 7, 1)), 'TRAPS_PLAYER_A')
    def test_wall_that_traps_player_a(self):
        state = State(pos={0: (8, 0), 1: (0, 4)}, walls=frozenset({('H', 7, 0)}), turn=0)
        self.assertEqual(wall_error(state, ('V', 7, 1)), 'TRAPS_PLAYER_A')

    def test_wall_that_traps_player_b(self):
        state = State(pos={0: (8, 4), 1: (0, 0)}, walls=frozenset({('H', 0, 0)}), turn=0)
        self.assertEqual(wall_error(state, ('V', 0, 1)), 'TRAPS_PLAYER_B')

    def test_wall_that_leaves_a_path_is_legal(self):
        state = State(pos={0: (8, 0), 1: (0, 4)}, walls=frozenset({('H', 7, 0)}), turn=0)
        self.assertIsNone(wall_error(state, ('V', 7, 2)))


class TestWallErrorPurity(unittest.TestCase):
    def test_wall_error_does_not_change_the_state(self):
        state = State(walls=frozenset({('H', 3, 3)}))
        before = (dict(state.pos), state.walls, dict(state.walls_left), state.turn)
        for wall in (('H', 3, 3), ('V', 3, 3), ('V', 0, 0), ('H', 9, 9)):
            wall_error(state, wall)
        after = (dict(state.pos), state.walls, dict(state.walls_left), state.turn)
        self.assertEqual(before, after)

<<<<<<<<< Temporary merge branch 1

class TestWallErrorRandomGames(unittest.TestCase):
    def check_wall(self, state, wall, error):
        """Compare wall_error with an independent geometric check."""
        orientation, r, c = wall
        if orientation not in ('H', 'V') or not (0 <= r <= 7) or not (0 <= c <= 7):
            self.assertEqual(error, 'OUT_OF_RANGE', wall)
            return
        if state.walls_left[state.turn] == 0:
            self.assertEqual(error, 'NO_WALLS_LEFT', wall)
            return
        for placed in state.walls:
            if placed[0] == orientation and blocked_edges(placed) & blocked_edges(wall):
                self.assertEqual(error, 'OVERLAPS', wall)
                return
        other = 'V' if orientation == 'H' else 'H'
        if (other, r, c) in state.walls:
            self.assertEqual(error, 'CROSSES', wall)
            return
        after = apply(state, ('wall', wall))
        if shortest_path(after, 0) is None:
            self.assertEqual(error, 'TRAPS_PLAYER_A', wall)
            return
        if shortest_path(after, 1) is None:
            self.assertEqual(error, 'TRAPS_PLAYER_B', wall)
            return
        self.assertIsNone(error, wall)

    def test_random_games_agree_with_geometry_and_keep_paths_open(self):
        for seed in range(10):
            rng = random.Random(seed)
            state = State()
            for _ in range(80):
                if state.winner() is not None:
                    break
                if rng.random() < 0.7:
                    wall = (rng.choice('HV'), rng.randint(-1, 8), rng.randint(-1, 8))
                    error = wall_error(state, wall)
                    self.check_wall(state, wall, error)
                    if error is None:
                        state = apply(state, ('wall', wall))
                        self.assertIsNotNone(shortest_path(state, 0))
                        self.assertIsNotNone(shortest_path(state, 1))
                        continue
                step = shortest_path(state, state.turn)[1]
                if step != state.pos[1 - state.turn]:
                    state = apply(state, ('move', step))

MESSAGES = {
    'OUT_OF_RANGE': "Walls must be placed inside the board.",
    'OVERLAPS': "That wall overlaps another wall.",
    'CROSSES': "That wall crosses another wall.",
    'NO_WALLS_LEFT': "You have no walls left.",
    'TRAPS_PLAYER_A': "That wall would completely block player A.",
    'TRAPS_PLAYER_B': "That wall would completely block player B.",
}


class TestMessagesOnScreen(unittest.TestCase):
    """Contract section 7: Game.check_move returns the exact GUI text."""

    def check(self, state, wall, code):
        game = Game()
        game.state = state
        accepted, message = game.check_move(('wall', wall))
        self.assertFalse(accepted)
        self.assertEqual(message, MESSAGES[code])

    def test_message_out_of_range(self):
        self.check(State(), ('H', 8, 0), 'OUT_OF_RANGE')

    def test_message_overlaps(self):
        self.check(State(walls=frozenset({('H', 3, 3)})), ('H', 3, 3), 'OVERLAPS')

    def test_message_crosses(self):
        self.check(State(walls=frozenset({('V', 3, 3)})), ('H', 3, 3), 'CROSSES')

    def test_message_no_walls_left(self):
        self.check(State(walls_left={0: 0, 1: 10}), ('H', 3, 3), 'NO_WALLS_LEFT')

    def test_message_traps_player_a(self):
        state = State(pos={0: (8, 0), 1: (0, 4)}, walls=frozenset({('H', 7, 0)}), turn=0)
        self.check(state, ('V', 7, 1), 'TRAPS_PLAYER_A')

    def test_message_traps_player_b(self):
        state = State(pos={0: (8, 4), 1: (0, 0)}, walls=frozenset({('H', 0, 0)}), turn=0)
        self.check(state, ('V', 0, 1), 'TRAPS_PLAYER_B')

    def test_check_move_never_changes_state(self):
        game = Game()
        before = game.state
        game.check_move(('wall', ('H', 3, 3)))
        self.assertIs(game.state, before)

if __name__ == '__main__':
    unittest.main()
        
