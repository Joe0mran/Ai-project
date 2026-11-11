"""Board and state (owner: L1). Imports nothing from the project."""

N = 9                                   # board is N x N, cells (row, col), row 0 is the top
START = {0: (8, 4), 1: (0, 4)}          # player 0 = A (human), player 1 = B (AI)
GOAL_ROW = {0: 0, 1: 8}                 # A wins on row 0, B wins on row 8
WALLS_PER_PLAYER = 10


class State:
    """Immutable snapshot: pos, walls, walls_left, turn (contract section 4)."""

    def __init__(self, pos=None, walls=None, walls_left=None, turn: int = 0):
        raise NotImplementedError("L1: Day 2")

    def winner(self):
        """Return 0, 1, or None."""
        raise NotImplementedError("L1: Day 3")


def can_step(state: State, cell: tuple, direction: str) -> bool:
    """True if no wall or board edge blocks one step from cell. direction: 'up' | 'down' | 'left' | 'right'."""
    raise NotImplementedError("L1: Day 2")


def apply(state: State, move: tuple) -> State:
    """Return a NEW State after the move. Assumes the move is legal."""
    raise NotImplementedError("L1: Day 3 (pawn moves), Day 4 (wall moves)")
