
"""Position evaluation (owner: L4)."""

from game.board import N, can_step
from game.pathfinding import path_len_for


# Selected after the L4 Day 8 weight sweep. All three tested configurations
# tied on win rate, so keep the balanced baseline as the conservative default.
DEFAULT_WEIGHTS = {
    "path_diff": 10,
    "walls_diff": 1,
    "wall_advantage": 0.0,
}


def evaluate(state, player, weights = None) -> float:
    """Evaluate the position from the given player's perspective."""

    other = 1 - player

    winner = state.winner()

    if winner == player:
        return 1000.0

    if winner == other:
        return -1000.0

    w = DEFAULT_WEIGHTS.copy()

    if weights is not None:
        for key in DEFAULT_WEIGHTS:
            if key in weights:
                w[key] = weights[key]

    player_path = path_len_for(state, player)
    opponent_path = path_len_for(state, other)

    path_diff = opponent_path - player_path

    walls_diff = (
        state.walls_left[player]
        - state.walls_left[other]
    )

    wall_blocks = {
        player: 0,
        other: 0,
    }

    for current_player in (player, other):
        row, col = state.pos[current_player]
        blocked_count = 0

        for direction, row_delta, col_delta in (
            ("up", -1, 0),
            ("down", 1, 0),
            ("left", 0, -1),
            ("right", 0, 1),
        ):
            next_row = row + row_delta
            next_col = col + col_delta

            inside_board = (
                0 <= next_row < N
                and 0 <= next_col < N
            )

            if inside_board and not can_step(
                state,
                (row, col),
                direction,
            ):
                blocked_count += 1

        wall_blocks[current_player] = blocked_count

    wall_advantage = (
        wall_blocks[other]
        - wall_blocks[player]
    )

    score = (
        w["path_diff"] * path_diff
        + w["walls_diff"] * walls_diff
        + w["wall_advantage"] * wall_advantage
    )

    return float(score)
