"""Position evaluation (owner: L4)."""
from game.board import State
from game.pathfinding import path_len_for

DEFAULT_WEIGHTS = {"path_diff": 10, "walls_diff": 1}


def evaluate(state: State, player: int, weights: dict = None) -> float:
    """Higher is better for player. +1000 / -1000 for a win / loss. Unknown weight keys are ignored."""
    raise NotImplementedError("L4: Day 2")
