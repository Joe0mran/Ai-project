
"""Candidate move generation (owner: L4)."""

from game.rules import pawn_moves, wall_error


def walls_near(cell, radius = 2) -> list:
    """Return valid horizontal and vertical wall slots in a square radius of a cell."""
    row, col = cell

    if radius < 0:
        return []

    min_row = max(0, row - radius)
    max_row = min(7, row + radius)
    min_col = max(0, col - radius)
    max_col = min(7, col + radius)

    wall_slots = []

    for wall_row in range(min_row, max_row + 1):
        for wall_col in range(min_col, max_col + 1):
            wall_slots.append(("H", wall_row, wall_col))
            wall_slots.append(("V", wall_row, wall_col))

    return wall_slots


def candidate_moves(state) -> list:
    """Return pawn moves and nearby legal wall moves for the current state."""
    moves = [
        ("move", cell)
        for cell in pawn_moves(state)
    ]

    wall_candidates = set()

    for player in (0, 1):
        wall_candidates.update(walls_near(state.pos[player]))

    for wall in sorted(wall_candidates):
        if wall_error(state, wall) is None:
            moves.append(("wall", wall))

    return moves
