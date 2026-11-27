# Demo script

Each person writes their own part. G2 owns the order and timing.

## L4 – Heuristic, Weights and Candidate Moves

**Proposed speaking time:** 4–5 minutes.

### 1. Introduce the Heuristic

"My part covers the heuristic evaluation and candidate-move generation.

The heuristic gives a numerical score to a Quoridor position from the perspective of one player. A higher score means a better position for that player.

The score is zero-sum, so the two players receive opposite evaluations for the same position.

Minimax uses this evaluation when it compares the positions reached during its search."

### 2. Explain the Evaluation Features and Weights

Show `ai/heuristic.py` and explain the three features:

**Path Difference**

- Opponent's shortest-path length minus the current player's shortest-path length.
- A shorter route to the goal is better.
- Uses L2's BFS pathfinding.
- Walls and board edges matter, while pawns and jumps are ignored for this distance calculation.

**Remaining Walls Difference**

- Current player's walls left minus the opponent's walls left.
- This represents the wall resources each player still has.

**Wall Advantage**

- Opponent's wall-blocked in-board directions minus the current player's wall-blocked in-board directions.
- Only directions blocked by walls are counted.
- Board edges are not counted as walls.

The selected defaults are:

- `path_diff = 10`
- `walls_diff = 1`
- `wall_advantage = 0.0`

A terminal win is scored as +1000 and a terminal loss as -1000.

The wall-advantage feature is implemented, but its default weight is zero, so it does not change the earlier evaluation unless an experiment explicitly enables it.

Show the formula:

`score = 10 * path_diff + 1 * walls_diff + 0.0 * wall_advantage`

Terminal positions are handled separately before this formula is applied.

### 3. Explain Candidate Moves

Show `ai/candidates.py` and briefly walk through `candidate_moves(state)`:

1. Add all destinations from `pawn_moves(state)` as `("move", cell)` tuples, including legal jumps.
2. Generate horizontal and vertical wall slots within radius two of each pawn.
3. Combine both neighbourhoods to remove duplicate wall candidates.
4. Keep only walls accepted by `wall_error(state, wall)`.

"The search does not receive every possible wall placement. It receives all legal pawn moves plus a pruned set of nearby legal wall placements.

This reduces the number of branches Minimax must examine.

At the starting position, the full engine has 131 legal moves, but our candidate generator returns 53: 3 pawn moves and 50 nearby legal wall moves.

Every returned move is checked for legality."

Optional live check from the project root:

```bash
python -c "from game.board import State; from ai.candidates import candidate_moves; from game.rules import legal_moves; s=State(); print('L4 candidates:', len(candidate_moves(s))); print('All legal moves:', len(legal_moves(s)))"
```

Expected output:

```text
L4 candidates: 53
All legal moves: 131
```

### 4. Explain the Weight Sweep and Selected Defaults

Show the results table in `docs/heuristic.md`:

| Configuration | Weights (path_diff, walls_diff, wall_advantage) | AI Wins | Win Rate |
|---|---|---:|---:|
| Balanced | (10, 1, 0.0) | 10/10 | 100% |
| Path-focused | (20, 1, 0.0) | 10/10 | 100% |
| Wall-focused | (10, 2, 2.0) | 10/10 | 100% |

"We tested three weight configurations over ten games each against the Greedy Opponent.

All three achieved 100% in this recorded run.

Since the results were tied, there was no experimental evidence to choose either alternative over the baseline.

We therefore kept the Balanced weights as the conservative default.

This result applies to this opponent and sample; it does not prove that the AI is unbeatable."

### 5. Optional GUI Hand-off

If G2's demo order includes a live game at this point, run:

```bash
python main_gui.py
```

In the GUI:

- Player A (0) is the human at the bottom.
- Player B (1) is the AI at the top.
- A left click on a legal destination cell makes a pawn move.
- A left click near an eligible grid line selects a wall placement.
- After an accepted human move, the GUI displays the thinking message and then applies the AI's response.

Use one legal move to show the interaction.

Do not claim to demonstrate the full Minimax candidate list in the GUI; the candidate count is better shown with the Python check above or the source/tests.

