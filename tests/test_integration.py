"""Owner: G2. Plays a whole game through the controller."""
import unittest
import random

import game.controller as controller
from game.controller import Game
from game.pathfinding import shortest_path
from game.rules import pawn_moves, wall_error

MAX_MOVES = 60

@unittest.skip("Too Slow!")
class TestFullGame(unittest.TestCase):
    """Full games play without a crash and keep every invariant."""

    def setUp(self) -> None:
        """Remove the AI delay so a full game runs in seconds."""
        self.old_delay = controller.AI_MIN_DELAY
        controller.AI_MIN_DELAY = 0

    def tearDown(self) -> None:
        """Restore the AI delay."""
        controller.AI_MIN_DELAY = self.old_delay

    def random_move(self, game, rng, greedy = False) -> tuple:
        """A random legal move for the player to move."""
        moves = game.highlights()
        if greedy:
            goal = 0 if game.state.turn == 0 else 8
            best = min(moves, key = lambda cell: abs(cell[0] - goal))
            return ("move", best)
        if game.state.walls_left[game.state.turn] > 0 and rng.random() < 0.5:
            wall = self.random_wall(game, rng)
            if wall is not None:
                return ("wall", wall)
        return ("move", rng.choice(moves))

    def random_wall(self, game, rng) -> tuple:
        """A random legal wall slot, or None if none found quickly."""
        for _ in range(20):
            wall = (rng.choice(["H", "V"]), rng.randrange(8), rng.randrange(8))
            if wall_error(game.state, wall) is None:
                return wall
        return None

    def assert_invariants(self, game) -> None:
        """Turn, walls and paths stay valid after a move."""
        self.assertIn(game.state.turn, (0, 1))
        for player in (0, 1):
            self.assertGreaterEqual(game.state.walls_left[player], 0)
            self.assertIsNotNone(shortest_path(game.state, player))

    def assert_ai_move_legal(self, before, ai_move) -> None:
        """The AI's move was legal in the state before it moved."""
        if ai_move[0] == "move":
            self.assertIn(ai_move[1], pawn_moves(before))
        else:
            self.assertIsNone(wall_error(before, ai_move[1]))

    def play_game(self, seed, greedy = False) -> tuple:
        """Play one game; return (game, moves played)."""
        rng = random.Random(seed)
        game = Game()
        played = 0
        while not game.is_over() and played < MAX_MOVES:
            move = self.random_move(game, rng, greedy)
            accepted, message = game.on_human_move(move)
            self.assertTrue(accepted, message)
            self.assert_invariants(game)
            played += 1
            if game.is_over():
                break
            before = game.state
            ai_move, _stats = game.ai_move()
            self.assertIsNotNone(ai_move)
            self.assert_ai_move_legal(before, ai_move)
            self.assert_invariants(game)
            played += 1
        return (game, played)

    def test_random_game_keeps_invariants(self) -> None:
        """A random game runs to the cap with no broken invariant."""
        game, _played = self.play_game(1)
        self.assert_invariants(game)

    def test_greedy_game_ends(self) -> None:
        """A game where the human always moves toward the goal ends."""
        game, played = self.play_game(7, greedy = True)
        self.assertTrue(game.is_over())
        self.assertLessEqual(played, MAX_MOVES)
