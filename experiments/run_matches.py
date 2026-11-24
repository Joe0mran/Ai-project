
"""Experiments. L3 owns the pruning and depth experiments, L4 owns the greedy opponent and weight sweep.
Each person adds their own functions only, so merges never conflict."""

from ai.minimax import best_move
from game.board import State, apply
from game.pathfinding import shortest_path
from game.rules import pawn_moves


def play_match(n, weights = None, alternate_start = False) -> float:
    """Play n AI-versus-greedy games and return the AI win rate."""

    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer.")

    ai_wins = 0

    for game_index in range(n):
        if alternate_start:
            # Balance first-move advantage across the games in an experiment.
            state = State(turn = game_index % 2)
        else:
            state = State()

        while state.winner() is None:

            if state.turn == 1:
                # Player 1 is the AI and uses Minimax.
                move, _ = best_move(state, weights = weights)

                if move is None:
                    raise RuntimeError(
                        "Minimax returned no move for a nonterminal state."
                    )

            else:
                # Player 0 is the greedy opponent.
                path = shortest_path(state, 0)

                if path is None or len(path) < 2:
                    raise RuntimeError(
                        "Greedy player has no valid path to its goal."
                    )

                legal_cells = pawn_moves(state)
                next_cell = path[1]

                # Follow the first shortest-path step when it is legal.
                if next_cell in legal_cells:
                    move = ("move", next_cell)

                else:
                    # The shortest path ignores pawns.
                    # If its next cell is occupied, choose the legal pawn
                    # move that leaves the shortest remaining path.
                    alternatives = []

                    for cell in legal_cells:
                        candidate_state = apply(
                            state,
                            ("move", cell),
                        )

                        candidate_path = shortest_path(
                            candidate_state,
                            0,
                        )

                        if candidate_path is not None:
                            alternatives.append(
                                (len(candidate_path), cell)
                            )

                    if not alternatives:
                        raise RuntimeError(
                            "Greedy player has no legal pawn move."
                        )

                    _, next_cell = min(alternatives)
                    move = ("move", next_cell)

            state = apply(state, move)

        if state.winner() == 1:
            ai_wins += 1

    return ai_wins / n


def run_weight_sweep() -> dict:
    """Run three 10-game AI-versus-greedy experiments with different weights."""

    games_per_set = 10
    weight_sets = (
        (
            "Balanced (default)",
            {
                "path_diff": 10,
                "walls_diff": 1,
                "wall_advantage": 0.0,
            },
        ),
        (
            "Path-focused",
            {
                "path_diff": 20,
                "walls_diff": 1,
                "wall_advantage": 0.0,
            },
        ),
        (
            "Wall-focused",
            {
                "path_diff": 10,
                "walls_diff": 2,
                "wall_advantage": 2.0,
            },
        ),
    )

    results = {}

    for name, weights in weight_sets:
        win_rate = play_match(
            games_per_set,
            weights = weights,
            alternate_start = True,
        )
        ai_wins = round(win_rate * games_per_set)

        results[name] = {
            "weights": weights.copy(),
            "games": games_per_set,
            "ai_wins": ai_wins,
            "greedy_wins": games_per_set - ai_wins,
            "win_rate": win_rate,
        }

    return results
