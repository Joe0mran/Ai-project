"""Experiments. L3 owns the pruning and depth experiments, L4 owns the greedy opponent and weight sweep.
Each person adds their own functions only, so merges never conflict."""

from ai.minimax import best_move
from game.board import State, apply
from pathlib import Path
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


def play_heuristic_comparison_game(weights, starting_player = 0) -> dict:
    """Play one Minimax-versus-Greedy game and collect L4 comparison metrics."""

    if starting_player not in (0, 1):
        raise ValueError("starting_player must be 0 or 1.")

    state = State(turn = starting_player)
    total_moves = 0
    ai_moves = 0
    ai_decision_seconds = 0.0

    while state.winner() is None:

        if state.turn == 1:
            move, stats = best_move(state, weights = weights)

            if move is None:
                raise RuntimeError(
                    "Minimax returned no move for a nonterminal state."
                )

            if stats is not None:
                ai_decision_seconds += stats.seconds
            ai_moves += 1

        else:
            # This is the same deterministic Greedy policy used by play_match.
            path = shortest_path(state, 0)

            if path is None or len(path) < 2:
                raise RuntimeError(
                    "Greedy player has no valid path to its goal."
                )

            legal_cells = pawn_moves(state)
            next_cell = path[1]

            if next_cell in legal_cells:
                move = ("move", next_cell)

            else:
                alternatives = []

                for cell in legal_cells:
                    candidate_state = apply(
                        state,
                        ("move", cell),
                    )
                    candidate_path = shortest_path(candidate_state, 0)

                    if candidate_path is not None:
                        alternatives.append((len(candidate_path), cell))

                if not alternatives:
                    raise RuntimeError(
                        "Greedy player has no legal pawn move."
                    )

                _, next_cell = min(alternatives)
                move = ("move", next_cell)

        state = apply(state, move)
        total_moves += 1

    return {
        "winner": state.winner(),
        "moves": total_moves,
        "ai_moves": ai_moves,
        "ai_decision_seconds": ai_decision_seconds,
    }


def run_heuristic_comparison(games_per_heuristic = 20) -> dict:
    """Compare path-only and path-plus-walls heuristics against the same Greedy opponent."""

    if (
        not isinstance(games_per_heuristic, int)
        or isinstance(games_per_heuristic, bool)
        or games_per_heuristic <= 0
    ):
        raise ValueError("games_per_heuristic must be a positive integer.")

    configurations = (
        (
            "A - Path only",
            {
                "path_diff": 10,
                "walls_diff": 0,
                "wall_advantage": 0.0,
            },
        ),
        (
            "B - Path + walls",
            {
                "path_diff": 10,
                "walls_diff": 1,
                "wall_advantage": 0.0,
            },
        ),
    )

    totals = {
        name: {
            "weights": weights.copy(),
            "games": games_per_heuristic,
            "ai_wins": 0,
            "greedy_wins": 0,
            "total_moves": 0,
            "total_ai_moves": 0,
            "total_ai_decision_seconds": 0.0,
        }
        for name, weights in configurations
    }

    for game_index in range(games_per_heuristic):
        # Alternate which configuration runs first to balance warm-cache effects.
        game_configurations = (
            configurations
            if game_index % 2 == 0
            else tuple(reversed(configurations))
        )
        starting_player = game_index % 2

        for name, weights in game_configurations:
            game_result = play_heuristic_comparison_game(
                weights,
                starting_player = starting_player,
            )
            result = totals[name]

            if game_result["winner"] == 1:
                result["ai_wins"] += 1
            else:
                result["greedy_wins"] += 1

            result["total_moves"] += game_result["moves"]
            result["total_ai_moves"] += game_result["ai_moves"]
            result["total_ai_decision_seconds"] += game_result["ai_decision_seconds"]

    results = {}

    for name, result in totals.items():
        games = result["games"]
        ai_moves = result["total_ai_moves"]
        results[name] = {
            "weights": result["weights"],
            "games": games,
            "ai_wins": result["ai_wins"],
            "greedy_wins": result["greedy_wins"],
            "average_game_length_moves": result["total_moves"] / games,
            "average_ai_move_time_seconds": (
                result["total_ai_decision_seconds"] / ai_moves
                if ai_moves else 0.0
            ),
            "total_ai_moves": ai_moves,
        }

    return results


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


