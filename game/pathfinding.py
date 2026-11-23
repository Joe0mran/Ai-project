
from collections import deque
from game.board import N, GOAL_ROW, can_step

_MOVES = (
    ("up", -1, 0),
    ("down", 1, 0),
    ("left", 0, -1),
    ("right", 0, 1),
)


def shortest_path(state, player) -> list:
    """BFS shortest path from state.pos[player] to any cell in the goal row.

    Pawns and jumps are ignored; only board edges and walls block movement.
    Returns (row, col) cells, start included, or None if completely blocked.
    """
    start = state.pos[player]
    goal_row = GOAL_ROW[player]

    if start[0] == goal_row:
        return [start]

    parents = {start: None}
    queue = deque([start])

    while queue:
        cell = queue.popleft()
        r, c = cell
        for direction, dr, dc in _MOVES:
            nxt = (r + dr, c + dc)
            if not (0 <= nxt[0] < N and 0 <= nxt[1] < N):
                continue
            if nxt in parents:
                continue
            if not can_step(state, cell, direction):
                continue
            parents[nxt] = cell
            if nxt[0] == goal_row:
                return _reconstruct(parents, nxt)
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