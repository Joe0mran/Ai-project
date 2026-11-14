
import unittest

from game.board import State
from ai.heuristic import evaluate
from ai.candidates import candidate_moves


class TestEvaluate(unittest.TestCase):

    def test_start_position_scores_zero(self):
        state = State()

        self.assertEqual(evaluate(state, 0), 0.0)
        self.assertEqual(evaluate(state, 1), 0.0)

    def test_evaluation_is_zero_sum(self):
        state = State(
            pos={0: (6, 4), 1: (1, 4)},
            walls_left={0: 8, 1: 6}
        )

        score_a = evaluate(state, 0)
        score_b = evaluate(state, 1)

        self.assertEqual(score_a, -score_b)

    def test_shorter_path_scores_higher(self):
        shorter_path_state = State(
            pos={0: (6, 4), 1: (1, 4)}
        )

        equal_path_state = State(
            pos={0: (7, 4), 1: (1, 4)}
        )

        shorter_score = evaluate(shorter_path_state, 0)
        equal_score = evaluate(equal_path_state, 0)

        self.assertGreater(shorter_score, equal_score)

    def test_unknown_weight_keys_are_ignored(self):
        state = State(
            pos={0: (6, 4), 1: (1, 4)},
            walls_left={0: 8, 1: 6}
        )

        default_score = evaluate(state, 0)

        custom_score = evaluate(
            state,
            0,
            weights={"unknown_feature": 100}
        )

        self.assertEqual(default_score, custom_score)

    def test_winning_state_scores_positive_1000(self):
        state = State(
            pos={0: (0, 4), 1: (1, 4)}
        )

        self.assertEqual(evaluate(state, 0), 1000.0)

    def test_losing_state_scores_negative_1000(self):
        state = State(
            pos={0: (0, 4), 1: (1, 4)}
        )

        self.assertEqual(evaluate(state, 1), -1000.0)


class TestCandidateMoves(unittest.TestCase):

    def test_candidate_moves_returns_pawn_moves_as_tuples(self):
        state = State()

        moves = candidate_moves(state)

        expected_moves = {
            ("move", (7, 4)),
            ("move", (8, 3)),
            ("move", (8, 5))
        }

        self.assertEqual(set(moves), expected_moves)


if __name__ == "__main__":
    unittest.main()
