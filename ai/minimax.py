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

def minimax(state, depth, maximizing, successors, evaluate, stats) -> float:
    """Plain minimax value of state."""
    stats.nodes += 1
    children = successors(state)
    if depth == 0 or not children:
        return evaluate(state)
    values = [minimax(c, depth - 1, not maximizing, successors, evaluate, stats)
              for c in children]
    return max(values) if maximizing else min(values)


def run_minimax(state, depth, successors, evaluate) -> tuple:
    """Run minimax from a maximizing root. Returns (value, SearchStats)."""
    stats = SearchStats(depth=depth)
    start = time.perf_counter()
    value = minimax(state, depth, True, successors, evaluate, stats) #assumes that AI always plays first
    stats.seconds = time.perf_counter() - start #calculate the excution time
    return value, stats

def best_move(state, depth = 2, weights = None, prune = True, time_limit = None) -> tuple:
    """Return (move, SearchStats). No global counters."""
    raise NotImplementedError("L3: Day 2 (plain minimax), Day 3 (alpha-beta), Day 4 (this signature), Day 5 (real engine)")
