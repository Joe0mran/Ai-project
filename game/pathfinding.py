
from collections import deque
from functools import lru_cache
from game.board import N, GOAL_ROW, can_step  # noqa: F401  (tests swap pathfinding.can_step; BFS uses the equivalent edge set below)

_MOVES = (
    ("up", -1, 0),
    ("down", 1, 0),
    ("left", 0, -1),
    ("right", 0, 1),
)


@lru_cache(maxsize=8192)
def _blocked_edges(walls) -> frozenset:
    """Set of (cell, neighbour) pairs, in both directions, that the walls block."""
    blocked = set()
    for orientation, r, c in walls:
        if orientation == "H":      # wall under row r: cuts the vertical steps in columns c and c+1
            for col in (c, c + 1):
                blocked.add(((r, col), (r + 1, col)))
                blocked.add(((r + 1, col), (r, col)))
        else:                       # wall right of column c: cuts the horizontal steps in rows r and r+1
            for row in (r, r + 1):
                blocked.add(((row, c), (row, c + 1)))
                blocked.add(((row, c + 1), (row, c)))
    return frozenset(blocked)


def shortest_path(state, player) -> list:
    """BFS shortest path from state.pos[player] to any cell in the goal row.

    Pawns and jumps are ignored; only board edges and walls block movement.
    Returns (row, col) cells, start included, or None if completely blocked.
    """
    path = _search(state.pos[player], GOAL_ROW[player], state.walls)
    return None if path is None else list(path)


@lru_cache(maxsize=65536)
def _search(start, goal_row, walls):
    """Cached BFS: the same (start, goal, walls) comes up again and again during a search."""
    if start[0] == goal_row:
        return (start,)

    blocked = _blocked_edges(walls)
    parents = {start: None}
    queue = deque([start])

    while queue:
        cell = queue.popleft()
        r, c = cell
        for _, dr, dc in _MOVES:
            nxt = (r + dr, c + dc)
            if not (0 <= nxt[0] < N and 0 <= nxt[1] < N):
                continue
            if nxt in parents:
                continue
            if (cell, nxt) in blocked:
                continue
            parents[nxt] = cell
            if nxt[0] == goal_row:
                return tuple(_reconstruct(parents, nxt))
            queue.append(nxt)

    return None


def path_len_for(state, player) -> int:
    """Number of steps (len(path) - 1) of the shortest path, or None if blocked."""
    path = shortest_path(state, player)
    if path is None:
        return None
    return len(path) - 1


def _reconstruct(parents, end) -> list:
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = parents[cur]
    path.reverse()
    return path