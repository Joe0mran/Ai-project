# Report

Each person writes only their own section. G2 merges them.

## Engine (L1)
## Paths and walls (L2)
## Search (L3)
## Heuristic and candidate moves (L4)
## GUI (G1)
## Architecture, contract and testing (G2)


## 4. Search Algorithm

### 4.1 Minimax Algorithm

The AI uses the Minimax algorithm to select its next move in Quoridor. Minimax explores possible future game states and chooses the move that maximizes the AI's evaluation score, assuming that the opponent will choose moves that minimize that score.

The algorithm works through two alternating types of turns:

- **Maximizing player:** Selects the child state with the highest evaluation score.
- **Minimizing player:** Selects the child state with the lowest evaluation score.

The search continues until the specified depth is reached, the game ends, or no legal moves remain. At that point, the heuristic evaluation function estimates the value of the resulting state.

The search depth represents the number of moves explored ahead. For example, depth 1 evaluates the AI's immediate moves, while depth 2 also considers the opponent's responses.

The current default search depth is 1, although the depth can be increased when calling `best_move()`.

### 4.2 Alpha-Beta Pruning

Alpha-beta pruning is an optimization applied to Minimax that reduces the number of game states that must be explored without changing the final Minimax decision.

It maintains two values:

- **Alpha (α):** The best value found so far for the maximizing player.
- **Beta (β):** The best value found so far for the minimizing player.

When alpha becomes greater than or equal to beta, the algorithm stops exploring the remaining children of that node because they cannot improve the final decision.

This optimization reduces computational cost, especially at greater search depths. The implementation supports enabling or disabling alpha-beta pruning for experimental comparison.

### 4.3 Move Ordering

Move ordering improves alpha-beta pruning by arranging candidate states so that promising moves are examined first.

When pruning is enabled, the implementation evaluates the generated child states using the heuristic function:

- At maximizing nodes, children are sorted from highest to lowest evaluation.
- At minimizing nodes, children are sorted from lowest to highest evaluation.

This increases the likelihood of finding useful alpha and beta bounds early, allowing more branches to be pruned.

The root moves retain their original order to preserve consistent tie-breaking behavior.

### 4.4 Time Limit and Iterative Deepening

The search supports an optional time limit through the `time_limit` parameter of `best_move()`.

When a time limit is provided, the algorithm uses iterative deepening. Instead of searching directly to the maximum depth, it performs several searches:

1. Search at depth 1.
2. If completed within the time limit, search at depth 2.
3. Continue increasing the depth until the maximum depth is reached or the time limit is exceeded.

The algorithm checks the deadline during move generation and heuristic evaluation. If the deadline is exceeded during an iteration, that incomplete iteration is abandoned, and the move from the last completed depth is returned.

Depth 1 is allowed to complete to ensure that a valid move is available.

**GUI integration:** The GUI calls `best_move(self.state, DEFAULT_DEPTH)` without supplying a time limit. Therefore, the time-limited iterative-deepening feature is supported by the search implementation but is not currently activated in the GUI. The GUI also uses `AI_MIN_DELAY` to maintain a minimum visible delay of 0.8 seconds; this is not a search time limit.

### 4.5 Experiments and Results

#### 4.5.1 Alpha-Beta Pruning Experiment

The first experiment compared Minimax with alpha-beta pruning enabled and disabled across five different game positions at search depths 1, 2, and 3.

The experiment measured the number of explored nodes, execution time, and selected move.

| Position | Depth | Nodes OFF | Time OFF (s) | Nodes ON | Time ON (s) | Same Move |
| -------- | ----: | --------: | -----------: | -------: | ----------: | --------- |
| P1       |     1 |        54 |     0.007177 |       54 |    0.000977 | Yes       |
| P1       |     2 |     2,699 |     0.264203 |      169 |    0.054925 | Yes       |
| P1       |     3 |   126,946 |     5.569520 |    3,383 |    0.239787 | Yes       |
| P2       |     1 |        57 |     0.006438 |       57 |    0.000954 | Yes       |
| P2       |     2 |     2,955 |     0.201667 |      221 |    0.079253 | Yes       |
| P2       |     3 |   146,563 |     6.165888 |    3,724 |    0.274602 | Yes       |
| P3       |     1 |        59 |     0.005052 |       59 |    0.001411 | Yes       |
| P3       |     2 |     3,221 |     0.209634 |      225 |    0.068679 | Yes       |
| P3       |     3 |   165,343 |     6.506014 |    4,116 |    0.486371 | Yes       |
| P4       |     1 |        83 |     0.013656 |       83 |    0.002127 | Yes       |
| P4       |     2 |     6,507 |     0.449212 |      327 |    0.177225 | Yes       |
| P4       |     3 |   487,535 |    31.280947 |    7,431 |    1.378208 | Yes       |
| P5       |     1 |        73 |     0.007414 |       73 |    0.001436 | Yes       |
| P5       |     2 |     4,991 |     0.305769 |      287 |    0.104186 | Yes       |
| P5       |     3 |   323,406 |    16.595268 |    4,938 |    0.814507 | Yes       |

**Results and discussion:**

These results shows that alpha-beta pruning significantly improves search efficiency while preserving the Minimax decision in the tested positions.

#### 4.5.2 Search Depth Experiment

A second experiment compared search depths 1, 2, and 3 using 10 games per depth. The measured metrics were AI wins, win rate, total execution time, number of AI moves, and average execution time per move.

**Initial experiment results:**

| Depth | Games | AI Wins | Win Rate | AI Moves | Total Time (s) | Avg. Time/Move (s) |
| ----: | ----: | ------: | -------: | -------: | -------------: | -----------------: |
|     1 |    10 |      10 |     100% |       70 |         0.1467 |           0.002095 |
|     2 |    10 |      10 |     100% |       70 |         9.7281 |           0.138972 |
|     3 |    10 |      10 |     100% |       70 |        35.2931 |           0.504187 |

**Experimental limitation:**

The initial experiment used the same deterministic starting conditions, with the Greedy opponent always starting. This introduced a starting-player bias. A subsequent evaluation with alternating starting players produced a 5/10 AI win rate (50%) across the tested heuristic weight configurations at depth 1, compared with 10/10 when Greedy always started.

### 4.6 Conclusion

The experiments demonstrate that alpha-beta pruning significantly reduces the search space and execution time without changing the selected move in the tested positions.

Move ordering further supports pruning efficiency by examining promising states first. The implementation also supports iterative deepening with a time limit, allowing the AI to return the move from its last completed search depth.

