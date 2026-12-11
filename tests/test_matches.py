"""Owner: L4. Tests for the greedy opponent and play_match."""

import unittest
from unittest.mock import patch

from game.board import State, apply
from experiments.run_matches import play_match, run_heuristic_comparison


class TestPlayMatch(unittest.TestCase):

    def test_ai_win_returns_one(self) -> None:
        """The AI win rate is 1.0 when it wins the match."""
        state = State(
            pos={0: (8, 0), 1: (7, 8)},
            turn=1,
        )

        with patch(
            "experiments.run_matches.State",
            return_value=state,
        ), patch(
            "experiments.run_matches.best_move",
            return_value=(("move", (8, 8)), None),
        ):
            result = play_match(1)

        self.assertEqual(result, 1.0)

    def test_greedy_follows_the_shortest_path(self) -> None:
        """The greedy player takes the first legal shortest-path step."""
        state = State(
            pos={0: (8, 4), 1: (7, 8)},
            turn=0,
        )

        with patch(
            "experiments.run_matches.State",
            return_value=state,
        ), patch(
            "experiments.run_matches.best_move",
            return_value=(("move", (8, 8)), None),
        ), patch(
            "experiments.run_matches.apply",
            wraps=apply,
        ) as apply_mock:
            result = play_match(1)

        first_move = apply_mock.call_args_list[0].args[1]

        self.assertEqual(first_move, ("move", (7, 4)))
        self.assertEqual(result, 1.0)

    def test_greedy_jumps_when_next_path_cell_is_occupied(self) -> None:
        """The greedy player selects a legal jump when the next path cell is occupied."""
        state = State(
            pos={0: (2, 4), 1: (1, 4)},
            turn=0,
        )

        with patch(
            "experiments.run_matches.State",
            return_value=state,
        ), patch(
            "experiments.run_matches.best_move",
        ) as best_move_mock, patch(
            "experiments.run_matches.apply",
            wraps=apply,
        ) as apply_mock:
            result = play_match(1)

        first_move = apply_mock.call_args_list[0].args[1]

        self.assertEqual(first_move, ("move", (0, 4)))
        self.assertEqual(result, 0.0)
        best_move_mock.assert_not_called()

    def test_play_match_returns_average_win_rate(self) -> None:
        """The win rate is calculated as AI wins divided by total games."""
        ai_winning_state = State(
            pos={0: (8, 0), 1: (7, 8)},
            turn=1,
        )

        greedy_winning_state = State(
            pos={0: (1, 4), 1: (0, 8)},
            turn=0,
        )

        with patch(
            "experiments.run_matches.State",
            side_effect=[
                ai_winning_state,
                greedy_winning_state,
            ],
        ), patch(
            "experiments.run_matches.best_move",
            return_value=(("move", (8, 8)), None),
        ):
            result = play_match(2)

        self.assertEqual(result, 0.5)

    def test_play_match_rejects_invalid_game_counts(self) -> None:
        """A non-positive or non-integer game count raises ValueError."""
        for count in (0, -1, 1.5, True):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    play_match(count)


class TestHeuristicComparison(unittest.TestCase):

    def test_comparison_runs_twenty_games_for_each_configuration(self) -> None:
        """The default comparison runs 20 games per heuristic with balanced starts."""
        game_result = {
            "winner": 1,
            "moves": 40,
            "ai_moves": 20,
            "ai_decision_seconds": 2.0,
        }

        with patch(
            "experiments.run_matches.play_heuristic_comparison_game",
            return_value=game_result,
        ) as game_mock:
            results = run_heuristic_comparison()

        self.assertEqual(game_mock.call_count, 40)
        for game_index in range(20):
            first_call = game_mock.call_args_list[game_index * 2]
            second_call = game_mock.call_args_list[game_index * 2 + 1]
            self.assertEqual(first_call.kwargs["starting_player"], game_index % 2)
            self.assertEqual(second_call.kwargs["starting_player"], game_index % 2)
            if game_index % 2 == 0:
                self.assertEqual(first_call.args[0]["walls_diff"], 0)
                self.assertEqual(second_call.args[0]["walls_diff"], 1)
            else:
                self.assertEqual(first_call.args[0]["walls_diff"], 1)
                self.assertEqual(second_call.args[0]["walls_diff"], 0)
        self.assertEqual(results["A - Path only"]["games"], 20)
        self.assertEqual(results["B - Path + walls"]["games"], 20)

    def test_comparison_summarizes_wins_length_and_ai_move_time(self) -> None:
        """The comparison reports wins and averages using all measured AI moves."""
        first_game = {
            "winner": 1,
            "moves": 40,
            "ai_moves": 20,
            "ai_decision_seconds": 2.0,
        }
        second_game = {
            "winner": 0,
            "moves": 60,
            "ai_moves": 30,
            "ai_decision_seconds": 6.0,
        }

        with patch(
            "experiments.run_matches.play_heuristic_comparison_game",
            side_effect=[first_game, second_game, first_game, second_game],
        ):
            results = run_heuristic_comparison(games_per_heuristic=2)

        for result in results.values():
            self.assertEqual(result["ai_wins"], 1)
            self.assertEqual(result["greedy_wins"], 1)
            self.assertEqual(result["average_game_length_moves"], 50.0)
            self.assertAlmostEqual(
                result["average_ai_move_time_seconds"],
                8.0 / 50.0,
            )

    def test_comparison_rejects_invalid_game_counts(self) -> None:
        """The comparison accepts only positive integer game counts."""
        for count in (0, -1, 1.5, True):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    run_heuristic_comparison(count)
