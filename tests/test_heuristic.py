import unittest

from game.board import State
from ai.heuristic import evaluate


class NonterminalState(State):

    def winner(self) -> int:
        return None


class PlayerZeroWinsState(State):

    def winner(self) -> int:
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

    def test_default_weights_preserve_v1_score(self) -> None:
        state = NonterminalState(
            pos={0: (8, 4), 1: (0, 4)},
            walls=frozenset({("H", 7, 4)}),
            walls_left={0: 5, 1: 3},
        )

        v1_score = evaluate(
            state,
            0,
            {
                "path_diff": 10,
                "walls_diff": 1,
            },
        )

        v2_score = evaluate(state, 0)

        self.assertEqual(v2_score, v1_score)

    def test_wall_advantage_weight_changes_score(self) -> None:
        state = NonterminalState(
            pos={0: (8, 4), 1: (0, 4)},
            walls=frozenset({("H", 7, 4)}),
        )

        weights_without_feature = {
            "path_diff": 0,
            "walls_diff": 0,
        }

        weights_with_feature = {
            "path_diff": 0,
            "walls_diff": 0,
            "wall_advantage": 2,
        }

        score_without_feature = evaluate(
            state,
            0,
            weights_without_feature,
        )

        score_with_feature = evaluate(
            state,
            0,
            weights_with_feature,
        )

        self.assertEqual(score_without_feature, 0.0)
        self.assertEqual(score_with_feature, -2.0)
        self.assertNotEqual(
            score_without_feature,
            score_with_feature,
        )

    def test_wall_advantage_is_zero_sum(self) -> None:
        state = NonterminalState(
            pos={0: (8, 4), 1: (0, 4)},
            walls=frozenset({("H", 7, 4)}),
        )

        weights = {
            "path_diff": 0,
            "walls_diff": 0,
            "wall_advantage": 2,
        }

        self.assertEqual(
            evaluate(state, 0, weights),
            -evaluate(state, 1, weights),
        )

    def test_board_edges_are_not_counted_as_walls(self) -> None:
        state = NonterminalState(
            pos={0: (8, 0), 1: (4, 4)},
        )

        weights = {
            "path_diff": 0,
            "walls_diff": 0,
            "wall_advantage": 3,
        }

        self.assertEqual(
            evaluate(state, 0, weights),
            0.0,
        )
