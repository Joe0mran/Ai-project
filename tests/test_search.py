"""Owner: L3. Tests for minimax, alpha-beta and best_move."""
import unittest
from game.board import State, apply
from game.rules import legal_moves
from ai.minimax import SearchStats, minimax, run_minimax, best_move, search_root

mock_successors = lambda n: n if isinstance(n, list) else [] #if n is a list, return n, else return an empty list
mock_evaluate = lambda n: n

class ToyState:
    def __init__(self, tree, turn = 0):
        self.tree = tree
        self.turn = turn

    def winner(self):
        return None


toy_moves = lambda s: list(range(len(s.tree))) if isinstance(s.tree, list) else []  # a move = index of the child
toy_apply = lambda s, m: ToyState(s.tree[m], 1 - s.turn)
toy_eval = lambda s, player, weights = None: s.tree

def mock_leaves(n):
    """All leaf values under a toy-tree node."""
    return [x for c in n for x in mock_leaves(c)] if isinstance(n, list) else [n]


toy_avg_eval = lambda s, player, weights = None: sum(mock_leaves(s.tree)) / len(mock_leaves(s.tree))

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

class TestSearchRoot(unittest.TestCase):
    def test_returns_move_and_stats(self):
        move, stats = search_root(ToyState([[3, 5], [2, 9]]), 2, None, True, toy_moves, toy_apply, toy_eval)
        self.assertEqual(move, 0)  # min(3,5)=3 beats min(2,9)=2
        self.assertIsInstance(stats, SearchStats)
        self.assertEqual(stats.depth, 2)
        self.assertEqual(stats.nodes, 6)
        self.assertGreaterEqual(stats.seconds, 0)

    def test_prune_off_same_move_more_nodes(self):
        tree = [[3, 5], [2, 9]]
        move_on, stats_on = search_root(ToyState(tree), 2, None, True, toy_moves, toy_apply, toy_eval)
        move_off, stats_off = search_root(ToyState(tree), 2, None, False, toy_moves, toy_apply, toy_eval)
        self.assertEqual(move_on, move_off)
        self.assertEqual(stats_off.nodes, 7)
        self.assertLess(stats_on.nodes, stats_off.nodes)

    def test_depth3(self):
        tree = [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
        move_on, stats_on = search_root(ToyState(tree), 3, None, True, toy_moves, toy_apply, toy_eval)
        move_off, stats_off = search_root(ToyState(tree), 3, None, False, toy_moves, toy_apply, toy_eval)
        self.assertEqual(move_on, 0)
        self.assertEqual(move_off, 0)
        self.assertEqual(stats_on.nodes, 11)
        self.assertEqual(stats_off.nodes, 15)

    def test_picks_second_move(self):
        for prune in (True, False):
            move, _ = search_root(ToyState([[1, 2], [6, 4]]), 2, None, prune, toy_moves, toy_apply, toy_eval)
            self.assertEqual(move, 1)  # min(6,4)=4 beats min(1,2)=1

    def test_tie_keeps_first_move(self):
        for prune in (True, False):
            move, _ = search_root(ToyState([[4, 5], [4, 9]]), 2, None, prune, toy_moves, toy_apply, toy_eval)
            self.assertEqual(move, 0)

    def test_eval_gets_root_player_and_weights(self):
        seen = []

        def record_eval(s, player, weights = None):
            seen.append((player, weights))
            return s.tree

        search_root(ToyState([[3, 5], [2, 9]], 1), 2, {"bonus": 1}, True, toy_moves, toy_apply, record_eval)
        self.assertGreater(len(seen), 0)
        for player, weights in seen:
            self.assertEqual(player, 1)
            self.assertEqual(weights, {"bonus": 1})

    def test_no_moves_returns_none(self):
        move, stats = search_root(ToyState(7), 2, None, True, toy_moves, toy_apply, toy_eval)
        self.assertIsNone(move)
        self.assertEqual(stats.nodes, 1)

class TestMoveOrdering(unittest.TestCase):
    def test_same_best_move_fewer_nodes_on_three_positions(self):
        samples = [
            ([[3, 5], [9, 2]], 2, 0, 7, 7, 6),
            ([[4, 6], [8, 1], [7, 2], [5, 9]], 2, 3, 13, 13, 11),
            ([[[5, 4], [9, 8]], [[7, 6], [1, 2]]], 3, 0, 15, 14, 11),
        ]
        for tree, depth, best, nodes_plain, nodes_unordered, nodes_ordered in samples:
            move_plain, stats_plain = search_root(ToyState(tree), depth, None, False, toy_moves, toy_apply, toy_avg_eval)
            move_ordered, stats_ordered = search_root(ToyState(tree), depth, None, True, toy_moves, toy_apply, toy_avg_eval)
            _, stats_unordered = run_minimax(tree, depth, mock_successors, mock_evaluate, prune=True)
            self.assertEqual(move_plain, best)
            self.assertEqual(move_ordered, best)
            self.assertEqual(stats_plain.nodes, nodes_plain)
            self.assertEqual(stats_unordered.nodes, nodes_unordered)
            self.assertEqual(stats_ordered.nodes, nodes_ordered)
            self.assertLess(stats_ordered.nodes, stats_unordered.nodes)

    def test_ties_still_keep_first_move(self):
        for prune in (True, False):
            move, _ = search_root(ToyState([[4, 5], [4, 9]]), 2, None, prune, toy_moves, toy_apply, toy_avg_eval)
            self.assertEqual(move, 0)

def engine_ready():
    """True when L1's pawn_moves is implemented."""
    try:
        legal_moves(State())
        return True
    except NotImplementedError:
        return False

@unittest.skipUnless(engine_ready(), "L1 pawn_moves is not implemented yet")
class TestBestMoveEngineOrdering(unittest.TestCase):
    def test_same_move_fewer_nodes_on_three_positions(self):
        positions = [
            State(),
            State(pos={0: (5, 4), 1: (3, 4)}),
            State(pos={0: (6, 2), 1: (2, 6)}, turn=1),
        ]
        for state in positions:
            move_plain, stats_plain = best_move(state, 2, None, False)
            move, stats = best_move(state, 2, None, True)
            self.assertEqual(move, move_plain)
            self.assertLess(stats.nodes, stats_plain.nodes)

if __name__ == "__main__":
    unittest.main()
