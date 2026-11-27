# Report

Each person writes only their own section. G2 merges them.

## Engine (L1)
## Paths and walls (L2)
## Search (L3)
## Heuristic and candidate moves (L4)
## GUI (G1)
## Architecture, contract and testing (G2)

## Heuristic and candidate moves (L4)

### Overview

The L4 heuristic evaluates a Quoridor position from the perspective of one player. A higher score means a better position for that player. The evaluation is zero-sum: evaluating the same position for the two players produces opposite scores.

L3's Minimax search uses this evaluation at its leaf positions and uses L4's `candidate_moves(state)` function to generate the moves it considers.

### Evaluation Features

The evaluation combines path progress, remaining wall resources, and an optional local wall-pressure feature.

| Feature | Calculation | Purpose |
|---|---|---|
| Path Difference (`path_diff`) | Opponent's shortest-path length minus the current player's shortest-path length | Rewards positions where the player is closer to their goal |
| Remaining Walls Difference (`walls_diff`) | Current player's remaining walls minus the opponent's remaining walls | Rewards retaining more wall resources |
| Wall Advantage (`wall_advantage`) | Opponent's wall-blocked directions minus the current player's wall-blocked directions | Rewards positions where adjacent walls restrict the opponent's immediate movement |

The non-terminal evaluation is:

`score = path_diff_weight * path_diff + walls_diff_weight * walls_diff + wall_advantage_weight * wall_advantage`

Terminal positions are handled before the feature calculation: a win returns `+1000`, and a loss returns `-1000`.

The path feature uses L2's `path_len_for(state, player)` function. It counts steps, not cells. The underlying BFS respects walls and board boundaries, but ignores the pawns and jump moves.

The wall-advantage feature checks the four cardinal directions around each pawn. It counts a direction only when it is inside the board and `can_step()` reports that a wall blocks it. Board edges are not counted as walls.

### Selected Default Weights

The selected default configuration is the Balanced set:

| Weight | Default Value |
|---|---:|
| `path_diff` | 10 |
| `walls_diff` | 1 |
| `wall_advantage` | 0.0 |

The `wall_advantage` feature is available for experiments, but its default weight remains `0.0`. This preserves the earlier evaluation behaviour unless a non-zero value is explicitly supplied.

The Balanced set was retained because all three configurations tied in the recorded sweep; the results did not show that either alternative was better.

### Candidate Move Generation

`candidate_moves(state)` supplies Minimax with a reduced set of legal moves:

1. It includes every pawn destination returned by L1's `pawn_moves(state)`, represented as `("move", cell)` tuples. This includes normal steps and legal jumps.
2. It builds possible wall locations in a square radius of two cells around each pawn using `walls_near(cell, radius=2)`.
3. It combines the two wall neighbourhoods so a wall near both pawns is not duplicated.
4. It filters each wall through L2's `wall_error(state, wall)` and includes only walls for which the result is `None`.

This deliberately prunes the wall choices considered by the search; it does not change the engine's full legal-move rules.

In the initial position:

- All legal moves: 131
- Pawn candidates: 3
- Nearby legal wall candidates: 50
- Total candidate moves: 53

This reduces the initial search branching set by 78 candidates (about 59.5%), while keeping every returned candidate legal.

### Weight Sweep

The sweep compared three configurations against the Greedy Opponent, with 10 matches per configuration (30 matches total).

| Configuration | `path_diff` | `walls_diff` | `wall_advantage` | Matches | AI Wins | Greedy Wins | AI Win Rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Balanced | 10 | 1 | 0.0 | 10 | 10 | 0 | 100% |
| Path-focused | 20 | 1 | 0.0 | 10 | 10 | 0 | 100% |
| Wall-focused | 10 | 2 | 2.0 | 10 | 10 | 0 | 100% |

All three configurations achieved the same win rate in this 10-game sample.

Therefore, the sweep did not establish a performance advantage for the Path-focused or Wall-focused settings.

The Balanced configuration was retained as the conservative default, preserving the established path and wall weights while leaving the optional wall-advantage term disabled by default.

These results describe the tested AI-versus-Greedy setup only. They should not be interpreted as proof that the AI is unbeatable or that the configurations perform equally well against every opponent.

### Implementation Checks

The L4 unit tests cover evaluation properties and candidate generation rules.

The tested L4 modules completed successfully in the inspected project snapshot:

- 10 heuristic tests.
- 14 candidate-move tests.
- 24 tests total.

The candidate tests include the 53-candidate initial-position check, legality of returned moves, duplicate removal, nearby walls around both pawns, and wall-neighbourhood boundary cases.