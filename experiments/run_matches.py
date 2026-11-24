
"""Experiments. L3 owns the pruning and depth experiments, L4 owns the greedy opponent and weight sweep.
Each person adds their own functions only, so merges never conflict."""

from ai.minimax import best_move
from game.board import State, apply
from pathlib import Path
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


def run_pruning_experiment():
    """Compare minimax with and without alpha-beta pruning."""

    positions = {
        "P1": State(pos={0: (8, 4), 1: (0, 4)}, turn=1),
        "P2": State(pos={0: (8, 2), 1: (1, 6)}, turn=1),
        "P3": State(pos={0: (7, 1), 1: (2, 7)}, turn=1),
        "P4": State(pos={0: (6, 6), 1: (3, 2)}, turn=1),
        "P5": State(pos={0: (5, 4), 1: (4, 5)}, turn=1),
    }

    depths = [1, 2, 3]

    rows = []
    all_moves_match = True

    for position_name, state in positions.items():

        for depth in depths:

            # Run without Alpha-Beta Pruning
            move_off, stats_off = best_move(
                state, depth, None, False
            )

            # Run with Alpha-Beta Pruning
            move_on, stats_on = best_move(
                state, depth, None, True
            )

            same_move = move_off == move_on

            if not same_move:
                all_moves_match = False

            rows.append(
                f"| {position_name} | {depth} "
                f"| {stats_off.nodes} | {stats_off.seconds:.6f} "
                f"| {move_off} "
                f"| {stats_on.nodes} | {stats_on.seconds:.6f} "
                f"| {move_on} | {'YES' if same_move else 'NO'} |"
            )

            print(
                f"{position_name}, depth {depth}: "
                f"OFF={stats_off.nodes} nodes, "
                f"ON={stats_on.nodes} nodes, "
                f"same move={same_move}"
            )

    # Create the Markdown report
    report = [
        "# Alpha-Beta Pruning Experiment",
        "",
        "## Experiment setup",
        "",
        "- Algorithm: Minimax",
        "- Comparison: Alpha-Beta Pruning ON vs OFF",
        "- Positions: 5",
        "- Search depths: 1, 2, 3",
        "- Total comparisons: 15",
        "- Root player: Player 1 (AI)",
        "",
        "## Results",
        "",
        "| Position | Depth | Nodes OFF | Seconds OFF | Best Move OFF | Nodes ON | Seconds ON | Best Move ON | Same Move |",
        "|---|---:|---:|---:|---|---:|---:|---|---|",
        *rows,
        "",
        "## Conclusion",
        "",
        f"- All best moves match: {'YES' if all_moves_match else 'NO'}",
        "- Compare the node counts and execution times to evaluate pruning.",
    ]

    output_path = Path("docs/experiments.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("\nExperiment completed.")
    print(f"Results saved to: {output_path}")
    print(f"All best moves match: {all_moves_match}")


if __name__ == "__main__":
    run_pruning_experiment()
