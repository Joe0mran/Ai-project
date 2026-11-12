from __future__ import annotations

from collections import deque
from typing import Any

from game.board import N, GOAL_ROW, can_step

Cell = tuple[int, int]

# (direction, d_row, d_col). Fixed order keeps results deterministic.
_MOVES: tuple[tuple[str, int, int], ...] = (
    ("up", -1, 0),
    ("down", 1, 0),
    ("left", 0, -1),
    ("right", 0, 1),
)


def shortest_path(state: Any, player: int) -> list[tuple[int, int]] | None:
    """BFS shortest path from state.pos[player] to any cell in the goal row.

    Pawns and jumps are ignored; only board edges and walls block movement.
    Returns (row, col) cells, start included, or None if completely blocked.
    """
    start: Cell = (state.pos[player][0], state.pos[player][1])
    goal_row: int = GOAL_ROW[player]

    if start[0] == goal_row:
        return [start]

    parents: dict[Cell, Cell | None] = {start: None}
    queue: deque[Cell] = deque([start])

    while queue:
        cell = queue.popleft()
        r, c = cell
        for direction, dr, dc in _MOVES:
            nxt: Cell = (r + dr, c + dc)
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


def _reconstruct(parents: dict[Cell, Cell | None], end: Cell) -> list[Cell]:
    path: list[Cell] = []
    cur: Cell | None = end
    while cur is not None:
        path.append(cur)
        cur = parents[cur]
    path.reverse()
    return path

#def path_len_for(state, player: int):
#   """Number of steps (len(path) - 1), or None."""
#  raise NotImplementedError("L2: Day 3")
