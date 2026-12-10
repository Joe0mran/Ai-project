# Report

Each person writes only their own section. G2 merges them.

## Engine (L1)
## Paths and walls (L2)
## Search (L3)
## Heuristic and candidate moves (L4)
## GUI (G1)

### 5.1 Design and Layering

The graphical user interface is implemented in `ui/gui.py` using `pygame`. In accordance with the project architecture, `ui/gui.py` imports only `pygame` and communicates exclusively with the `Game` controller (`game/controller.py`). It never imports `game/board.py`, `game/rules.py`, or `ai/*`, and never validates rules or mutates game state itself.

### 5.2 Board Layout and Rendering

The window is `720 x 720` pixels (`WINDOW_WIDTH = 720`, `WINDOW_HEIGHT = 720`), representing the `9 x 9` Quoridor board (`BOARD_SIZE = 9`, `CELL = 80`, `MARGIN = 0`). Each call to `render(state, highlights, message, hovered_wall = None)` redraws the frame in a fixed visual order:

1. **Legal pawn destination highlights:** Cells returned by `human_highlights(game)` (sourced from `game.highlights()` only on the human's active turn) are drawn as inset squares (`CELL - 8`) in light sky-blue (`HIGHLIGHT_COLOR = (160, 210, 255)`).
2. **Grid:** A `9 x 9` square grid (`GRID_COLOR = (70, 70, 70)`).
3. **Status bar and banners:** A `28`-pixel bar (`STATUS_BAR_HEIGHT = 28`) along the bottom of the window shows:
   - Default turn prompt (`STATUS_BG_COLOR = (20, 20, 20)`): `"Player A to move"` / `"Player B to move"`.
   - Error banner (`ERROR_BG_COLOR = (150, 40, 40)`): centered error text returned by `on_human_move(move)` when a move is rejected.
   - Thinking banner (`THINKING_BG_COLOR = (45, 75, 130)`): centered `"AI is thinking..."` banner while `game.ai_move()` is executing.
4. **Placed walls:** Walls in `state.walls` are rendered as `10`-pixel thick bars (`WALL_THICKNESS = 10`, `WALL_COLOR = (210, 140, 40)`) spanning two cells (`2 * CELL`) along horizontal (`under row r`) or vertical (`right of column c`) boundaries.
5. **Hovered wall preview:** `wall_preview(game, wall)` queries `game.check_move(("wall", wall))` without mutating state and draws the candidate wall in green (`WALL_PREVIEW_LEGAL_COLOR = (80, 200, 120)`) when legal or red (`WALL_PREVIEW_ILLEGAL_COLOR = (220, 70, 70)`) when illegal.
6. **Pawns:** Player A (human, index `0`) is drawn in blue (`PAWN_A_COLOR = (70, 130, 240)`) and Player B (AI, index `1`) in red (`PAWN_B_COLOR = (230, 75, 75)`), both with `PAWN_RADIUS = 26`.
7. **Game-over screen:** When `state.winner()` is `0` or `1`, a centered `420 x 130` overlay (`GAME_OVER_BG_COLOR = (25, 25, 35)`) bordered in the winner's pawn color displays `"Player A wins!"` or `"Player B wins!"` together with `"Press R to restart"`.

### 5.3 Input Handling and Turn Order

- **Coordinate mapping:** `cell_to_pixel(r, c)` returns cell centers, `pixel_to_cell(x, y)` maps clicks inside the board to `(r, c)`, and `pixel_to_wall(x, y)` detects clicks or hovers within `18` pixels of interior grid lines and maps them to `('H' | 'V', r, c)` wall slots (`0..7`). `click_to_move(pos)` prioritizes wall slots over cell clicks.
- **Turn order:** On a left click, `run(game)` verifies `can_accept_input(game, ai_thinking)` and calls `game.on_human_move(move)`. It immediately renders the updated board before starting the AI. If the move was accepted and `not game.is_over()`, it sets `ai_thinking = True`, renders the `"AI is thinking..."` banner, pumps the event queue (`pygame.event.pump()`) so the frame appears on screen, calls `game.ai_move()`, discards any clicks queued during the search (`pygame.event.clear(pygame.MOUSEBUTTONDOWN)`), and renders the AI's reply.
- **Input guards and restart:** Clicks are ignored while `ai_thinking` is `True`, when `state.turn != 0`, or after `game.is_over()`. Pressing `R` (`pygame.K_r`) invokes `handle_restart(game, event.key, ai_thinking)`, which calls `game.reset()` and clears the status message.

### 5.4 Screenshots

| Initial board & legal highlights | Legal wall preview (green) |
|---|---|
| ![Start board with legal pawn highlights](img/gui_start_highlights.png) | ![Legal wall hover preview in green](img/gui_wall_preview_legal.png) |

| Illegal wall preview (red) & error banner | AI thinking banner |
|---|---|
| ![Illegal wall preview in red with error banner](img/gui_wall_preview_illegal.png) | ![AI is thinking banner](img/gui_ai_thinking.png) |

| Game-over screen & restart prompt |
|---|
| ![Game-over overlay showing winner and restart key](img/gui_game_over.png) |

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

