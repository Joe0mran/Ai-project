
"""Experiments. L3 owns the pruning and depth experiments, L4 owns the greedy opponent and weight sweep.
Each person adds their own functions only, so merges never conflict."""

from ai.minimax import best_move
from game.board import State, apply
from game.pathfinding import shortest_path
from game.rules import pawn_moves


def play_match(n) -> float:
    """Play n games of AI versus greedy and return the AI win rate."""

    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer.")

    ai_wins = 0

    for _ in range(n):
        state = State()

        while state.winner() is None:

            if state.turn == 1:
                # Player 1 is the AI and uses Minimax.
                move, _ = best_move(state)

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
