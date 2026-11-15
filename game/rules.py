"""Move rules. Shared file: L1 edits the pawn functions, L2 edits the wall functions."""
from game.board import apply, can_step
from game.pathfinding import shortest_path, path_len_for


# ---- L1: pawn functions ----
def pawn_moves(state) -> list:
    """Every cell the player to move can reach this turn, including jumps."""
    raise NotImplementedError("L1: Day 5 (steps), Day 6 (straight jump), Day 7 (diagonal jump)")


def legal_moves(state) -> list:
    """All legal pawn moves and walls as Move tuples (131 at the start)."""
    raise NotImplementedError("L1: Day 8")


# ---- L2: wall functions ----
def wall_error(state, wall) -> str:
    """None if the wall is legal, otherwise one error code (contract section 7). Returns str or None."""
    raise NotImplementedError("L2: Day 4 (range, walls left, overlap), Day 5 (crossing), Day 6 (trapping)")
