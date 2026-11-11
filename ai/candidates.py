"""Candidate moves for the search (owner: L4)."""
from game.board import State
from game.rules import pawn_moves, wall_error


def walls_near(cell: tuple, radius: int = 2) -> list:
    """Wall slots near a cell."""
    raise NotImplementedError("L4: Day 4")


def candidate_moves(state: State) -> list:
    """Pawn moves plus a pruned set of walls, as Move tuples."""
    raise NotImplementedError("L4: Day 3 (stub), Day 6 (real)")
