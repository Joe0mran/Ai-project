import time

from game.board import apply
from ai.candidates import candidate_moves
from ai.heuristic import evaluate


class SearchStats:

    def __init__(self, nodes = 0, depth = 0, seconds = 0.0):
        self.nodes = nodes
        self.depth = depth
        self.seconds = seconds


def minimax(state, depth, maximizing, successors, evaluate, stats, prune = True, alpha = float("-inf"), beta = float("inf")) -> float:
    stats.nodes += 1
    if depth == 0:
        return evaluate(state)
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
    stats = SearchStats(depth = depth)
    start = time.perf_counter()
    value = minimax(state, depth, True, successors, evaluate, stats, prune)
    stats.seconds = time.perf_counter() - start
    return value, stats


def search_root(state, depth, weights, prune, moves_fn, apply_fn, eval_fn) -> tuple:
    me = state.turn
    search_depth = depth
    stats = SearchStats(depth = search_depth)
    start = time.perf_counter()

    def successors(s):
        if s.winner() is not None:
            return []
        children = [apply_fn(s, m) for m in moves_fn(s)]
        if prune:
            children = sorted(children, key = score, reverse = (s.turn == me))
        return children

    def score(s):
        return eval_fn(s, me, weights)

    stats.nodes += 1
    chosen = None
    alpha = float("-inf")
    if state.winner() is None:
        for move in moves_fn(state):
            child = apply_fn(state, move)
            value = minimax(child, search_depth - 1, False, successors, score, stats, prune, alpha, float("inf"))
            if chosen is None or value > alpha:
                chosen = move
                alpha = value
    stats.seconds = time.perf_counter() - start
    return chosen, stats

def best_move(state, depth = 1, weights = None, prune = True, time_limit = None) -> tuple:
    if time_limit is None:
        return search_root(state, depth, weights, prune, candidate_moves, apply, evaluate)
    start = time.perf_counter()
    deadline = start + time_limit
    can_stop = [False]

    def check():
        if can_stop[0] and time.perf_counter() > deadline:
            raise TimeoutError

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
            break
        chosen = move
        done_depth = d
        total_nodes += stats.nodes
    return chosen, SearchStats(nodes = total_nodes, depth = done_depth, seconds = time.perf_counter() - start)
