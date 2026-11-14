# Heuristic (owner: L4)

## 1. Purpose

The heuristic evaluation function estimates how good a Quoridor game state is for a specific player.

A higher score represents a better position for that player. The evaluation is zero-sum between both players.

## 2. Current Features (Version 1)

### Feature 1: Path Difference

- Measures the difference between the player's remaining distance to the goal and the opponent's distance.
- A shorter path is considered better.
- Formula:

  `Path Difference = Opponent Path Length - Player Path Length`

- Default weight: `10`

- Current implementation: Uses L2's `path_len_for()` function from `game/pathfinding.py` to calculate the actual shortest path for both players using BFS.

- Path lengths consider walls and board boundaries, while ignoring pawns and jumps.

### Feature 2: Remaining Walls Difference

- Measures the difference in the number of remaining walls between the current player and the opponent.
- Having more available walls provides more opportunities to influence the opponent's path.
- Formula:

  `Walls Difference = Player Walls - Opponent Walls`

- Default weight: `1`

### Feature 3: Terminal State Evaluation

- Checks whether the current game state has a winner.
- Winning state: `+1000`
- Losing state: `-1000`

Terminal states are evaluated before the other features.

## 3. Initial Weight Configuration

| Feature | Default Weight |
|---|---:|
| `path_diff` | 10 |
| `walls_diff` | 1 |

Unknown weight keys are ignored, and missing keys use their default values.

Custom weights can be passed to `evaluate()` through the `weights` parameter.

## 4. Future Feature Candidates (Version 2)

### Wall Advantage

A possible additional feature is evaluating how wall placements affect the relative shortest paths of both players.

This feature will be investigated and tested before being included in the evaluation function.

## 5. Evaluation Formula

The current evaluation formula is:

`Score = (path_diff × path weight) + (walls_diff × walls weight)`

Where:

- `path_diff` = Opponent Path Length - Player Path Length
- `walls_diff` = Player Walls - Opponent Walls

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
