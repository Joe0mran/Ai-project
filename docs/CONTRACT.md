# CONTRACT.md: Quoridor project interfaces

> **Status:** DRAFT v0 for the Day 1 meeting. Replace every `TODO` and agree on the rest out loud.
> **Rule:** after the meeting this file is frozen. To change anything, (1) post in the group chat,
> (2) get a thumbs-up from the owner and everyone else who uses it, (3) update this file,
> (4) only then change the code.

Why this file exists: most integration bugs come from two people silently assuming different things.
Everything two people both touch is written here.

---

## 1. Coordinates and players

- A cell is `(row, col)`, both `0..8`. **Row 0 is the top.**
- Player `0` = **A**, starts at `(8, 4)` (bottom), goal = any cell in **row 0**.
- Player `1` = **B**, starts at `(0, 4)` (top), goal = any cell in **row 8**.
- Player 0 moves first. `state.turn` is whose move it is (`0` or `1`).
- Each player starts with **10 walls**.
- In the GUI game the **human is A (0)** and the **AI is B (1)**.

## 2. Walls

A wall is a tuple `(orientation, r, c)` with `orientation` in `'H'`/`'V'` and `r, c` in `0..7`.

| Wall | Meaning | Blocks |
|---|---|---|
| `('H', r, c)` | horizontal, **under row r** | steps between rows `r` and `r+1` in columns `c` and `c+1` |
| `('V', r, c)` | vertical, **right of column c** | steps between columns `c` and `c+1` in rows `r` and `r+1` |

A wall is **illegal** if it:
- is outside `0..7` (`OUT_OF_RANGE`),
- is already placed or overlaps another wall of the same orientation, e.g. `('H',0,0)` and `('H',0,1)` (`OVERLAPS`),
- crosses another wall at its centre, i.e. `('H',r,c)` with `('V',r,c)` (`CROSSES`),
- is placed by a player with no walls left (`NO_WALLS_LEFT`),
- would leave either player with **no path** to their goal row (`TRAPS_PLAYER_A` / `TRAPS_PLAYER_B`).

## 3. Pawn movement rules we implement

1. One step up, down, left or right, if no wall is in the way and the square is on the board.
2. A pawn may not move onto a square occupied by the other pawn.
3. **Jump:** if the opponent is adjacent (no wall between), jump straight over to the square behind them,
   if no wall lies between the opponent and that square.
4. **Diagonal jump:** if the straight jump is blocked by a wall behind the opponent, move to either square
   beside the opponent (if no wall lies in between).
5. TODO (confirm with the TA): when the opponent stands on the board edge, treat the edge like a wall behind them
   (so diagonal jumps are allowed). L1 asks on Day 1 and writes the answer here by Day 7.

## 4. State and moves

```python
class State:
    pos: dict[int, tuple[int, int]]     # {0: (r, c), 1: (r, c)}
    walls: frozenset[tuple[str, int, int]]   # set of ('H'|'V', r, c)
    walls_left: dict[int, int]          # {0: n, 1: n}
    turn: int                           # 0 or 1
```

- **States are never mutated** after creation. `apply()` returns a new `State`. (The search depends on this.)
- A **move** is one of:
  - `('move', (r, c))`: move the pawn of the player to move to cell `(r, c)` (including jumps)
  - `('wall', ('H' | 'V', r, c))`: place a wall

## 5. Public functions

| Function | Module | Owner | Signature / returns |
|---|---|---|---|
| `State()` | `game/board.py` | L1 | new game at the start position |
| `apply(state, move)` | `game/board.py` | L1 | returns a **new** `State`; assumes the move is legal |
| `State.winner()` | `game/board.py` | L1 | `0`, `1`, or `None` |
| `can_step(state, cell, direction)` | `game/board.py` | L1 | `True` if no wall or board edge blocks one step from `cell`; `direction` is `'up'`, `'down'`, `'left'` or `'right'`. Pawns are ignored. Used by `pawn_moves` and by BFS (L2) |
| `pawn_moves(state)` | `game/rules.py` | L1 | `list[(r, c)]`: every cell the player to move can reach this turn, **including jumps** |
| `legal_moves(state)` | `game/rules.py` | L1 + L2 | `list[Move]`: **all** legal pawn moves and walls (about 130 at the start) |
| `wall_error(state, wall)` | `game/rules.py` | L2 | `None` if legal, otherwise one error code from section 7 |
| `shortest_path(state, player)` | `game/pathfinding.py` | L2 | `list[(r, c)]` from the pawn's cell (included) to the nearest goal cell, or `None` if no path |
| `path_len_for(state, player)` | `game/pathfinding.py` | L2 | number of steps (`len(path) - 1`), or `None` |
| `candidate_moves(state)` | `ai/candidates.py` | L4 | `list[Move]`: pawn moves plus a **pruned** set of walls for the search |
| `evaluate(state, player, weights=None)` | `ai/heuristic.py` | L4 | `float`, higher is better for `player`; `+1000` / `-1000` for a win / loss |
| `best_move(state, depth=2, weights=None, prune=True, time_limit=None)` | `ai/minimax.py` | L3 | `(move, SearchStats)` |
| `Game` (see section 8) | `game/controller.py` | G2 | the only thing the GUI talks to |

