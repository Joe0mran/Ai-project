
"""Position evaluation (owner: L4)."""

from game.board import State
from game.pathfinding import path_len_for


DEFAULT_WEIGHTS = {
    "path_diff": 10,
    "walls_diff": 1
}


def evaluate(
    state: State,
    player: int,
    weights: dict[str, float] | None = None
) -> float:
    """Higher is better for player. +1000 / -1000 for a win / loss. Unknown weight keys are ignored."""

    # Identify the opponent.
    other = 1 - player

    # Check if the game has already ended.
    winner = state.winner()

    if winner == player:
        return 1000.0

    if winner == other:
        return -1000.0

    # Copy default weights to avoid modifying the original dictionary.
    w = DEFAULT_WEIGHTS.copy()

    # Override known weights only.
    # Unknown keys are ignored, and missing keys keep their defaults.
    if weights is not None:
        for key in DEFAULT_WEIGHTS:
            if key in weights:
                w[key] = weights[key]

    # Calculate shortest path lengths using L2's pathfinding function.
    player_path = path_len_for(state, player)
    opponent_path = path_len_for(state, other)

    # Calculate path difference.
    path_diff = opponent_path - player_path

    # Calculate remaining walls difference.
    walls_diff = (
        state.walls_left[player]
        - state.walls_left[other]
    )

    # Calculate the final heuristic score.
    score = (
        w["path_diff"] * path_diff
        + w["walls_diff"] * walls_diff
    )

    return float(score)
