
"""Owner: L4. Tests for evaluate."""

import unittest

from game.board import State
from ai.heuristic import evaluate


class NonterminalState(State):
    def winner(self) -> int:
        """Return no winner for a nonterminal test state."""
        return None


class PlayerZeroWinsState(State):
    def winner(self) -> int:
        """Return player zero as the winner."""
        return 0


class TestEvaluate(unittest.TestCase):

    def test_start_position_scores_zero(self) -> None:
        state = NonterminalState()

        self.assertEqual(evaluate(state, 0), 0.0)

    def test_scores_are_zero_sum(self) -> None:
        state = NonterminalState(
            pos={0: (7, 4), 1: (2, 4)},
            walls_left={0: 7, 1: 4},
        )

        self.assertEqual(evaluate(state, 0), -evaluate(state, 1))

    def test_shorter_path_scores_higher(self) -> None:
        farther = NonterminalState(
            pos={0: (7, 4), 1: (0, 4)}
        )

        closer = NonterminalState(
            pos={0: (6, 4), 1: (0, 4)}
        )

        self.assertGreater(
            evaluate(closer, 0),
            evaluate(farther, 0)
        )

    def test_unknown_weight_keys_are_ignored(self) -> None:
        state = NonterminalState(
            pos={0: (7, 4), 1: (2, 4)}
        )

        self.assertEqual(
            evaluate(state, 0),
            evaluate(state, 0, {"unknown": 1000}),
        )

    def test_winning_state_scores_positive_1000(self) -> None:
        state = PlayerZeroWinsState()

        self.assertEqual(evaluate(state, 0), 1000.0)

    def test_losing_state_scores_negative_1000(self) -> None:
        state = PlayerZeroWinsState()

        self.assertEqual(evaluate(state, 1), -1000.0)


if __name__ == "__main__":
    unittest.main()
