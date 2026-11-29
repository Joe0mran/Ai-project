"""Stress tests: our AI (player 1) vs the gorisanson Monte Carlo Tree Search
Quoridor AI (player 0), 20,000 rollouts per move, an independent model from the
internet (https://github.com/gorisanson/quoridor-ai).

Each test replays the MCTS's recorded moves from a real game the MCTS won; our
AI answers live with best_move(state, depth=<recorded depth>). A PASS means our
AI is defeated exactly as scripted (the MCTS, player 0, wins). A FAIL means our
AI survived or won, or an opponent move became illegal because our AI behaved
differently than in the recorded game.

Weakness labels (from the recorded games):
  depth1-never-walls-quick-loss: depth-1 AI placed 0 walls and lost in <= 30 moves.
  depth1-never-walls-long-loss: depth-1 AI placed 0 walls and lost in > 30 moves.
  depth1-greedy-short-sighted: depth-1 AI placed walls but still lost the race.
  depth2-weak-wall-play: depth-2 AI placed walls but placed them poorly.
  depth2-long-grind-repetition: depth-2 AI lost a long (>= 60 move) grinding game.

Run from the project root:  py -m unittest tests.test_ai_stress_depth -v
Set DEPTH at the top of this file to run all 50 tests at that depth.
"""

import unittest

from ai.minimax import best_move
from game.board import State, apply
from game.rules import legal_moves

# Set the depth for ALL 50 tests here. Change this one line to run the
# whole file at a different depth (0, 1, 2, 3, 4, 5).
# NOTE: depth 0 only works if you temporarily remove the max(depth, 1)
# clamp in ai/minimax.py (search_root). Otherwise depth 0 runs as depth 1.
DEPTH = 2



def play_stress(setup, opp_moves, ai_depth) -> int:
    """Replay the opponent moves against our AI and return the winner (0, 1 or None)."""
    state = State()
    for move in setup:
        state = apply(state, move)
    for move in opp_moves:
        if state.winner() is not None:
            break
        if move not in legal_moves(state):
            raise AssertionError(f"opponent move {move} is no longer legal; the AI changed")
        state = apply(state, move)
        if state.winner() is not None:
            break
        ai_move, _stats = best_move(state, depth = ai_depth)
        if ai_move is None:
            break
        state = apply(state, ai_move)
    return state.winner()


