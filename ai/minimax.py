"""Minimax and alpha-beta search (owner: L3)."""
import time

from game.board import apply
from ai.candidates import candidate_moves
from ai.heuristic import evaluate


class SearchStats:
    """Counters for one search."""

    def __init__(self, nodes = 0, depth = 0, seconds = 0.0):
        self.nodes = nodes
        self.depth = depth
        self.seconds = seconds


def minimax(state, depth, maximizing, successors, evaluate, stats, prune = True, alpha = float("-inf"), beta = float("inf")) -> float:
    """Minimax value of state, with alpha-beta pruning when prune is True."""
    stats.nodes += 1
    if depth == 0:
        return evaluate(state)  # a leaf never needs its children
    children = successors(state)
    if not children:
        return evaluate(state)
    if maximizing:
        best = float("-inf")
        for c in children:
            value = minimax(c, depth - 1, False, successors, evaluate, stats, prune, alpha, beta)
            best = max(best, value)
            if prune:
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        return best
    best = float("inf")
    for c in children:
        value = minimax(c, depth - 1, True, successors, evaluate, stats, prune, alpha, beta)
        best = min(best, value)
        if prune:
            beta = min(beta, best)
            if alpha >= beta:
                break
    return best


def run_minimax(state, depth, successors, evaluate, prune = True) -> tuple:
    """Run minimax from a maximizing root. Returns (value, SearchStats)."""
    stats = SearchStats(depth = depth)
    start = time.perf_counter()
    value = minimax(state, depth, True, successors, evaluate, stats, prune)  # assumes that AI always plays first
    stats.seconds = time.perf_counter() - start  # calculate the execution time
    return value, stats


def search_root(state, depth, weights, prune, moves_fn, apply_fn, eval_fn) -> tuple:
    """Root of the search with the move generator, apply and evaluate passed in. Children are ordered when prune is True. Returns (move, SearchStats); move is None if there is nothing to play."""
    me = state.turn  # the root player maximises, the opponent minimises
    # search_depth = max(depth, 1)  # ensures depth is at least 1
    search_depth = depth  # ensures depth is at least 1
    stats = SearchStats(depth = search_depth)
    start = time.perf_counter()

    def successors(s):
        if s.winner() is not None:
            return []  # the game is over, so this is a leaf
        children = [apply_fn(s, m) for m in moves_fn(s)]  # apply each move to create the new board states
        if prune:  # move ordering: the player to move tries its best children first
            children = sorted(children, key = score, reverse = (s.turn == me))
        return children

    def score(s):
        return eval_fn(s, me, weights)

    stats.nodes += 1  # the root
    chosen = None
    alpha = float("-inf")
    if state.winner() is None:
        for move in moves_fn(state):  # the root keeps its original order, so ties pick the same move
            child = apply_fn(state, move)
            value = minimax(child, search_depth - 1, False, successors, score, stats, prune, alpha, float("inf"))
            if chosen is None or value > alpha:  # strict >, so ties keep the first move
                chosen = move
                alpha = value
    stats.seconds = time.perf_counter() - start
    return chosen, stats

# changed the default depth to 1 because the expermints showed that win rate is 100% at
# depth 1,2,3 so there is no need to go deeper and waste time. The default depth can be changed in the experiments/run_matches.py file.
def best_move(state, depth = 1, weights = None, prune = True, time_limit = None) -> tuple:
    """Return (move, SearchStats). With time_limit, search depth 1, 2, ... up to depth and return the move of the last completed depth; stats.depth is that depth and stats.nodes counts completed depths only."""
    if time_limit is None:
        return search_root(state, depth, weights, prune, candidate_moves, apply, evaluate)
    start = time.perf_counter()
    deadline = start + time_limit
    can_stop = [False]  # depth 1 always finishes, so there is always a move to return

    def check():
        if can_stop[0] and time.perf_counter() > deadline:
            raise TimeoutError  # abort the unfinished depth

    def moves_fn(s):
        check()
        return candidate_moves(s)

    def eval_fn(s, player, w = None):
        check()
        return evaluate(s, player, w)

    chosen = None
    done_depth = 0
    total_nodes = 0
    for d in range(1, max(depth, 1) + 1):
        can_stop[0] = d > 1
        try:
            move, stats = search_root(state, d, weights, prune, moves_fn, apply, eval_fn)
        except TimeoutError:
            break  # keep the move from the last completed depth
        chosen = move
        done_depth = d
        total_nodes += stats.nodes
    return chosen, SearchStats(nodes = total_nodes, depth = done_depth, seconds = time.perf_counter() - start)
