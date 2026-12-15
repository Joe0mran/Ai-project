from collections import deque
from functools import lru_cache
from game.board import N, GOAL_ROW, can_step

_MOVES = (
    ("up", -1, 0),
    ("down", 1, 0),
    ("left", 0, -1),
    ("right", 0, 1),
)


@lru_cache(maxsize=8192)
def _blocked_edges(walls) -> frozenset:
    blocked = set()
    for orientation, r, c in walls:
        if orientation == "H":
            for col in (c, c + 1):
                blocked.add(((r, col), (r + 1, col)))
                blocked.add(((r + 1, col), (r, col)))
        else:
            for row in (r, r + 1):
                blocked.add(((row, c), (row, c + 1)))
                blocked.add(((row, c + 1), (row, c)))
    return frozenset(blocked)


def shortest_path(state, player) -> list:
    path = _search(state.pos[player], GOAL_ROW[player], state.walls)
    return None if path is None else list(path)


@lru_cache(maxsize=65536)
def _search(start, goal_row, walls):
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