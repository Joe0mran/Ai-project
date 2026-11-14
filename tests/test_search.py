"""Owner: L3. Tests for minimax, alpha-beta and best_move."""
import unittest
from ai.minimax import SearchStats, minimax, run_minimax

mock_successors = lambda n: n if isinstance(n, list) else [] #if n is a list, return n, else return an empty list
mock_evaluate = lambda n: n


class TestMinimax(unittest.TestCase):
    def test_depth2(self):
        # max over [min(3,5)=3, min(2,9)=2] -> 3
        value, stats = run_minimax([[3, 5], [2, 9]], 2, mock_successors, mock_evaluate)
        self.assertEqual(value, 3)
        self.assertEqual(stats.nodes, 7)
        self.assertEqual(stats.depth, 2)
        self.assertGreaterEqual(stats.seconds, 0)

    def test_depth3(self):
        tree = [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
        value, _ = run_minimax(tree, 3, mock_successors, mock_evaluate)
        self.assertEqual(value, 5)  # min(5,9)=5 vs min(2,0)=0 -> max = 5

    def test_leaf_only(self):
        value, stats = run_minimax(7, 3, mock_successors, mock_evaluate)
        self.assertEqual(value, 7)
        self.assertEqual(stats.nodes, 1)

    def test_depth_limit_uses_evaluate(self):
        # depth 1 stops at the first level; evaluate = sum of the subtree
        total = lambda n: sum(n) if isinstance(n, list) else n
        value, _ = run_minimax([[3, 5], [2, 9]], 1, mock_successors, total)
        self.assertEqual(value, 11)  # max(8, 11)

    def test_stats_defaults(self):
        s = SearchStats()
        self.assertEqual((s.nodes, s.depth, s.seconds), (0, 0, 0.0))


if __name__ == "__main__":
    unittest.main()
