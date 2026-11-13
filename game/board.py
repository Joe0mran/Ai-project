"""Board and state (owner: L1). Imports nothing from the project."""

N = 9                                   # board is N x N, cells (row, col), row 0 is the top
START = {0: (8, 4), 1: (0, 4)}          # player 0 = A (human), player 1 = B (AI)
GOAL_ROW = {0: 0, 1: 8}                 # A wins on row 0, B wins on row 8
WALLS_PER_PLAYER = 10


class State:
    """Immutable snapshot: pos, walls, walls_left, turn (contract section 4)."""

    def __init__(
        self,
        pos: dict[int, tuple[int, int]] | None = None,
        walls: frozenset[tuple[str, int, int]] | None = None,
        walls_left: dict[int, int] | None = None,
        turn: int = 0,
    ):
        """Create a game state; omitted arguments keep their start values."""
        self.pos = dict(pos) if pos is not None else dict(START)
        self.walls = frozenset(walls) if walls is not None else frozenset()
        self.walls_left = dict(walls_left) if walls_left is not None else {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER}
        self.turn = turn

    def winner(self) -> int | None:
        """Return 0, 1, or None."""
        raise NotImplementedError("L1: Day 3")


def can_step(state: State, cell: tuple, direction: str) -> bool:
    """True if no wall or board edge blocks one step from cell. direction: 'up' | 'down' | 'left' | 'right'."""
    r, c = cell
    steps = {"up": (-1, 0), "down": (1, 0), "left": (0, -1), "right": (0, 1)}
    if direction not in steps:
        raise ValueError(f"unknown direction: {direction!r}")
    dr, dc = steps[direction]
    nr, nc = r + dr, c + dc
    if not (0 <= nr < N and 0 <= nc < N):
        return False
    if direction == "up":
        blockers = (("H", r - 1, c), ("H", r - 1, c - 1))
    elif direction == "down":
        blockers = (("H", r, c), ("H", r, c - 1))
    elif direction == "left":
        blockers = (("V", r, c - 1), ("V", r - 1, c - 1))
    else:
        blockers = (("V", r, c), ("V", r - 1, c))
    return not any(wall in state.walls for wall in blockers)


def apply(state: State, move: tuple) -> State:
    """Return a NEW State after the move. Assumes the move is legal."""
    raise NotImplementedError("L1: Day 3 (pawn moves), Day 4 (wall moves)")
