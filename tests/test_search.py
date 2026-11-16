"""Owner: L3. Tests for minimax, alpha-beta and best_move."""
import unittest
from ai.minimax import SearchStats, minimax, run_minimax

mock_successors = lambda n: n if isinstance(n, list) else [] #if n is a list, return n, else return an empty list
mock_evaluate = lambda n: n


class TestMinimax(unittest.TestCase):
    def test_depth2(self):
        value, stats = run_minimax([[3, 5], [2, 9]], 2, mock_successors, mock_evaluate, prune=False)
        self.assertEqual(value, 3)
        self.assertEqual(stats.nodes, 7)
        self.assertEqual(stats.depth, 2)
        self.assertGreaterEqual(stats.seconds, 0)

    def test_depth3(self):
        tree = [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
        value, stats = run_minimax(tree, 3, mock_successors, mock_evaluate, prune=False)
        self.assertEqual(value, 5)  # min(5,9)=5 vs min(2,0)=0 -> max = 5
        self.assertEqual(stats.nodes, 15)

    def test_leaf_only(self):
        value, stats = run_minimax(7, 3, mock_successors, mock_evaluate, prune=False)
        self.assertEqual(value, 7)
        self.assertEqual(stats.nodes, 1)

    def test_depth_limit_uses_evaluate(self):
        # depth 1 stops at the first level; evaluate = sum of the subtree
        total = lambda n: sum(n) if isinstance(n, list) else n
        value, _ = run_minimax([[3, 5], [2, 9]], 1, mock_successors, total, prune=False)
        self.assertEqual(value, 11)  # max(8, 11)

    def test_minimax_direct_call(self):
        # minimax(state, depth, maximizing, successors, evaluate, stats, prune)
        s = SearchStats()
        value = minimax([[3, 5], [2, 9]], 2, True, mock_successors, mock_evaluate, s, False)
        self.assertEqual(value, 3)
        self.assertEqual(s.nodes, 7)

    def test_stats_defaults(self):
        s = SearchStats()
        self.assertEqual((s.nodes, s.depth, s.seconds), (0, 0, 0.0))


class TestAlphaBeta(unittest.TestCase):
    def test_depth2_same_value_fewer_nodes(self):
        tree = [[3, 5], [2, 9]]
        plain_value, plain_stats = run_minimax(tree, 2, mock_successors, mock_evaluate, prune=False)
        value, stats = run_minimax(tree, 2, mock_successors, mock_evaluate, prune=True)
        self.assertEqual(value, plain_value)
        self.assertEqual(stats.nodes, 6)  # leaf 9 is skipped
        self.assertLess(stats.nodes, plain_stats.nodes)

    def test_depth3_same_value_fewer_nodes(self):
        tree = [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
        plain_value, plain_stats = run_minimax(tree, 3, mock_successors, mock_evaluate, prune=False)
        value, stats = run_minimax(tree, 3, mock_successors, mock_evaluate, prune=True)
        self.assertEqual(value, plain_value)
        self.assertEqual(stats.nodes, 11)
        self.assertLess(stats.nodes, plain_stats.nodes)

    def test_prune_is_default(self):
        value, stats = run_minimax([[3, 5], [2, 9]], 2, mock_successors, mock_evaluate)
        self.assertEqual(value, 3)
        self.assertEqual(stats.nodes, 6)

    def test_leaf_only(self):
        value, stats = run_minimax(7, 3, mock_successors, mock_evaluate, prune=True)
        self.assertEqual(value, 7)
        self.assertEqual(stats.nodes, 1)

    def test_same_value_on_several_trees(self):
        trees = [[[1, 2], [3, 4]], [[9, 1], [8, 7], [2, 2]], [[5], [4, 6, 8]], [[-3, 0], [-5, -1]]]
        for tree in trees:
            plain_value, _ = run_minimax(tree, 2, mock_successors, mock_evaluate, prune=False)
            value, _ = run_minimax(tree, 2, mock_successors, mock_evaluate, prune=True)
            self.assertEqual(value, plain_value)


if __name__ == "__main__":
    unittest.main()