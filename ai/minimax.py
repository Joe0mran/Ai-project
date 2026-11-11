"""Minimax and alpha-beta search (owner: L3)."""
from dataclasses import dataclass

from game.board import State, apply
from ai.candidates import candidate_moves
from ai.heuristic import evaluate


@dataclass
class SearchStats:
    nodes: int = 0
    depth: int = 0
    seconds: float = 0.0


def best_move(state: State, depth: int = 2, weights: dict = None, prune: bool = True, time_limit: float = None) -> tuple:
    """Return (move, SearchStats). No global counters."""
    raise NotImplementedError("L3: Day 2 (plain minimax), Day 3 (alpha-beta), Day 4 (this signature), Day 5 (real engine)")
