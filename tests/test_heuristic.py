"""Owner: L4. Tests for evaluate."""
import unittest

from game.board import State
from ai.heuristic import evaluate


class NonterminalState(State):
    def winner(self):
        return None


class TestEvaluate(unittest.TestCase):
    def test_start_position_scores_zero(self):
        self.assertEqual(evaluate(NonterminalState(), 0), 0.0)

    def test_scores_are_zero_sum(self):
        state = NonterminalState(
            pos={0: (7, 4), 1: (2, 4)},
            walls_left={0: 7, 1: 4},
        )

        self.assertEqual(evaluate(state, 0), -evaluate(state, 1))

    def test_shorter_path_scores_higher(self):
        farther = NonterminalState(pos={0: (7, 4), 1: (0, 4)})
        closer = NonterminalState(pos={0: (6, 4), 1: (0, 4)})

        self.assertGreater(evaluate(closer, 0), evaluate(farther, 0))

    def test_unknown_weight_keys_are_ignored(self):
        state = NonterminalState(pos={0: (7, 4), 1: (2, 4)})

        self.assertEqual(
            evaluate(state, 0),
            evaluate(state, 0, {"unknown": 1000}),
        )


if __name__ == "__main__":
    unittest.main()