def play_depth_game(depth):
    """Play one game and measure AI search time."""

    state = State()
    total_seconds = 0.0
    ai_moves = 0

    while state.winner() is None:

        if state.turn == 1:
            # AI plays using the selected depth
            move, stats = best_move(state, depth=depth)

            if move is None:
                raise RuntimeError("AI returned no move.")

            total_seconds += stats.seconds
            ai_moves += 1

        else:
            # Greedy opponent (same strategy as play_match)
            path = shortest_path(state, 0)

            if path is None or len(path) < 2:
                raise RuntimeError("Greedy player has no path.")

            legal_cells = pawn_moves(state)
            next_cell = path[1]

            if next_cell in legal_cells:
                move = ("move", next_cell)

            else:
                alternatives = []

                for cell in legal_cells:
                    candidate_state = apply(
                        state, ("move", cell)
                    )

                    candidate_path = shortest_path(
                        candidate_state, 0
                    )

                    if candidate_path is not None:
                        alternatives.append(
                            (len(candidate_path), cell)
                        )

                if not alternatives:
                    raise RuntimeError("No legal greedy move.")

                _, next_cell = min(alternatives)
                move = ("move", next_cell)

        state = apply(state, move)

    return state.winner(), total_seconds, ai_moves


def run_depth_experiment(games_per_depth=10):
    """Compare depths 1, 2 and 3 over multiple games."""

    depths = [1, 2, 3]
    results = []

    for depth in depths:

        wins = 0
        total_seconds = 0.0
        total_ai_moves = 0

        print(f"\nTesting depth {depth}...")

        for game in range(games_per_depth):

            winner, seconds, moves = play_depth_game(depth)

            if winner == 1:
                wins += 1

            total_seconds += seconds
            total_ai_moves += moves

            print(
                f"Game {game + 1}: winner={winner}, "
                f"time={seconds:.4f}s, AI moves={moves}"
            )

        win_rate = wins / games_per_depth * 100

        avg_time = (
            total_seconds / total_ai_moves
            if total_ai_moves else 0
        )

        results.append({
            "depth": depth,
            "games": games_per_depth,
            "wins": wins,
            "win_rate": win_rate,
            "ai_moves": total_ai_moves,
            "total_seconds": total_seconds,
            "avg_time": avg_time,
        })

    # Print results
    print("\nDEPTH EXPERIMENT RESULTS")
    print("-" * 75)

    for r in results:
        print(
            f"Depth {r['depth']}: "
            f"Wins={r['wins']}/{r['games']}, "
            f"Win rate={r['win_rate']:.1f}%, "
            f"AI moves={r['ai_moves']}, "
            f"Average time/move={r['avg_time']:.6f}s"
        )

    # Append results to experiments.md
    report = [
        "",
        "## Depth Experiment",
        "",
        f"Games per depth: {games_per_depth}",
        "",
        "| Depth | Games | AI Wins | Win Rate | AI Moves | Total Time (s) | Avg Time/Move (s) |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for r in results:
        report.append(
            f"| {r['depth']} | {r['games']} "
            f"| {r['wins']} | {r['win_rate']:.1f}% "
            f"| {r['ai_moves']} | {r['total_seconds']:.4f} "
            f"| {r['avg_time']:.6f} |"
        )

    with open("docs/experiments.md", "a", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    print("\nResults saved to docs/experiments.md")

    return results


if __name__ == "__main__":
    run_pruning_experiment()