class TestAIStress(unittest.TestCase):
    """Fifty distinct games where an independent MCTS defeats our AI."""
    def test_01_F1_01_full_ai1(self) -> None:
        """F1_01_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 19 moves, AI placed 0 walls, MCTS placed 3."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_02_F1_02_full_ai1(self) -> None:
        """F1_02_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("wall", ("H", 6, 0)),
        ("wall", ("V", 4, 5)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_03_F1_03_full_ai1(self) -> None:
        """F1_03_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 45 moves, AI placed 5 walls, MCTS placed 6."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("H", 6, 7)),
        ("wall", ("V", 5, 6)),
        ("move", (3, 5)),
        ("move", (4, 5)),
        ("wall", ("V", 1, 4)),
        ("move", (4, 6)),
        ("move", (4, 7)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (2, 7)),
        ("move", (2, 6)),
        ("move", (1, 6)),
        ("move", (0, 6)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_04_F1_04_full_ai1(self) -> None:
        """F1_04_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 19 moves, AI placed 0 walls, MCTS placed 3."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("V", 4, 6)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_05_F1_05_full_ai1(self) -> None:
        """F1_05_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 45 moves, AI placed 4 walls, MCTS placed 7."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("V", 4, 7)),
        ("wall", ("H", 5, 7)),
        ("move", (4, 4)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (2, 7)),
        ("wall", ("H", 2, 2)),
        ("move", (2, 6)),
        ("move", (1, 6)),
        ("move", (1, 5)),
        ("wall", ("H", 1, 4)),
        ("move", (0, 5)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_06_F1_06_full_ai1(self) -> None:
        """F1_06_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 7)),
        ("wall", ("H", 5, 1)),
        ("wall", ("H", 2, 2)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_07_F1_07_full_ai1(self) -> None:
        """F1_07_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 29 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 4)),
        ("wall", ("H", 2, 2)),
        ("wall", ("H", 2, 0)),
        ("wall", ("V", 1, 3)),
        ("wall", ("H", 0, 2)),
        ("move", (5, 4)),
        ("move", (5, 5)),
        ("move", (5, 6)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (2, 6)),
        ("move", (1, 6)),
        ("move", (0, 6)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_08_F1_08_full_ai1(self) -> None:
        """F1_08_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 7)),
        ("wall", ("V", 4, 5)),
        ("wall", ("V", 4, 2)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_09_F1_09_full_ai1(self) -> None:
        """F1_09_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 49 moves, AI placed 6 walls, MCTS placed 6."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 3)),
        ("wall", ("H", 4, 1)),
        ("wall", ("V", 3, 1)),
        ("wall", ("H", 2, 0)),
        ("move", (4, 4)),
        ("move", (4, 3)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("wall", ("V", 1, 4)),
        ("move", (2, 1)),
        ("move", (2, 0)),
        ("move", (1, 0)),
        ("move", (1, 1)),
        ("move", (1, 2)),
        ("move", (1, 3)),
        ("move", (2, 3)),
        ("move", (2, 4)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_10_F1_10_full_ai1(self) -> None:
        """F1_10_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("wall", ("V", 4, 4)),
        ("move", (1, 4)),
        ("wall", ("H", 1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_11_F1_11_full_ai1(self) -> None:
        """F1_11_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 19 moves, AI placed 0 walls, MCTS placed 3."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("wall", ("V", 4, 4)),
        ("wall", ("V", 4, 2)),
        ("move", (2, 4)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_12_F1_12_full_ai1(self) -> None:
        """F1_12_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 27 moves, AI placed 0 walls, MCTS placed 4."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 4)),
        ("wall", ("H", 2, 2)),
        ("wall", ("H", 2, 0)),
        ("wall", ("V", 1, 4)),
        ("move", (6, 5)),
        ("move", (6, 6)),
        ("move", (5, 6)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (2, 6)),
        ("move", (1, 6)),
        ("move", (0, 6)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_13_F1_13_full_ai1(self) -> None:
        """F1_13_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 29 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 3)),
        ("wall", ("H", 2, 5)),
        ("wall", ("H", 2, 7)),
        ("wall", ("V", 1, 4)),
        ("move", (6, 3)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("wall", ("V", 1, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_14_F1_16_full_ai1(self) -> None:
        """F1_16_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 19 moves, AI placed 0 walls, MCTS placed 3."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 7)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_15_F1_17_full_ai1(self) -> None:
        """F1_17_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 29 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 3)),
        ("wall", ("H", 2, 5)),
        ("wall", ("H", 2, 7)),
        ("wall", ("V", 1, 4)),
        ("move", (6, 3)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("wall", ("H", 0, 4)),
        ("move", (0, 2)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_16_F1_18_full_ai1(self) -> None:
        """F1_18_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 25 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("V", 4, 6)),
        ("wall", ("V", 6, 2)),
        ("wall", ("V", 4, 2)),
        ("move", (1, 4)),
        ("move", (1, 5)),
        ("move", (0, 5)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_17_F1_20_full_ai1(self) -> None:
        """F1_20_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 21 moves, AI placed 0 walls, MCTS placed 4."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("wall", ("V", 4, 3)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_18_F1_22_full_ai1(self) -> None:
        """F1_22_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 19 moves, AI placed 0 walls, MCTS placed 3."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("V", 4, 1)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_19_F1_24_full_ai1(self) -> None:
        """F1_24_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 21 moves, AI placed 0 walls, MCTS placed 4."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 7)),
        ("wall", ("H", 5, 1)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_20_F1_26_full_ai1(self) -> None:
        """F1_26_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 25 moves, AI placed 0 walls, MCTS placed 4."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("wall", ("V", 4, 5)),
        ("move", (2, 3)),
        ("move", (2, 4)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_21_F1_27_full_ai1(self) -> None:
        """F1_27_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 41 moves, AI placed 4 walls, MCTS placed 6."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("V", 4, 7)),
        ("wall", ("H", 3, 7)),
        ("move", (3, 5)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("wall", ("V", 1, 4)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (2, 7)),
        ("move", (2, 6)),
        ("move", (1, 6)),
        ("move", (0, 6)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_22_F1_29_full_ai1(self) -> None:
        """F1_29_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 45 moves, AI placed 3 walls, MCTS placed 10."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("V", 4, 7)),
        ("wall", ("H", 3, 7)),
        ("wall", ("V", 1, 7)),
        ("move", (4, 4)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("wall", ("H", 3, 2)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("wall", ("V", 3, 6)),
        ("wall", ("V", 1, 4)),
        ("wall", ("H", 5, 0)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (0, 8)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_23_F1_30_full_ai1(self) -> None:
        """F1_30_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 7)),
        ("wall", ("V", 4, 3)),
        ("move", (1, 4)),
        ("wall", ("H", 0, 7)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_24_F1_32_full_ai1(self) -> None:
        """F1_32_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 43 moves, AI placed 4 walls, MCTS placed 7."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("H", 6, 7)),
        ("wall", ("V", 5, 7)),
        ("move", (4, 4)),
        ("wall", ("V", 1, 6)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("wall", ("H", 2, 2)),
        ("move", (4, 7)),
        ("move", (4, 8)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (0, 8)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_25_F1_33_full_ai1(self) -> None:
        """F1_33_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 43 moves, AI placed 4 walls, MCTS placed 7."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 3)),
        ("wall", ("H", 4, 1)),
        ("wall", ("V", 3, 1)),
        ("wall", ("H", 3, 0)),
        ("move", (3, 3)),
        ("move", (4, 3)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("wall", ("V", 1, 3)),
        ("move", (2, 2)),
        ("move", (2, 1)),
        ("move", (2, 0)),
        ("move", (1, 0)),
        ("move", (1, 1)),
        ("wall", ("H", 2, 5)),
        ("move", (1, 2)),
        ("move", (0, 2)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_26_F1_36_full_ai1(self) -> None:
        """F1_36_full_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 21 moves, AI placed 0 walls, MCTS placed 4."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("wall", ("V", 4, 5)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_27_F2_01_full_ai2(self) -> None:
        """F2_01_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 37 moves, AI placed 3 walls, MCTS placed 6."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 3)),
        ("wall", ("H", 2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (5, 4)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("wall", ("H", 2, 7)),
        ("wall", ("H", 3, 2)),
        ("move", (2, 2)),
        ("wall", ("V", 3, 3)),
        ("move", (3, 1)),
        ("move", (3, 0)),
        ("move", (2, 0)),
        ("move", (1, 0)),
        ("move", (0, 0)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_28_F2_02_full_ai2(self) -> None:
        """F2_02_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 43 moves, AI placed 8 walls, MCTS placed 6."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 1)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("V", 4, 4)),
        ("wall", ("V", 4, 0)),
        ("move", (2, 3)),
        ("wall", ("H", 3, 0)),
        ("move", (2, 4)),
        ("move", (3, 4)),
        ("move", (3, 5)),
        ("move", (3, 4)),
        ("move", (3, 3)),
        ("move", (3, 2)),
        ("move", (3, 1)),
        ("move", (2, 1)),
        ("move", (1, 1)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_29_F2_03_full_ai2(self) -> None:
        """F2_03_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 43 moves, AI placed 3 walls, MCTS placed 8."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("H", 2, 3)),
        ("wall", ("H", 2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (5, 4)),
        ("move", (4, 4)),
        ("move", (4, 3)),
        ("wall", ("H", 5, 2)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("wall", ("H", 6, 0)),
        ("move", (3, 2)),
        ("wall", ("H", 3, 1)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("wall", ("V", 6, 1)),
        ("wall", ("H", 4, 1)),
        ("move", (1, 1)),
        ("move", (1, 0)),
        ("move", (0, 0)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_30_F2_04_full_ai2(self) -> None:
        """F2_04_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 57 moves, AI placed 10 walls, MCTS placed 10."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 6)),
        ("wall", ("H", 5, 0)),
        ("wall", ("H", 7, 7)),
        ("move", (5, 3)),
        ("move", (4, 3)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("wall", ("H", 7, 5)),
        ("move", (3, 3)),
        ("wall", ("H", 7, 3)),
        ("wall", ("H", 7, 1)),
        ("move", (4, 3)),
        ("move", (5, 3)),
        ("move", (5, 4)),
        ("wall", ("V", 4, 7)),
        ("wall", ("V", 3, 6)),
        ("move", (5, 5)),
        ("move", (5, 6)),
        ("move", (5, 7)),
        ("move", (4, 7)),
        ("move", (3, 7)),
        ("move", (2, 7)),
        ("move", (1, 7)),
        ("move", (0, 7)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_31_F2_05_full_ai2(self) -> None:
        """F2_05_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 83 moves, AI placed 10 walls, MCTS placed 10."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("wall", ("H", 3, 3)),
        ("wall", ("V", 2, 2)),
        ("wall", ("H", 2, 5)),
        ("move", (5, 5)),
        ("wall", ("H", 2, 7)),
        ("move", (5, 6)),
        ("move", (4, 6)),
        ("wall", ("V", 1, 3)),
        ("move", (4, 5)),
        ("move", (3, 5)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (4, 8)),
        ("move", (4, 7)),
        ("move", (5, 7)),
        ("move", (6, 7)),
        ("move", (6, 6)),
        ("move", (6, 7)),
        ("move", (7, 7)),
        ("move", (8, 7)),
        ("move", (8, 6)),
        ("move", (8, 5)),
        ("move", (8, 4)),
        ("move", (8, 3)),
        ("move", (7, 3)),
        ("move", (6, 3)),
        ("wall", ("V", 5, 1)),
        ("move", (6, 2)),
        ("move", (5, 2)),
        ("wall", ("H", 6, 2)),
        ("move", (3, 2)),
        ("wall", ("H", 4, 1)),
        ("move", (3, 1)),
        ("move", (2, 1)),
        ("move", (1, 1)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_32_F2_07_full_ai2(self) -> None:
        """F2_07_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 75 moves, AI placed 10 walls, MCTS placed 10."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 6)),
        ("wall", ("V", 4, 6)),
        ("move", (5, 3)),
        ("wall", ("V", 2, 6)),
        ("wall", ("H", 5, 0)),
        ("move", (5, 4)),
        ("wall", ("H", 2, 4)),
        ("move", (5, 5)),
        ("move", (5, 4)),
        ("move", (4, 4)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (2, 6)),
        ("move", (2, 5)),
        ("move", (2, 4)),
        ("wall", ("V", 1, 4)),
        ("wall", ("H", 6, 7)),
        ("move", (2, 3)),
        ("move", (3, 3)),
        ("move", (3, 2)),
        ("move", (3, 1)),
        ("move", (4, 1)),
        ("move", (4, 0)),
        ("move", (3, 0)),
        ("move", (2, 0)),
        ("move", (1, 0)),
        ("move", (1, 1)),
        ("move", (1, 2)),
        ("move", (1, 3)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_33_F2_08_full_ai2(self) -> None:
        """F2_08_full_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 59 moves, AI placed 10 walls, MCTS placed 10."""
        setup = []
        opp_moves = [
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 6)),
        ("wall", ("H", 5, 0)),
        ("wall", ("H", 6, 7)),
        ("move", (4, 4)),
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 6, 5)),
        ("move", (2, 3)),
        ("move", (3, 3)),
        ("wall", ("H", 4, 7)),
        ("wall", ("H", 4, 5)),
        ("wall", ("V", 3, 5)),
        ("wall", ("H", 3, 6)),
        ("move", (4, 3)),
        ("move", (4, 4)),
        ("move", (4, 5)),
        ("move", (3, 5)),
        ("move", (2, 5)),
        ("move", (2, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (0, 8)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_34_S01_mid4_ai1(self) -> None:
        """S01_mid4_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 39 moves, AI placed 3 walls, MCTS placed 7."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
    ]
        opp_moves = [
        ("wall", ("V", 3, 3)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 4, 4)),
        ("wall", ("H", 4, 6)),
        ("wall", ("V", 4, 7)),
        ("wall", ("H", 5, 7)),
        ("wall", ("H", 2, 2)),
        ("wall", ("V", 1, 6)),
        ("move", (4, 4)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (0, 8)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_35_S02_mid4_ai2(self) -> None:
        """S02_mid4_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 65 moves, AI placed 10 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
    ]
        opp_moves = [
        ("wall", ("V", 3, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("wall", ("H", 3, 3)),
        ("wall", ("H", 5, 1)),
        ("move", (5, 5)),
        ("wall", ("H", 5, 5)),
        ("move", (4, 5)),
        ("move", (3, 5)),
        ("move", (4, 5)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (4, 6)),
        ("wall", ("V", 4, 6)),
        ("move", (4, 5)),
        ("move", (3, 5)),
        ("wall", ("H", 6, 0)),
        ("wall", ("V", 4, 0)),
        ("wall", ("V", 2, 0)),
        ("wall", ("H", 7, 2)),
        ("move", (2, 5)),
        ("move", (2, 4)),
        ("move", (3, 4)),
        ("move", (3, 3)),
        ("move", (3, 2)),
        ("move", (4, 2)),
        ("move", (4, 1)),
        ("move", (3, 1)),
        ("move", (2, 1)),
        ("move", (1, 1)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_36_S03_mid8_ai1(self) -> None:
        """S03_mid8_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 29 moves, AI placed 0 walls, MCTS placed 5."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
    ]
        opp_moves = [
        ("wall", ("V", 1, 6)),
        ("wall", ("V", 1, 4)),
        ("move", (5, 4)),
        ("move", (5, 3)),
        ("wall", ("H", 1, 7)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("move", (0, 2)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_37_S04_mid8_ai2(self) -> None:
        """S04_mid8_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 91 moves, AI placed 10 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
    ]
        opp_moves = [
        ("wall", ("V", 1, 6)),
        ("move", (5, 4)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("wall", ("H", 6, 7)),
        ("move", (4, 2)),
        ("move", (4, 1)),
        ("move", (4, 2)),
        ("wall", ("H", 6, 2)),
        ("move", (5, 2)),
        ("wall", ("H", 0, 6)),
        ("wall", ("V", 1, 2)),
        ("move", (5, 1)),
        ("wall", ("H", 6, 5)),
        ("move", (4, 1)),
        ("move", (4, 0)),
        ("move", (5, 0)),
        ("move", (6, 0)),
        ("move", (7, 0)),
        ("move", (7, 1)),
        ("move", (7, 0)),
        ("move", (8, 0)),
        ("move", (8, 1)),
        ("wall", ("V", 0, 5)),
        ("wall", ("V", 0, 3)),
        ("move", (8, 2)),
        ("move", (8, 3)),
        ("move", (8, 4)),
        ("move", (8, 5)),
        ("move", (7, 5)),
        ("move", (7, 4)),
        ("move", (6, 4)),
        ("move", (6, 5)),
        ("move", (5, 5)),
        ("move", (4, 5)),
        ("move", (3, 5)),
        ("move", (3, 4)),
        ("move", (3, 3)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("move", (0, 2)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_38_S05_mid12_ai1(self) -> None:
        """S05_mid12_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-long-loss. 31 moves, AI placed 0 walls, MCTS placed 5."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
    ]
        opp_moves = [
        ("move", (6, 3)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("wall", ("V", 1, 2)),
        ("move", (2, 2)),
        ("move", (2, 1)),
        ("move", (1, 1)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_39_S06_mid12_ai2(self) -> None:
        """S06_mid12_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 35 moves, AI placed 3 walls, MCTS placed 6."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
    ]
        opp_moves = [
        ("move", (5, 4)),
        ("move", (5, 3)),
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("wall", ("H", 1, 0)),
        ("move", (1, 1)),
        ("move", (1, 0)),
        ("wall", ("H", 0, 5)),
        ("move", (0, 1)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_40_S07_mid16_ai1(self) -> None:
        """S07_mid16_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 27 moves, AI placed 0 walls, MCTS placed 4."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
        ("move", (6, 3)),
        ("move", (0, 5)),
        ("move", (5, 3)),
        ("move", (0, 4)),
    ]
        opp_moves = [
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("move", (0, 2)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_41_S08_mid16_ai2(self) -> None:
        """S08_mid16_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 35 moves, AI placed 2 walls, MCTS placed 6."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
        ("move", (6, 3)),
        ("move", (0, 5)),
        ("move", (5, 3)),
        ("move", (0, 4)),
    ]
        opp_moves = [
        ("move", (5, 2)),
        ("move", (4, 2)),
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("wall", ("H", 3, 2)),
        ("wall", ("H", 1, 0)),
        ("move", (1, 1)),
        ("move", (1, 0)),
        ("move", (0, 0)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_42_S09_mid20_ai1(self) -> None:
        """S09_mid20_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-greedy-short-sighted. 33 moves, AI placed 1 walls, MCTS placed 6."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
        ("move", (6, 3)),
        ("move", (0, 5)),
        ("move", (5, 3)),
        ("move", (0, 4)),
        ("move", (5, 2)),
        ("move", (0, 3)),
        ("move", (4, 2)),
        ("move", (1, 3)),
    ]
        opp_moves = [
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("wall", ("H", 2, 0)),
        ("wall", ("V", 1, 1)),
        ("move", (2, 3)),
        ("move", (1, 3)),
        ("move", (0, 3)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_43_S10_mid20_ai2(self) -> None:
        """S10_mid20_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 35 moves, AI placed 2 walls, MCTS placed 6."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 2, 3)),
        ("move", (2, 5)),
        ("wall", ("H", 2, 5)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 7)),
        ("move", (2, 5)),
        ("wall", ("V", 1, 3)),
        ("move", (1, 5)),
        ("move", (6, 3)),
        ("move", (0, 5)),
        ("move", (5, 3)),
        ("move", (0, 4)),
        ("move", (5, 2)),
        ("move", (0, 3)),
        ("move", (4, 2)),
        ("move", (1, 3)),
    ]
        opp_moves = [
        ("move", (3, 2)),
        ("move", (2, 2)),
        ("move", (1, 2)),
        ("wall", ("H", 1, 0)),
        ("wall", ("H", 4, 2)),
        ("move", (1, 1)),
        ("move", (1, 0)),
        ("move", (0, 0)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_44_S11_mid4_ai1(self) -> None:
        """S11_mid4_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-long-loss. 39 moves, AI placed 0 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
    ]
        opp_moves = [
        ("wall", ("H", 2, 4)),
        ("wall", ("H", 2, 2)),
        ("wall", ("H", 2, 0)),
        ("wall", ("V", 1, 3)),
        ("move", (6, 5)),
        ("move", (5, 5)),
        ("move", (5, 6)),
        ("move", (4, 6)),
        ("wall", ("V", 1, 4)),
        ("move", (3, 6)),
        ("move", (2, 6)),
        ("wall", ("H", 2, 6)),
        ("wall", ("V", 1, 6)),
        ("wall", ("H", 1, 0)),
        ("wall", ("V", 3, 4)),
        ("wall", ("V", 1, 5)),
        ("move", (1, 6)),
        ("move", (0, 6)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_45_S12_mid4_ai2(self) -> None:
        """S12_mid4_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 73 moves, AI placed 10 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
    ]
        opp_moves = [
        ("wall", ("V", 3, 4)),
        ("move", (5, 4)),
        ("wall", ("H", 5, 3)),
        ("wall", ("H", 5, 5)),
        ("wall", ("H", 5, 1)),
        ("move", (3, 4)),
        ("wall", ("V", 4, 5)),
        ("move", (2, 4)),
        ("wall", ("V", 4, 1)),
        ("move", (2, 5)),
        ("wall", ("H", 5, 7)),
        ("wall", ("V", 2, 1)),
        ("move", (2, 6)),
        ("wall", ("H", 7, 0)),
        ("wall", ("V", 7, 1)),
        ("move", (3, 6)),
        ("move", (4, 6)),
        ("move", (4, 7)),
        ("move", (3, 7)),
        ("move", (2, 7)),
        ("move", (3, 7)),
        ("move", (4, 7)),
        ("move", (5, 7)),
        ("move", (5, 6)),
        ("move", (4, 6)),
        ("move", (4, 7)),
        ("move", (4, 8)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (1, 7)),
        ("move", (1, 6)),
        ("move", (1, 5)),
        ("move", (1, 4)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_46_S13_mid8_ai1(self) -> None:
        """S13_mid8_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 21 moves, AI placed 0 walls, MCTS placed 4."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (4, 4)),
    ]
        opp_moves = [
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("H", 5, 0)),
        ("move", (1, 4)),
        ("wall", ("H", 1, 3)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_47_S14_mid8_ai2(self) -> None:
        """S14_mid8_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-weak-wall-play. 47 moves, AI placed 7 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (4, 4)),
    ]
        opp_moves = [
        ("move", (3, 4)),
        ("move", (2, 4)),
        ("wall", ("H", 5, 2)),
        ("wall", ("V", 4, 4)),
        ("wall", ("H", 5, 0)),
        ("wall", ("V", 5, 1)),
        ("move", (1, 4)),
        ("move", (1, 3)),
        ("wall", ("V", 3, 3)),
        ("wall", ("V", 2, 5)),
        ("wall", ("H", 3, 2)),
        ("wall", ("H", 1, 6)),
        ("wall", ("V", 1, 7)),
        ("move", (1, 4)),
        ("move", (2, 4)),
        ("move", (2, 5)),
        ("move", (1, 5)),
        ("move", (1, 6)),
        ("move", (1, 7)),
        ("move", (0, 7)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_48_S16_mid12_ai2(self) -> None:
        """S16_mid12_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 65 moves, AI placed 10 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (4, 4)),
        ("move", (3, 4)),
        ("move", (5, 4)),
        ("move", (2, 4)),
        ("move", (5, 3)),
    ]
        opp_moves = [
        ("wall", ("H", 5, 2)),
        ("move", (1, 4)),
        ("wall", ("V", 4, 2)),
        ("wall", ("V", 5, 6)),
        ("wall", ("H", 6, 5)),
        ("move", (2, 4)),
        ("move", (2, 3)),
        ("wall", ("H", 5, 0)),
        ("move", (2, 2)),
        ("wall", ("V", 3, 4)),
        ("move", (2, 3)),
        ("move", (3, 3)),
        ("move", (4, 3)),
        ("move", (5, 3)),
        ("move", (5, 4)),
        ("move", (5, 5)),
        ("move", (4, 5)),
        ("move", (4, 7)),
        ("wall", ("H", 4, 5)),
        ("wall", ("H", 4, 7)),
        ("wall", ("H", 6, 3)),
        ("move", (4, 6)),
        ("move", (3, 6)),
        ("move", (2, 6)),
        ("move", (2, 7)),
        ("move", (1, 7)),
        ("move", (0, 7)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_49_S17_mid16_ai1(self) -> None:
        """S17_mid16_ai1: MCTS (20k) beats our AI at depth 1. Weakness: depth1-never-walls-quick-loss. 23 moves, AI placed 0 walls, MCTS placed 5."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (4, 4)),
        ("move", (3, 4)),
        ("move", (5, 4)),
        ("move", (2, 4)),
        ("move", (5, 3)),
        ("wall", ("H", 5, 2)),
        ("move", (5, 2)),
        ("wall", ("H", 5, 0)),
        ("move", (5, 3)),
    ]
        opp_moves = [
        ("wall", ("V", 4, 3)),
        ("move", (1, 4)),
        ("wall", ("H", 2, 1)),
        ("move", (0, 4)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")

    def test_50_S18_mid16_ai2(self) -> None:
        """S18_mid16_ai2: MCTS (20k) beats our AI at depth 2. Weakness: depth2-long-grind-repetition. 61 moves, AI placed 8 walls, MCTS placed 10."""
        setup = [
        ("move", (7, 4)),
        ("move", (1, 4)),
        ("move", (6, 4)),
        ("move", (2, 4)),
        ("move", (5, 4)),
        ("move", (3, 4)),
        ("wall", ("H", 5, 4)),
        ("move", (4, 4)),
        ("move", (3, 4)),
        ("move", (5, 4)),
        ("move", (2, 4)),
        ("move", (5, 3)),
        ("wall", ("H", 5, 2)),
        ("move", (5, 2)),
        ("wall", ("H", 5, 0)),
        ("move", (5, 3)),
    ]
        opp_moves = [
        ("move", (1, 4)),
        ("wall", ("V", 4, 5)),
        ("move", (1, 5)),
        ("wall", ("H", 6, 7)),
        ("move", (1, 4)),
        ("move", (1, 3)),
        ("wall", ("H", 5, 6)),
        ("move", (2, 3)),
        ("wall", ("H", 3, 4)),
        ("wall", ("H", 3, 2)),
        ("wall", ("V", 2, 1)),
        ("wall", ("H", 1, 1)),
        ("move", (1, 3)),
        ("move", (1, 4)),
        ("move", (2, 4)),
        ("move", (3, 4)),
        ("move", (3, 5)),
        ("move", (3, 6)),
        ("move", (3, 7)),
        ("move", (3, 8)),
        ("move", (2, 8)),
        ("move", (1, 8)),
        ("move", (0, 8)),
    ]
        winner = play_stress(setup, opp_moves, DEPTH)
        self.assertEqual(winner, 0, "expected the MCTS opponent to defeat our AI")


