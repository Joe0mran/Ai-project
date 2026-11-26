
"""Owner: L4. Tests for the greedy opponent and play_match."""

import unittest
from unittest.mock import patch

from game.board import State, apply
from experiments.run_matches import play_match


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
