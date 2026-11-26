# Demo script

Each person writes their own part. G2 owns the order and timing.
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
