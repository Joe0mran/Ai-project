"""Owner: G2. Integration test: plays whole games through Game with every module real (L1, L2, L3, L4, G2)."""
# Run using: python -m unittest tests.test_integration

import unittest
import game.controller as controller
from game.board import State
from game.controller import Game, ERROR_MESSAGES
from game.pathfinding import shortest_path
from ai.minimax import SearchStats

MAX_ROUNDS = 150  # one round = one human move + one AI move


def greedy_human_move(game):
    """Step along the shortest path to row 0; if a pawn is in the way, take the first highlighted cell."""
    path = shortest_path(game.state, 0)
    options = game.highlights()
    if path is not None and len(path) > 1 and path[1] in options:
        return ("move", path[1])
    return ("move", options[0])


class TestFullGame(unittest.TestCase):
    def setUp(self):
        self._real_delay = controller.AI_MIN_DELAY
        self._real_depth = controller.DEFAULT_DEPTH
        controller.AI_MIN_DELAY = 0      # no artificial pause, so the test is fast
        controller.DEFAULT_DEPTH = 1     # shallow search, so the test is fast

    def tearDown(self):
        controller.AI_MIN_DELAY = self._real_delay
        controller.DEFAULT_DEPTH = self._real_depth

    def test_a_whole_game_is_played_to_the_end(self):
        game = Game()
        rounds = 0
        wall_tried = False
        while not game.is_over() and rounds < MAX_ROUNDS:
            rounds += 1
            before = game.state

            # On the third round the human also tries one wall, far from both pawns.
            if rounds == 3 and not wall_tried:
                wall_tried = True
                wall = ("wall", ("H", 3, 0))
                expected = game.check_move(wall)
                actual = game.on_human_move(wall)
                self.assertEqual(expected, actual)
                if actual[0]:
                    self.assertIn(("H", 3, 0), game.state.walls)
                    self.assertEqual(game.state.walls_left[0], before.walls_left[0] - 1)
                    self.assertEqual(game.state.turn, 1)
                else:
                    self.assertIn(actual[1], ERROR_MESSAGES.values())
                    self.assertIs(game.state, before)
                    continue
            else:
                move = greedy_human_move(game)
                expected = game.check_move(move)
                self.assertEqual(expected, (True, ""))
                self.assertEqual(game.on_human_move(move), (True, ""))

            # The old State was not changed, and the turn passed to the AI.
            self.assertIsNot(game.state, before)
            self.assertEqual(before.turn, 0)
            if game.is_over():
                break
            self.assertEqual(game.state.turn, 1)

            # The AI answers as a separate step.
            ai_before = game.state
            move, stats = game.ai_move()
            self.assertIsNotNone(move)
            self.assertIn(move[0], ("move", "wall"))
            self.assertIsInstance(stats, SearchStats)
            self.assertGreater(stats.nodes, 0)
            self.assertIsNot(game.state, ai_before)
            self.assertEqual(ai_before.turn, 1)
            if not game.is_over():
                self.assertEqual(game.state.turn, 0)

            # Rules that must hold in every position.
            for player in (0, 1):
                self.assertGreaterEqual(game.state.walls_left[player], 0)
                self.assertIsNotNone(shortest_path(game.state, player))

        self.assertTrue(game.is_over(), "the game did not finish in %d rounds" % MAX_ROUNDS)
        self.assertIn(game.state.winner(), (0, 1))

    def test_the_ai_never_moves_after_the_human_wins(self):
        state = State(pos = {0: (1, 4), 1: (3, 0)})
        game = Game(state = state)
        self.assertEqual(game.on_human_move(("move", (0, 4))), (True, ""))
        self.assertTrue(game.is_over())
        self.assertEqual(game.state.winner(), 0)
        after_win = game.state
        move, _ = game.ai_move()
        self.assertIsNone(move)
        self.assertIs(game.state, after_win)

    def test_the_human_cannot_move_twice_in_a_row(self):
        game = Game()
        self.assertEqual(game.on_human_move(("move", (7, 4))), (True, ""))
        accepted, msg = game.on_human_move(("move", (6, 4)))
        self.assertFalse(accepted)
        self.assertEqual(msg, "That move isn't allowed.")
        self.assertEqual(game.state.pos[0], (7, 4))

    def test_reset_starts_a_fresh_game_after_playing(self):
        game = Game()
        game.on_human_move(("move", (7, 4)))
        game.ai_move()
        game.reset()
        self.assertEqual(game.state.pos, {0: (8, 4), 1: (0, 4)})
        self.assertEqual(game.state.turn, 0)
        self.assertEqual(game.state.walls, frozenset())


if __name__ == "__main__":
    unittest.main()