## Questions to Prepare For

**Q: What is a heuristic?**

A: It is an evaluation function that estimates how good a non-terminal position is for a player. It helps Minimax compare positions without searching all the way to the end of the game.

**Q: Why is path difference calculated as opponent distance minus my distance?**

A: This makes the feature positive when my pawn is closer to its goal than the opponent. A shorter path should improve the score.

**Q: Does the pathfinding distance account for the opponent pawn or jumps?**

A: No. The project path semantics deliberately ignore pawns and jumps. BFS considers walls and board boundaries and returns the number of steps to the goal.

**Q: Why is `wall_advantage` set to zero if the feature exists?**

A: It is an optional v2 feature. A zero default preserves the v1 evaluation until experiments show that enabling it is beneficial.

**Q: Does `candidate_moves` include every legal wall placement?**

A: No. It includes every legal pawn destination and only nearby wall candidates around both pawns. This is the pruning step used to reduce the search branching factor. Each proposed wall is still validated with `wall_error`.

**Q: Why are there 53 candidates at the starting position instead of 131?**

A: The 131 count is the engine's complete legal-move count. L4's search generator keeps all 3 pawn moves but considers only 50 nearby legal wall placements, giving 53 candidates total.

**Q: What happens if a wall candidate would block a player's only path to the goal?**

A: L2's `wall_error` rejects it. The wall is included only when `wall_error` returns `None`, which means the wall passes the engine's wall checks, including the no-trapping path checks.

**Q: Why did you keep Balanced when all three configurations won every match?**

A: The sweep did not distinguish the configurations. Balanced preserves the established weights and leaves the optional wall-advantage feature disabled by default, so it is the conservative choice rather than a claim that it is statistically superior.

**Q: Does a 100% win rate mean the AI cannot lose?**

A: No. It means the AI won all ten matches in each tested configuration against this Greedy Opponent. A larger and more varied evaluation would be needed for a broader claim.

## Coordination with G2

G2 owns the overall demo order and timing.

This is the proposed L4 segment only. Confirm with G2 where this segment should appear and whether the optional GUI hand-off fits the final presentation order.
# Search Algorithm Demo — L3

## 1. AI vs Greedy

- Open the game GUI and start a game between Minimax AI and Greedy.
- **Minimax:** Looks ahead at future game states to choose the best move.
- **Greedy:** Chooses moves based on immediate benefits without exploring future responses.

## 2. Search Depth

Search depth determines how many moves ahead the AI explores:

- **Depth 1:** Evaluates the immediate resulting positions.
- **Depth 2:** Also considers the opponent's response.

Higher depth means more planning but also more computation time.

## 3. Alpha-Beta Pruning Experiment

| Metric         | Pruning OFF | Pruning ON |
| -------------- | ----------: | ---------: |
| Explored nodes |     487,535 |      7,431 |
| Execution time |     31.28 s |     1.38 s |
| Selected move  |        Same |       Same |

Alpha-beta pruning is an optimization of Minimax. It skips branches that cannot affect the final decision.

- **Alpha:** Best value found for the maximizing player.
- **Beta:** Best value found for the minimizing player.
- **Cutoff condition:** When alpha >= beta, the algorithm stops exploring the remaining branches.

**Result:** Alpha-beta pruning reduced the explored nodes by approximately 98.5% while selecting the same move.

## 4. Move Ordering

Before exploring child states, the algorithm sorts them according to their heuristic evaluation:

- Maximizing player explores higher-scoring states first.
- Minimizing player explores lower-scoring states first.

This helps alpha-beta pruning find cutoffs earlier.

## 5. Time Limit

The search supports iterative deepening:

1. Search depth 1.
2. Search depth 2.
3. Continue increasing the depth.

If the time limit is exceeded, the algorithm returns the move from the last fully completed depth.

## 6. Conclusion

Minimax provides the decision-making strategy, alpha-beta pruning reduces unnecessary exploration, and move ordering makes pruning more effective.

Our experiments showed that alpha-beta pruning significantly reduced the number of explored nodes while preserving the selected move across all 15 tested comparisons.
