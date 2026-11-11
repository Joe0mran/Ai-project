"""Shortest paths with BFS (owner: L2). Pawns are ignored; only walls and the board edge count."""
from game.board import N, GOAL_ROW, can_step


def shortest_path(state, player: int):
    """List of cells from the pawn's cell (included) to the nearest goal cell, or None if no path."""
    raise NotImplementedError("L2: Day 2")


def path_len_for(state, player: int):
    """Number of steps (len(path) - 1), or None."""
    raise NotImplementedError("L2: Day 3")
