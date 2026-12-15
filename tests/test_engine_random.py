import random
import unittest

from game.board import State, apply
from game.rules import legal_moves


MAX_MOVES = 60
GAMES = 10


def play_random_game(seed) -> tuple:
    rng = random.Random(seed)
    state = State()
    moves_played = 0
    while state.winner() is None and moves_played < MAX_MOVES:
        moves = legal_moves(state)
        assert moves, "legal_moves is empty"
        state = apply(state, rng.choice(moves))
        moves_played += 1
    return state.winner(), moves_played


class TestEngineRandom(unittest.TestCase):

    def test_ten_random_games_finish(self) -> None:
        for seed in range(GAMES):
            winner, moves_played = play_random_game(seed)
            self.assertLessEqual(moves_played, MAX_MOVES)
            self.assertTrue(winner is not None or moves_played == MAX_MOVES)