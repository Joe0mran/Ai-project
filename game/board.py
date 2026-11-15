"""Board and state (owner: L1). Imports nothing from the project."""

N = 9                                   # board is N x N, cells (row, col), row 0 is the top
START = {0: (8, 4), 1: (0, 4)}          # player 0 = A (human), player 1 = B (AI)
GOAL_ROW = {0: 0, 1: 8}                 # A wins on row 0, B wins on row 8
WALLS_PER_PLAYER = 10


class State:
    """Immutable snapshot: pos, walls, walls_left, turn (contract section 4)."""

    def __init__(self, pos = None, walls = None, walls_left = None, turn = 0):
        """Create a game state; omitted arguments keep their start values."""
        self.pos = dict(pos) if pos is not None else dict(START)
        self.walls = frozenset(walls) if walls is not None else frozenset()
        self.walls_left = dict(walls_left) if walls_left is not None else {0: WALLS_PER_PLAYER, 1: WALLS_PER_PLAYER}
        self.turn = turn

    def winner(self) -> int:
        """Return 0, 1, or None."""
        if self.pos[0][0] == GOAL_ROW[0]:
            return 0
        if self.pos[1][0] == GOAL_ROW[1]:
            return 1
        return None


def can_step(state, cell, direction) -> bool:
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


def apply(state, move) -> State:
    """Return a NEW State after the move. Assumes the move is legal."""
    if move[0] == "wall":
        walls = state.walls | {move[1]}
        walls_left = dict(state.walls_left)
        walls_left[state.turn] -= 1
        return State(pos=dict(state.pos), walls=walls, walls_left=walls_left, turn=1 - state.turn)
    pos = dict(state.pos)
    pos[state.turn] = move[1]
    return State(pos=pos, walls=state.walls, walls_left=state.walls_left, turn=1 - state.turn)


