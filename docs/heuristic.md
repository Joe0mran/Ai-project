
# Heuristic (owner: L4)

## 1. Purpose

The heuristic evaluation function estimates how good a Quoridor game state is for a specific player.

A higher score represents a better position for that player. The evaluation is zero-sum between both players.

## 2. Version 1 Features

### Feature 1: Path Difference

- Measures the difference between the player's remaining distance to the goal and the opponent's distance.
- A shorter path is considered better.

Formula:

`Path Difference = Opponent Path Length - Player Path Length`

- Default weight: `10`
- Uses L2's `path_len_for()` function from `game/pathfinding.py` to calculate the shortest path for both players using BFS.
- Path lengths consider walls and board boundaries, while ignoring pawns and jumps.

### Feature 2: Remaining Walls Difference

- Measures the difference in the number of remaining walls between the current player and the opponent.
- Having more available walls provides more opportunities to influence the opponent's path.

Formula:

`Walls Difference = Player Walls - Opponent Walls`

- Default weight: `1`

### Feature 3: Terminal State Evaluation

- Checks whether the current game state has a winner.
- Winning state: `+1000`
- Losing state: `-1000`

Terminal states are evaluated before the other features.

## 3. Version 2 Feature: Wall Advantage

Wall Advantage evaluates how placed walls restrict the immediate movement options of both players.

For each pawn:

- Check the four cardinal directions: up, down, left and right.
- Count directions that are inside the board but blocked by a wall.
- Ignore directions outside the board because board boundaries are not walls.

Formula:

`Wall Advantage = Opponent Wall-Blocked Directions - Player Wall-Blocked Directions`

A positive value means the opponent has more immediately blocked directions. A negative value means the current player has more immediately blocked directions.

The implementation uses L1's `can_step()` function from `game/board.py` to check whether a wall blocks a movement direction.

### Weight

- New weight name: `wall_advantage`
- Default weight: `0.0`

The default is zero so that the v2 evaluation preserves the exact v1 behavior unless the feature is enabled.

Example:

`weights = {"wall_advantage": 2}`

This enables the feature with a weight of 2 while keeping the other default weights unchanged.

## 4. Initial Weight Configuration

| Feature | Weight Key | Default Weight |
|---|---|---:|
| Path Difference | `path_diff` | 10 |
| Remaining Walls Difference | `walls_diff` | 1 |
| Wall Advantage | `wall_advantage` | 0.0 |

Unknown weight keys are ignored, and missing keys use their default values.

Custom weights can be passed to `evaluate()` through the `weights` parameter.

## 5. Evaluation Formula

The current evaluation formula is:

`Score = (path_diff × path weight) + (walls_diff × walls weight) + (wall_advantage × wall advantage weight)`

Where:

- `path_diff` = Opponent Path Length - Player Path Length
- `walls_diff` = Player Walls - Opponent Walls
- `wall_advantage` = Opponent Wall-Blocked Directions - Player Wall-Blocked Directions

Terminal states return `+1000` for a win or `-1000` for a loss.

The evaluation function returns a float, and scores are zero-sum between the two players.

## 6. Pathfinding Integration

The heuristic evaluation function is integrated with L2's pathfinding implementation.

It uses:

- `path_len_for(state, player)`: Calculates the current player's shortest path to the goal.
- `path_len_for(state, other)`: Calculates the opponent's shortest path to the goal.

Path lengths represent the number of steps, not the number of cells.

The BFS algorithm considers walls and board boundaries but ignores pawns and jumps.

The resulting path lengths are used to calculate the Path Difference feature.

## 7. V1 Compatibility

The `wall_advantage` default weight is `0.0`.

Therefore:

- Calling `evaluate(state, player)` preserves the v1 score.
- Calling `evaluate(state, player, {"wall_advantage": 0})` also preserves the v1 score.
- Enabling a non-zero `wall_advantage` weight allows the v2 feature to affect the score.

## 8. Weight Sweep Results

The weight sweep compares three configurations over 10 games each (30 games total)
against the Greedy Opponent. Player 1 is always the Minimax AI and Player 0 is
always Greedy. The starting player alternates between the two players, giving
each side five games as the first mover.

Run it from the project root with:

```bash
python -c "from experiments.run_matches import run_weight_sweep; print(run_weight_sweep())"
```

### Tested weight sets

| Configuration | `path_diff` | `walls_diff` | `wall_advantage` |
|---|---:|---:|---:|
| Balanced (default) | 10 | 1 | 0.0 |
| Path-focused | 20 | 1 | 0.0 |
| Wall-focused | 10 | 2 | 2.0 |

### Results

| Configuration | Games | AI Wins | Greedy Wins | AI Win Rate |
|---|---:|---:|---:|---:|
| Balanced (default) | 10 | 10 | 0 | 100% |
| Path-focused | 10 | 10 | 0 | 100% |
| Wall-focused | 10 | 10 | 0 | 100% |

All 30 matches were completed by `run_weight_sweep()`. The AI won all 10
matches in each configuration. Since the three configurations achieved the
same win rate against this Greedy Opponent, this experiment does not identify
a single best configuration by win rate alone. The default weights are
therefore left unchanged.

## 9. Day 9: Selected Default Weights

### Selection

The Day 8 sweep tested three configurations against the Greedy Opponent. All
three configurations achieved the same result in that run (10 wins out of 10,
100%). Therefore, the experiment does not show that Path-focused or Wall-focused
weights outperform the balanced configuration.

The selected defaults are the **Balanced** configuration as a conservative
tie-break: it preserves the established v1 weighting and keeps the optional
`wall_advantage` feature disabled unless a later experiment demonstrates a
benefit. These are the selected defaults in `ai/heuristic.py`:

| Weight | Selected Default |
|---|---:|
| `path_diff` | 10 |
| `walls_diff` | 1 |
| `wall_advantage` | 0.0 |

The numerical defaults already matched this configuration, so the code change
records the selection without changing the evaluation behavior.

### Search-depth review dependency

The Day 8 results above were collected with the then-current Minimax default
depth of 2. During review of L3's `feature/L3-timelimit` branch, the same
weight-sweep function was run against its proposed Minimax default depth of 1.
That run returned 5 AI wins out of 10 for each configuration (50% each). The
three configurations remained tied, but the overall win rate changed with the
search depth.

Before treating the selected weights as final, L3 and G2 should align the depth
used by experiments and the GUI. In the reviewed L3 branch, `best_move()`
defaults to depth 1, while `Game.ai_move()` explicitly passes
`game.controller.DEFAULT_DEPTH`, which is still 2. Re-run the sweep after that
depth decision is integrated so the documented comparison matches the runtime
configuration.

### Manual gameplay checks

Three hand-played GUI games are required to observe whether the AI behaves
strangely outside the scripted Greedy experiment. These must be played locally
with `python main_gui.py`; they have not been performed in this environment,
so no observations are claimed yet. Record the actual results below after
playing the three games.

| Game | Winner | AI behavior observed | Strange behavior / notes |
|---|---|---|---|
| 1 | Pending | Pending manual play | Pending manual play |
| 2 | Pending | Pending manual play | Pending manual play |
| 3 | Pending | Pending manual play | Pending manual play |
