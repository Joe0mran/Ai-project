"""Candidate moves for the search (owner: L4)."""
from game.board import State
from game.rules import pawn_moves, wall_error


def walls_near(cell: tuple, radius: int = 2) -> list:
    """Wall slots near a cell."""
    raise NotImplementedError("L4: Day 4")


def candidate_moves(state: State) -> list:
    """Return pawn moves as Move tuples; wall candidates are not included yet."""
    return [("move", cell) for cell in pawn_moves(state)]
