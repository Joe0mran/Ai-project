"""Minimax and alpha-beta search (owner: L3)."""
from game.board import apply
from ai.candidates import candidate_moves
from ai.heuristic import evaluate
import time


class SearchStats:
    """Counters for one search."""

    def __init__(self, nodes = 0, depth = 0, seconds = 0.0):
        self.nodes = nodes
        self.depth = depth
        self.seconds = seconds

def minimax(state, depth, maximizing, successors, evaluate, stats, prune = True, alpha = float("-inf"), beta = float("inf")) -> float:
    """Minimax value of state, with alpha-beta pruning when prune is True."""
    stats.nodes += 1
    children = successors(state)
    if depth == 0 or not children:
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
    stats = SearchStats(depth=depth)
    start = time.perf_counter()
    value = minimax(state, depth, True, successors, evaluate, stats, prune) #assumes that AI always plays first
    stats.seconds = time.perf_counter() - start #calculate the excution time
    return value, stats

def best_move(state, depth = 2, weights = None, prune = True, time_limit = None) -> tuple:
    """Return (move, SearchStats). No global counters."""
    raise NotImplementedError("L3: Day 2 (plain minimax), Day 3 (alpha-beta), Day 4 (this signature), Day 5 (real engine)")