Path semantics (L2 + L4): **pawns and jumps are ignored** when computing path lengths. Only walls and the board edge count.

`SearchStats` has three fields: `nodes` (int), `depth` (int), `seconds` (float). No global counters.

`weights` is a plain dict, default `{"path_diff": 10, "walls_diff": 1}`. L4 may add keys; unknown keys must be ignored
so that experiments (L3, L4) can pass any dict.

## 6. Layering (who may import whom)

```
ui/gui.py  ->  game/controller.py  ->  ai/*  ->  game/*
```

- `game/` imports **nothing** from `ai/` or `ui/`, with one exception: `game/controller.py` (the top layer) imports `ai/`.
- `ai/` may import `game/`, never `ui/`.
- `ui/` talks only to `game/controller.py`. **The GUI never applies a move or checks a rule itself.**

## 7. Illegal-wall error codes and the text the GUI shows

| Code | GUI message |
|---|---|
| `OUT_OF_RANGE` | "Walls must be placed inside the board." |
| `OVERLAPS` | "That wall overlaps another wall." |
| `CROSSES` | "That wall crosses another wall." |
| `NO_WALLS_LEFT` | "You have no walls left." |
| `TRAPS_PLAYER_A` | "That wall would completely block player A." |
| `TRAPS_PLAYER_B` | "That wall would completely block player B." |

A pawn move that is not in `pawn_moves(state)` is rejected with "That move isn't allowed."

## 8. GUI <-> controller interface (G1 + G2)

```python
class Game:
    state: State
    def on_human_move(self, move) -> tuple[bool, str]   # validates + applies the HUMAN move only. Never starts the AI.
                                                         # returns (accepted, message); message = error text if rejected
    def ai_move(self) -> tuple[Move, SearchStats]       # search + applies the AI move. Takes at least AI_MIN_DELAY seconds.
    def is_over(self) -> bool
    def check_move(self, move) -> tuple[bool, str]      # read-only: would this move be accepted? Never changes the state.
                                                         # used for the hover preview (green / red)
    def highlights(self) -> list[tuple[int, int]]       # cells the human can move to now (from pawn_moves), for render()
    def reset(self) -> None                             # start a new game (restart key)

# implemented by the GUI (G1) in ui/gui.py and called by the GUI loop run(game), never by the controller:
def render(state, highlights, message): ...
# highlights = list of cells to mark (legal pawn moves), taken from Game.highlights()
def run(game): ...      # the GUI loop (G1). main_gui.py (G2) builds Game() and calls run(game)
```

**Turn order: the player must see every move as its own frame.**

```
human moves -> render -> short pause ("AI is thinking...") -> AI moves -> render
```

The human's move and the AI's reply must **never** appear in the same instant.

1. `on_human_move()` never calls `ai_move()`. It only validates and applies the human's move.
2. After an accepted human move, the GUI calls `render()` and **draws that frame on screen before the AI search starts**.
   The human sees their own move first.
3. Only then does the GUI show "AI is thinking..." and call `ai_move()` as a separate step.
4. `ai_move()` takes **at least `AI_MIN_DELAY` seconds** in total (the search time counts toward it). If the search
   finishes early, it waits for the rest of the time. So an instant reply still has a short, natural pause.
5. The AI's move is then rendered as its own frame. Human input is ignored while the AI is thinking.
6. If the human's move ends the game, `ai_move()` is never called.

No threading in the 11-day plan: the window may freeze during the search, which is fine with the "thinking..." message.

## 9. Workflow: what happens during a game

### Phase 1: The human turn

