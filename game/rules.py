"""Move rules. Shared file: L1 edits the pawn functions, L2 edits the wall functions."""
from game.pathfinding import shortest_path
from game.board import State, can_step


# ---- L1: pawn functions ----
def pawn_moves(state) -> list:
    """Every cell the player to move can reach this turn, including jumps."""
    r, c = state.pos[state.turn]
    opponent = state.pos[1 - state.turn]
    moves = []
    directions = (("up", -1, 0), ("down", 1, 0), ("left", 0, -1), ("right", 0, 1))
    perpendicular = {
        "up": ("left", "right"),
        "down": ("left", "right"),
        "left": ("up", "down"),
        "right": ("up", "down"),
    }
    steps = {name: (dr, dc) for name, dr, dc in directions}
    for direction, dr, dc in directions:
        if not can_step(state, (r, c), direction):
            continue
        nr, nc = r + dr, c + dc
        if (nr, nc) == opponent:
            if can_step(state, (nr, nc), direction):
                moves.append((nr + dr, nc + dc))
            else:
                for side in perpendicular[direction]:
                    sdr, sdc = steps[side]
                    if can_step(state, (nr, nc), side):
                        moves.append((nr + sdr, nc + sdc))
        else:
            moves.append((nr, nc))
    return moves

def legal_moves(state) -> list:
    """All legal pawn moves and walls as Move tuples (131 at the start)."""
    moves = [("move", cell) for cell in pawn_moves(state)]
    for orientation in ("H", "V"):
        for r in range(8):
            for c in range(8):
                wall = (orientation, r, c)
                if wall_error(state, wall) is None:
                    moves.append(("wall", wall))
    return moves


# ---- L2: wall functions ----
def wall_cells(wall) -> tuple:
    """Return the two cells (row, col) that the wall touches."""
    orientation, r, c = wall
    if orientation == 'H':
        return ((r, c), (r, c + 1))
    return ((r, c), (r + 1, c))


def wall_error(state, wall) -> str:
    """Return the first error code for the wall, or None if no error is found."""
    orientation, r, c = wall

    # Check 1: the wall must be inside the board
    if orientation not in ('H', 'V') or r < 0 or r > 7 or c < 0 or c > 7:
        return 'OUT_OF_RANGE'

    # Check 2: the player to move must have walls left
    if state.walls_left[state.turn] == 0:
        return 'NO_WALLS_LEFT'

    # Check 3: no wall of the same orientation in the same or a neighbouring slot
    if orientation == 'H':
        same_line = [('H', r, c - 1), ('H', r, c), ('H', r, c + 1)]
    else:
        same_line = [('V', r - 1, c), ('V', r, c), ('V', r + 1, c)]
    for other in same_line:
        if other in state.walls:
            return 'OVERLAPS'

    # Check 4: no wall of the other orientation with the same centre
    other_orientation = 'V' if orientation == 'H' else 'H'
    if (other_orientation, r, c) in state.walls:
        return 'CROSSES'

    # Check 5: the wall must not leave either player without a path
    after = State(pos=state.pos, walls=state.walls | {wall})
    if shortest_path(after, 0) is None:
        return 'TRAPS_PLAYER_A'
    if shortest_path(after, 1) is None:
        return 'TRAPS_PLAYER_B'

    return None