1. **User input:** the player clicks on the board to move their pawn or place a wall. The GUI (`ui/gui.py`) captures
   the click and translates it into a raw move tuple (e.g. `('wall', ('H', 3, 3))`).
2. **Controller hand-off:** the GUI passes the move to the backend by calling `Game.on_human_move(move)` in
   `game/controller.py`. The GUI stops doing logic here.
3. **Rule validation:** the Controller checks whether the move is allowed. It asks `game/rules.py`
   (via `wall_error(state, wall)` or `legal_moves(state)`).
4. **Rejection or acceptance:**
   - *If invalid:* `rules.py` returns an error code (like `OVERLAPS`). The Controller maps it to the message from
     section 7 ("That wall overlaps another wall.") and returns `(False, message)` to the GUI to display.
   - *If valid:* the Controller calls `apply(state, move)` in `game/board.py`. Because the state is immutable,
     `apply()` does not change the current board. It creates and returns a brand-new `State` object with the wall
     placed (or the pawn moved) and `turn` swapped to the AI.
5. **Render:** `on_human_move` returns `(True, "")`. The GUI loop then reads `game.state` and `game.highlights()` and
   calls `render(state, highlights, message)`. The frame is drawn immediately. The human sees their move appear
   **before** the AI starts thinking.

### Phase 2: The AI turn

1. **Triggering the AI:** once the human's move is on screen, the GUI sees that `state.turn == 1` (Player B).
   It shows a "thinking..." frame and calls `Game.ai_move()` as a separate step (never from inside `on_human_move`).
2. **Starting the search:** `Game.ai_move()` hands the current `State` to `best_move(...)` in `ai/minimax.py`.
3. **Branching the tree:** inside the minimax search, the AI needs to know its options. It calls
   `candidate_moves(state)` from `ai/candidates.py` to get a pruned list of smart moves (ignoring obviously bad
   wall placements to save time).
4. **Evaluating futures:** for every candidate move, minimax simulates the future by calling `apply(state, move)`.
   It then asks `evaluate(state, player)` in `ai/heuristic.py` to score how good that future state is.
5. **Pathfinding math:** to calculate that score, the heuristic needs to know who is closer to winning. It calls
   `path_len_for(state, player)` in `game/pathfinding.py`. Pathfinding calculates the exact number of steps to the
   goal, ignoring pawns but navigating around all the walls in that simulated state.
6. **The decision:** after evaluating thousands of states (for a maximum of about 3 seconds), minimax bubbles up the
   highest-scoring move and returns `(move, SearchStats)`.
7. **The pause:** if the search finished faster than `AI_MIN_DELAY`, `ai_move()` waits for the remaining time, so the
   AI's reply never lands in the same instant as the human's move.
8. **Execution:** the Controller takes the winning move, calls `apply(state, move)` to generate the new official
   `State`. `ai_move()` returns, and the GUI loop calls `render()` with it. The player sees the AI's piece move.

### Phase 3: End condition

After every single `apply()` execution, the system checks `State.winner()` in `game/board.py`. If a pawn has reached
its goal row (row 0 for A, row 8 for B), it returns `0` or `1`, `Game.is_over()` becomes true, and the loop stops.
If the human's move wins, the AI never moves.

## 10. Performance budget (L3 + G2)

- An AI move must finish in **under 3 seconds** at the default depth on a normal laptop. TODO: L3 confirms on Day 7 (when `time_limit` is done).
- `AI_MIN_DELAY = 0.8` seconds, a constant in `game/controller.py`. TODO: G2 tunes it on Day 8 when playing against the
  AI; long enough to feel natural, short enough not to be annoying.
- `shortest_path` per call: TODO (L2 + L3 agree a target on Day 7).

## 11. Repo conventions

- Folders: `game/` (L1, L2; `controller.py` is G2) `ai/` (L3, L4) `ui/` (G1) `experiments/` (L3, L4, each in their
  own function) `tests/` (everyone, one test file per owner) `docs/`. Entry point: `main_gui.py` (G2).
- One branch per feature: `feature/<name>-<topic>`, merged by pull request. `main` must always run.
- **Review ring** (X reviews Y's pull requests): L1 -> L2 -> L3 -> L4 -> G1 -> G2 -> L1
  (so L1 reviews L2's PRs, L2 reviews L3's, L3 reviews L4's, L4 reviews G1's, G1 reviews G2's, G2 reviews L1's)
- Every pull request includes tests. Run all tests from the project root:
  `python -m unittest discover tests`
- Run scripts from the project root too: `python main_gui.py`.
