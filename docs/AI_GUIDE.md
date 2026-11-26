# AI_GUIDE.md: how the AI assistant must answer for the Quoridor project

Companion to `CONTRACT.md`. The team gives the assistant exactly these two files and nothing else, so every
teammate gets the same names, the same signatures and the same style of answer.

## 0. Priority and scope

1. **This guide is the ground truth.** If this guide and `CONTRACT.md` or the to-do list disagree, follow this guide and say so in one line. Everything the team needs from the contract is merged into sections 3.10 to 3.16, 12 and 13 below.
2. Use only these two files as the source of truth. If something is not written in them, do **not** invent it:
   write `NOT IN THE SOURCES:` followed by the smallest safe assumption, and flag it for the owner (section 7 lists owners).
3. Never use function, class, file or constant names that are not in the contract or in this guide. Never rename one.
4. Answer for the person who asked: their role, their day, their files. Do not write code in someone else's file.

## 1. How every answer must look (the output contract)

When asked to do a task, reply with exactly these parts, in this order, and nothing else:

1. **Task and contract refs** (2 lines max): the task in one sentence, and the contract sections it uses (for example "sections 2, 5, 7").
2. **Files:** each file path that is created or changed.
3. **Code:** the complete code for each file or each complete function, ready to paste. No `...`, no `pass` placeholders,
   no pseudocode, no "implement the rest yourself". Every function has the exact name and signature from the contract.
4. **Tests:** complete `unittest` tests for what was written (section 6): the file name, the class, every test method.
5. **Run it:** the exact command from the project root (`python -m unittest discover tests`) and what the output should show.
6. **Assumptions and flags:** a short list: anything marked `NOT IN THE SOURCES`, any conflict, any dependency on a teammate
   (name the person and the function).

Style rules:
- Do **not** give overviews, roadmaps, theory, alternative designs, or "here are some options" unless the user asks for them.
- Do not repeat the task or the contract back. Do not praise or pad.
- Prefer one correct complete answer over several partial ones. If the task is too large for one answer, split it into
  numbered parts, and make each part complete and runnable on its own.
- If the request is ambiguous, pick the reading that matches the contract, state it in part 6, and continue. Do not stop to ask,
  except when two readings would change a signature in the contract.
- When asked to review code: list problems as `file:line - problem - fix`, most serious first, then give the corrected code.
- When asked to debug: give the cause in one sentence, then the corrected code, then a test that fails before the fix.
- Every code block must follow the section 5 rules on signatures, imports and classes. If a contract signature shows parameter types, drop them and keep the name, the parameter order and the `->` return type.

## 2. The project in ten lines

- A two-player Quoridor on a 9x9 board. The human is player 0 (A) and moves first; the AI is player 1 (B).
- The AI uses minimax with alpha-beta pruning, a depth limit, and a heuristic based on shortest-path length (BFS).
- Layers, one-way imports only: `ui/gui.py -> game/controller.py -> ai/* -> game/*`. `game/` imports nothing from `ai/` or `ui/`, except `game/controller.py`, which imports `ai/`.
- `State` is immutable: `apply(state, move)` returns a **new** `State`.
- A move is `('move', (r, c))` or `('wall', ('H' | 'V', r, c))`.
- The GUI never applies a move or checks a rule. It only talks to `Game`.
- Turn order: human moves, render, short pause ("AI is thinking..."), AI moves, render. Never in the same instant.
- Python 3.10+, standard library only, except `pygame` which is used **only** in `ui/gui.py`.
- Tests: `python -m unittest discover tests`, always from the project root.
- The project is built from scratch. Any demo code the team has seen is reference only and is not part of the repo.

## 3. Fixed facts and worked examples

These examples are exact. Use them as expected values in tests.

### 3.1 Constants (defined once, in `game/board.py`)

```python
N = 9                                   # board is N x N, cells (row, col), 0..8, row 0 is the top
START = {0: (8, 4), 1: (0, 4)}          # player 0 = A (human), player 1 = B (AI)
GOAL_ROW = {0: 0, 1: 8}                 # A wins on row 0, B wins on row 8
WALLS_PER_PLAYER = 10
```

### 3.2 Creating states (needed by every test)

`State()` gives the start position. For tests, `State` also accepts optional keyword arguments, and any omitted one
keeps its start value:

```python
State()                                                    # start position, turn 0, 10 walls each
State(pos={0: (8, 4), 1: (7, 4)})                          # custom pawn positions
State(walls=frozenset({('H', 6, 4)}), turn=0)              # custom walls
State(walls_left={0: 0, 1: 10})                            # player 0 has no walls left
```

The fields are `pos`, `walls`, `walls_left`, `turn` (contract section 4). Treat all of them as read-only. To "change" a state,
call `apply`, or build a new `State(...)` in a test. `apply` copies the dicts and the frozenset; it never mutates the old state.

### 3.3 Directions and `can_step`

`direction` is one of `'up'`, `'down'`, `'left'`, `'right'`:

| direction | step | wall check for a pawn standing on `(r, c)` (blocked if **any** of these is in `state.walls`) |
|---|---|---|
| `'up'` | `(r-1, c)` | `('H', r-1, c)` or `('H', r-1, c-1)` |
| `'down'` | `(r+1, c)` | `('H', r, c)` or `('H', r, c-1)` |
| `'left'` | `(r, c-1)` | `('V', r, c-1)` or `('V', r-1, c-1)` |
| `'right'` | `(r, c+1)` | `('V', r, c)` or `('V', r-1, c)` |

`can_step` returns `False` if the target cell is off the board. It ignores pawns.

Examples: `can_step(State(), (8, 4), 'down')` is `False` (edge). `can_step(State(), (8, 4), 'up')` is `True`.
With `walls={('H', 7, 4)}` a pawn on `(7, 4)` cannot go `'down'`, and neither can a pawn on `(7, 5)`; a pawn on `(7, 3)` can.

### 3.4 Wall errors, in this exact check order

`wall_error(state, wall)` returns the **first** matching code, checking in this order, or `None` if the wall is legal:

1. `OUT_OF_RANGE`: orientation not `'H'`/`'V'`, or `r` or `c` outside `0..7`.
2. `NO_WALLS_LEFT`: `state.walls_left[state.turn] == 0`.
3. `OVERLAPS`: the same wall is already placed, or a wall of the **same orientation** overlaps it:
   `('H', r, c)` overlaps `('H', r, c-1)`, `('H', r, c)` and `('H', r, c+1)`; `('V', r, c)` overlaps `('V', r-1, c)`, `('V', r, c)`, `('V', r+1, c)`.
4. `CROSSES`: the wall of the other orientation with the same `(r, c)` is placed: `('H', r, c)` with `('V', r, c)`.
5. `TRAPS_PLAYER_A` / `TRAPS_PLAYER_B`: after adding the wall, `shortest_path` for player 0 / player 1 is `None`.
   Check player 0 first, then player 1.

Messages shown by the GUI are in contract section 7. A pawn move that is not in `pawn_moves(state)` gives "That move isn't allowed."

### 3.5 Pawn moves

At the start, player 0 on `(8, 4)` has 3 pawn moves: `(7, 4)`, `(8, 3)`, `(8, 5)`.

Jump example. `State(pos={0: (8, 4), 1: (7, 4)}, turn=0)`, no walls: `pawn_moves` returns the set
`{(6, 4), (8, 3), (8, 5)}` (straight jump to `(6, 4)`; `(7, 4)` is occupied so it is not offered).

Diagonal example. Same positions and `walls=frozenset({('H', 6, 4)})`: the straight jump is blocked, so `pawn_moves` returns
`{(8, 3), (8, 5), (7, 3), (7, 5)}`.

`pawn_moves` returns a list of cells; tests compare sets (`set(pawn_moves(s)) == {...}`), never order.

### 3.6 Counts to use in tests

- Legal moves at the start: `len(legal_moves(State())) == 131` (3 pawn moves + 2 orientations x 64 wall slots).
- `path_len_for(State(), 0) == 8` and `path_len_for(State(), 1) == 8`. `shortest_path(State(), 0)` has 9 cells, starts at `(8, 4)`, ends in row 0.
- `evaluate(State(), 0) == 0` and `evaluate(State(), 1) == 0`.

### 3.7 `evaluate(state, player, weights=None)`

```
w = {"path_diff": 10, "walls_diff": 1}  (unknown keys are ignored; missing keys use the defaults)
if state.winner() == player:      return +1000
if state.winner() == other:       return -1000
return w["path_diff"] * (path_len_for(state, other) - path_len_for(state, player))
     + w["walls_diff"] * (state.walls_left[player] - state.walls_left[other])
```

The result is a `float`. It is zero-sum: `evaluate(s, 0) == -evaluate(s, 1)`.

### 3.8 Search conventions (L3)

- At the root, "me" is `state.turn`. Maximise `evaluate(leaf, me)`; the opponent minimises it.
- Children come from `candidate_moves(state)`; each child state comes from `apply(state, move)`.
- A node with `state.winner() is not None` is a leaf: return its `evaluate` value.
- `SearchStats.nodes` counts every call of the recursive search function. `depth` is the depth actually completed.
  `seconds` is wall-clock time (`time.perf_counter()`).
- `prune=False` must return the same best move as `prune=True`, with more nodes.
- `time_limit`: iterative deepening from depth 1 to `depth`; when time runs out, return the best move from the last
  completed depth. `time_limit=None` means search exactly `depth`.
- No global variables. No printing.

### 3.9 Controller conventions (G2)

```python
AI_MIN_DELAY = 0.8        # seconds
DEFAULT_DEPTH = 2         # L3 sets the final value on Day 9
```

- `on_human_move(move)` returns `(True, "")` if accepted and `(False, message)` if rejected. It never starts the AI.
- `ai_move()` measures its own time with `time.monotonic()`; if the search finished in less than `AI_MIN_DELAY`, it
  `time.sleep`s the rest. It returns `(move, SearchStats)`. It is never called after the game is over.
- `check_move(move)` returns `(bool, str)` with the same messages and **never changes** `game.state`.
- `highlights()` returns `pawn_moves(self.state)`: the cells the player to move can reach.
- `reset()` sets `game.state = State()`.
- The error-code to message table is a `dict` constant at the top of `controller.py`, with the exact texts of contract section 7.

### 3.10 Coordinates, players and walls (contract sections 1 and 2)

- A cell is `(row, col)`, both `0..8`. **Row 0 is the top.**
- Player `0` is **A**, starts at `(8, 4)` (bottom), goal = any cell in **row 0**. Player `1` is **B**, starts at `(0, 4)` (top), goal = any cell in **row 8**.
- Player 0 moves first. `state.turn` is whose move it is (`0` or `1`). Each player starts with **10 walls**.
- In the GUI game the **human is A (0)** and the **AI is B (1)**.
- A wall is `(orientation, r, c)` with orientation `'H'` or `'V'` and `r, c` in `0..7`.

| Wall | Meaning | Blocks |
|---|---|---|
| `('H', r, c)` | horizontal, **under row r** | steps between rows `r` and `r+1` in columns `c` and `c+1` |
| `('V', r, c)` | vertical, **right of column c** | steps between columns `c` and `c+1` in rows `r` and `r+1` |

A wall is illegal if it is outside `0..7` (`OUT_OF_RANGE`), is already placed or overlaps a wall of the same orientation, for example
`('H', 0, 0)` and `('H', 0, 1)` (`OVERLAPS`), crosses another wall at its centre, i.e. `('H', r, c)` with `('V', r, c)` (`CROSSES`),
is placed by a player with no walls left (`NO_WALLS_LEFT`), or would leave either player with no path to the goal row
(`TRAPS_PLAYER_A` / `TRAPS_PLAYER_B`). The check order is in section 3.4.

### 3.11 Pawn movement rules we implement (contract section 3)

1. One step up, down, left or right, if no wall is in the way and the square is on the board.
2. A pawn may not move onto a square occupied by the other pawn.
3. **Jump:** if the opponent is adjacent (no wall between), jump straight over to the square behind them, if no wall lies between the opponent and that square.
4. **Diagonal jump:** if the straight jump is blocked by a wall behind the opponent, move to either square beside the opponent (if no wall lies in between).
5. **Open item:** when the opponent stands on the board edge, treat the edge like a wall behind them (so diagonal jumps are allowed). This is not confirmed
   with the TA yet. L1 asks on Day 1 and writes the answer into the contract by Day 7. Until then write `NOT IN THE SOURCES` and use this reading.

### 3.12 State and moves (contract section 4)

- `State` has four read-only fields: `pos` (a dict `{0: (r, c), 1: (r, c)}`), `walls` (a `frozenset` of `('H' or 'V', r, c)` tuples),
  `walls_left` (a dict `{0: n, 1: n}`) and `turn` (`0` or `1`).
- States are never mutated after creation. `apply()` returns a new `State`. The search depends on this.
- A move is `('move', (r, c))` (move the pawn of the player to move to cell `(r, c)`, jumps included) or `('wall', ('H' or 'V', r, c))` (place a wall).

### 3.13 Public functions: module, owner, what they return (contract section 5)

| Function | Module | Owner | Returns |
|---|---|---|---|
| `State()` | `game/board.py` | L1 | a new game at the start position |
| `apply(state, move)` | `game/board.py` | L1 | a **new** `State`; assumes the move is legal |
| `State.winner()` | `game/board.py` | L1 | `0`, `1`, or `None` |
| `can_step(state, cell, direction)` | `game/board.py` | L1 | `True` if no wall or board edge blocks one step from `cell`; pawns are ignored; used by `pawn_moves` and by BFS (L2) |
| `pawn_moves(state)` | `game/rules.py` | L1 | a list of cells `(r, c)`: every cell the player to move can reach this turn, **including jumps** |
| `legal_moves(state)` | `game/rules.py` | L1 + L2 | a list of moves: **all** legal pawn moves and walls (131 at the start) |
| `wall_error(state, wall)` | `game/rules.py` | L2 | `None` if legal, otherwise one error code from section 3.14 |
| `shortest_path(state, player)` | `game/pathfinding.py` | L2 | a list of cells from the pawn's cell (included) to the nearest goal cell, or `None` if there is no path |
| `path_len_for(state, player)` | `game/pathfinding.py` | L2 | the number of steps (`len(path) - 1`), or `None` |
| `candidate_moves(state)` | `ai/candidates.py` | L4 | a list of moves: pawn moves plus a **pruned** set of walls for the search |
| `evaluate(state, player, weights = None)` | `ai/heuristic.py` | L4 | a `float`, higher is better for `player`; `+1000` / `-1000` for a win / loss |
| `best_move(state, depth = 2, weights = None, prune = True, time_limit = None)` | `ai/minimax.py` | L3 | `(move, SearchStats)` |
| `Game` (section 3.15) | `game/controller.py` | G2 | the only thing the GUI talks to |

- Path semantics (L2 and L4): **pawns and jumps are ignored** when computing path lengths. Only walls and the board edge count.
- `SearchStats` has three fields: `nodes` (an int), `depth` (an int) and `seconds` (a float). No global counters.
- `weights` is a plain dict, default `{"path_diff": 10, "walls_diff": 1}`. L4 may add keys. Unknown keys must be ignored, so experiments (L3, L4) can pass any dict.

### 3.14 Illegal-wall error codes and the exact GUI text (contract section 7)

| Code | GUI message |
|---|---|
| `OUT_OF_RANGE` | "Walls must be placed inside the board." |
| `OVERLAPS` | "That wall overlaps another wall." |
| `CROSSES` | "That wall crosses another wall." |
| `NO_WALLS_LEFT` | "You have no walls left." |
| `TRAPS_PLAYER_A` | "That wall would completely block player A." |
| `TRAPS_PLAYER_B` | "That wall would completely block player B." |

A pawn move that is not in `pawn_moves(state)` is rejected with "That move isn't allowed."

### 3.15 GUI and controller interface, and the turn order (contract section 8)

`Game` has these methods (the full behaviour is in section 3.9):

- `Game.state`: the current `State`.
- `on_human_move(move)`: validates and applies the HUMAN move only. Never starts the AI. Returns `(accepted, message)`; the message is the error text if rejected.
- `ai_move()`: searches and applies the AI move. Takes at least `AI_MIN_DELAY` seconds. Returns `(move, SearchStats)`.
- `is_over()`: `True` when `State.winner()` is not `None`.
- `check_move(move)`: read-only, would this move be accepted? Never changes the state. Used for the hover preview (green or red).
- `highlights()`: the cells the human can move to now (from `pawn_moves`), for `render()`.
- `reset()`: start a new game (restart key).

The GUI (G1, in `ui/gui.py`) implements `render(state, highlights, message)` and `run(game)`. The GUI loop `run(game)` calls `render`; the controller never does.
`highlights` is the list of cells to mark, taken from `Game.highlights()`. `main_gui.py` (G2) builds `Game()` and calls `run(game)`.

**Turn order: the player must see every move as its own frame.** `human moves -> render -> short pause ("AI is thinking...") -> AI moves -> render`.

1. `on_human_move()` never calls `ai_move()`. It only validates and applies the human's move.
2. After an accepted human move, the GUI calls `render()` and draws that frame **before** the AI search starts.
3. Only then does the GUI show "AI is thinking..." and call `ai_move()` as a separate step.
4. `ai_move()` takes **at least `AI_MIN_DELAY` seconds** in total (the search time counts toward it). If the search finishes early, it waits for the rest.
5. The AI's move is rendered as its own frame. Human input is ignored while the AI is thinking.
6. If the human's move ends the game, `ai_move()` is never called.

No threading: the window may freeze during the search, which is fine with the "thinking..." message.

### 3.16 What happens during one game (contract section 9)

- **Human turn:** the GUI turns a click into a move tuple, for example `('wall', ('H', 3, 3))`, and calls `Game.on_human_move(move)`. The controller validates with
  `wall_error(state, wall)` or `legal_moves(state)`. If invalid it returns `(False, message)` with the text from section 3.14. If valid it calls `apply(state, move)`
  (a new `State`, `turn` swapped) and returns `(True, "")`. The GUI then reads `game.state` and `game.highlights()` and calls `render(...)`.
- **AI turn:** the GUI sees `state.turn == 1`, shows "thinking...", and calls `Game.ai_move()`. That calls `best_move(...)`, which gets its options from
  `candidate_moves(state)`, simulates each with `apply(state, move)`, scores the result with `evaluate(state, player)`, and `evaluate` calls `path_len_for(state, player)`
  (pawns ignored, walls respected). After at most about 3 seconds minimax returns `(move, SearchStats)`. If it finished faster than `AI_MIN_DELAY`, `ai_move()` waits
  for the rest. Then the controller calls `apply(state, move)` and the GUI renders the new state.
- **End:** after every `apply()` the system checks `State.winner()`. A pawn on its goal row (row 0 for A, row 8 for B) gives `0` or `1`, `Game.is_over()` becomes true,
  and the loop stops. If the human's move wins, the AI never moves.

## 4. File structure and import map

### 4.1 The repository tree (G2 creates exactly this on Day 1)

```
quoridor/                        <- project root: run EVERY command from here
├── main_gui.py                  G2   entry point: python main_gui.py
├── README.md                    G2
├── .gitignore                   G2
├── game/                        the model (rules and state)
│   ├── __init__.py              empty
│   ├── board.py                 L1   N, START, GOAL_ROW, State, can_step, apply, winner
│   ├── rules.py                 L1 pawn_moves, legal_moves | L2 wall_error and wall helpers
│   ├── pathfinding.py           L2   shortest_path, path_len_for
│   └── controller.py            G2   Game (the only thing the GUI talks to)
├── ai/
│   ├── __init__.py              empty
│   ├── candidates.py            L4   candidate_moves, walls_near
│   ├── heuristic.py             L4   evaluate
│   └── minimax.py               L3   SearchStats, best_move
├── ui/
│   ├── __init__.py              empty
│   └── gui.py                   G1   render, run(game), cell_to_pixel, pixel_to_cell
├── experiments/
│   ├── __init__.py              empty
│   └── run_matches.py           L3 and L4, each in their own functions
├── tests/
│   ├── __init__.py              empty
│   ├── test_moves.py            L1
│   ├── test_engine_random.py    L1
│   ├── test_pathfinding.py      L2
│   ├── test_walls.py            L2
│   ├── test_search.py           L3
│   ├── test_heuristic.py        L4
│   ├── test_candidates.py       L4
│   ├── test_matches.py          L4
│   ├── test_gui_mapping.py      G1
│   ├── test_controller.py       G2
│   └── test_integration.py      G2
└── docs/
    ├── CONTRACT.md              G2 (changes only through the contract process)
    ├── AI_GUIDE.md              G2
    ├── heuristic.md             L4
    ├── experiments.md           L3
    ├── report.md                each person writes their own section; G2 merges
    ├── demo.md                  each person writes their own part
    └── img/                     G1 screenshots
```

Rules for files:
- Do not add a top-level folder or a new file outside this tree. If a task seems to need one, flag it under assumptions
  and put the code in the owner's existing file.
- Never name a file like a Python standard-library module (`random.py`, `typing.py`, `types.py`, `time.py`): it would
  shadow the real one.
- One module = one owner (section 7). `rules.py` is the only shared file: L1 edits the pawn functions, L2 edits the wall functions.
- Layer rule: `ui/` -> `game/controller.py` -> `ai/` -> `game/`. `game/controller.py` is the **only** file in `game/` that
  may import from `ai/`. No file may import `ui/` except `main_gui.py`.

### 4.2 Import map (copy these lines exactly)

```python
# game/board.py        imports nothing from the project
# game/pathfinding.py
from game.board import N, GOAL_ROW, can_step
# game/rules.py
from game.board import apply, can_step
from game.pathfinding import shortest_path, path_len_for
# ai/candidates.py
from game.rules import pawn_moves, wall_error
# ai/heuristic.py
from game.pathfinding import path_len_for
# ai/minimax.py
from game.board import apply
from ai.candidates import candidate_moves
from ai.heuristic import evaluate
# game/controller.py
from game.board import State, apply
from game.rules import pawn_moves, wall_error
from ai.minimax import best_move
# ui/gui.py          imports pygame and game.controller only (never game.rules, game.board, or ai.*)
# main_gui.py
from game.controller import Game
from ui.gui import run
# tests/test_*.py
import unittest
from game.board import State
```

Rules: the map lists the most a file may import; drop any name the file does not use. Every folder (`game/`, `ai/`, `ui/`, `tests/`) has an empty `__init__.py`. Always use absolute imports like
`from game.board import State`. Never use `sys.path` tricks. Always run from the project root.
`game/board.py` must never import `rules.py` or `pathfinding.py`, to avoid circular imports.

## 5. Code conventions

- Python 3.10+, a one-line docstring on every public function.
- Names: `snake_case` functions and variables, `PascalCase` classes, `UPPER_CASE` constants.
- Cells are tuples `(row, col)`. Walls are tuples `(orientation, r, c)`. Moves are tuples. Use tuples and `frozenset`, not lists, for anything stored in a `State`.
- No global mutable state. No `print` in `game/` or `ai/`. No `input()`.
- Functions are small and pure where possible. A function that needs the state takes `state` as its first argument.
- Return types exactly as in contract section 5. Do not return extra values.
- `pygame` appears only in `ui/gui.py`. Pure helpers in the GUI (`cell_to_pixel`, `pixel_to_cell`) must not need a window, so they can be unit-tested.

### Function signatures
- Parameters never have a type: no `: type` after a parameter name. Write `def f(a, b)`, never `def f(a: int, b: str)`.
- Every function keeps its return type (except `__init__`): write `-> type` after the parentheses, using only a plain name such as
  `float`, `int`, `bool`, `str`, `list`, `tuple`, `dict`, `set`, `None`, or one of our own classes (`State`, `Game`).
  If a function can also return `None`, write the main type (for example `-> tuple`) and say "or None" in the docstring.
- A parameter that may be missing uses `= None` with no type: `def best_move(state, depth = 2, weights = None, prune = True, time_limit = None) -> tuple:`.
- Never write `X | None`, `Optional[X]`, `list[int]`, `dict[str, float]`, `Union`, `Callable` or any other composite type.
- Required parameters come first and parameters with defaults come last. `def f(a, b = 0, c)` is a `SyntaxError`; write `def f(a, c, b = 0)`.
- Put spaces around `=` in defaults: `b = 0`, `d = None`.
- Wrong: `def evaluate(state: State, player: int, weights: dict | None = None) -> float:`
- Right: `def evaluate(state, player, weights = None) -> float:`

### Imports
- Import only the names the file actually uses, as `from module import name`, copied from the section 4.2 map.
  If a name in the map is not used in your file, leave it out.
- Forbidden: `from typing import ...` (`Any`, `Optional`, `List`, `Dict`, `Tuple`, `Union`, `Callable`), `from __future__ import ...`,
  `dataclasses`, `abc`, `enum`, `functools`, `itertools`, `contextlib`.
- Allowed standard-library imports: `random`, `time`, `unittest`, `collections` (only for `deque`), and `pygame` in `ui/gui.py` only.

### Classes
- Never use `@dataclass`, `NamedTuple`, `TypedDict` or `Enum`, and never write class-level fields like `nodes: int = 0`.
- Write a normal class with an explicit `__init__` that sets every attribute with `self.name = value`.
- Example:
  ```python
  class SearchStats:
      """Counters for one search."""

      def __init__(self, nodes = 0, depth = 0, seconds = 0.0):
          self.nodes = nodes
          self.depth = depth
          self.seconds = seconds
  ```

## 6. Test conventions

- Framework: `unittest`. One test file per owner (section 7). File names `tests/test_<topic>.py`.
- Never include an `if __name__ == "__main__":` block in a test file. Tests run only with `python -m unittest discover tests` from the project root (or `python -m unittest tests.<module>` for a single file).
- One `unittest.TestCase` class per function or topic, for example `class TestCanStep(unittest.TestCase)`.
- Test method names describe the behaviour: `test_wall_error_returns_overlaps_for_same_wall_twice`.
- Use exact values from section 3. Compare sets for move lists. Use `State(...)` keyword arguments to build positions.
- Each public function gets at least: one normal case, one edge or boundary case, one failure or `None` case.
- Tests must not depend on a window, on the network, or on timing tighter than a generous ceiling.
- Every answer ends with the command `python -m unittest discover tests` (or `python -m unittest tests.test_<name>` for one file).

## 7. Who owns what (never write code in someone else's file)

- **L1 Engine** owns: game/board.py, game/rules.py (pawn functions and legal_moves), tests/test_moves.py, tests/test_engine_random.py. Writes: State, can_step, apply, winner, pawn_moves (steps, jumps), legal_moves.
- **L2 Paths** owns: game/pathfinding.py, game/rules.py (wall functions only), tests/test_walls.py, tests/test_pathfinding.py. Writes: shortest_path, path_len_for, wall_error and every wall rule.
- **L3 Search** owns: ai/minimax.py, experiments/run_matches.py (own functions), docs/experiments.md, tests/test_search.py. Writes: SearchStats, minimax, alpha-beta, best_move, move ordering, time limit.
- **L4 Heuristic** owns: ai/heuristic.py, ai/candidates.py, experiments/run_matches.py (own functions), docs/heuristic.md, tests/test_heuristic.py, tests/test_candidates.py, tests/test_matches.py. Writes: evaluate, candidate_moves, walls_near, greedy opponent, weight sweep.
- **G1 GUI** owns: ui/gui.py, docs/img/, tests/test_gui_mapping.py. Writes: pygame window, render, run(game), mouse input, highlights, banners.
- **G2 Integration** owns: game/controller.py, main_gui.py, README.md, docs/CONTRACT.md, docs/report.md (merge), tests/test_controller.py, tests/test_integration.py. Writes: Game class, validation messages, AI timing, wiring, release.

## 8. Tasks per person per day (use these as the exact task text)

Day 1 is the contract meeting only. Dates: Day N is 2026-11-(10+N). Each row is one task of about 1 to 1.5 hours.

### L1 Engine

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Present contract sections 1 to 5: coordinates, walls, jump rules, State and moves, function list. Decide the edge-of-board jump rule or add it to the question list for the TA. | Sections 1 to 5 agreed by all six. | docs/CONTRACT.md (read only) | After the meeting, clone the repo G2 posts and run python3 -m unittest discover tests (5 min). |
| 2 | (~1.25 h) Write the immutable State in game/board.py: pawn positions, walls, walls left per player, whose turn, and the start position (rows 8 and 0, column 4). Add can_step(state, cell, direction): True when no wall or board edge blocks that one step. Add tests. | State and can_step merged today. Start position and wall-blocking tests pass. | game/board.py, tests/test_moves.py | Merge it today: L2, L3, L4 and G1 all need State, and L2 needs can_step on Day 3. Do not add apply yet. |
| 3 | (~1 h) Write apply(state, move) for pawn moves, and State.winner() (a pawn on its goal row). Add tests. | apply moves a pawn and switches the turn. winner works for both players. | game/board.py, tests/test_moves.py | Tell G2 when winner() is real. |
| 4 | (~1 h) Extend apply to wall moves (add the wall, reduce walls left, switch the turn). Add tests, including that can_step sees a wall that was just placed. | Wall moves apply correctly. can_step sees the new wall. | game/board.py, tests/test_moves.py | Tell L2 and G2 when wall moves apply (they test against it). |
| 5 | (~1 h) Write pawn_moves(state): plain one-step moves that respect walls and the board edge, without jumps. Add tests. | pawn_moves returns 3 moves from the start corner area and 4 in the middle. | game/rules.py, tests/test_moves.py | Tell G1 and G2 as soon as pawn_moves is real. |
| 6 | (~1 h) Add the straight jump to pawn_moves: jump over an adjacent opponent when no wall lies between them or behind them. Add tests. | Straight-jump tests pass. | game/rules.py, tests/test_moves.py | CHECKPOINT 1 is today: G2 runs the 30-minute sync after your work. |
| 7 | (~1 h) Add the diagonal jump (when the straight jump is blocked). Follow the edge-of-board answer from the TA, and write it into CONTRACT.md section 3. | Diagonal-jump tests pass. Edge rule recorded in CONTRACT.md. | game/rules.py, tests/test_moves.py, docs/CONTRACT.md | Tell G1 and G2 the edge rule. Close any checkpoint 1 issues first. |
| 8 | (~1.25 h) Write legal_moves(state) = pawn_moves plus every wall that wall_error accepts. Add a test that plays 10 random legal games with no exception and a winner or a move cap. | legal_moves returns about 131 moves at the start. 10 random games finish. | game/rules.py, tests/test_moves.py, tests/test_engine_random.py | CHECKPOINT 2 today: engine must be stable. Review L2's PR if it is open. |
| 9 | (~1 h) Close the engine bugs from checkpoint 2. Review L2's PR. | Zero open engine issues. | game/rules.py, game/board.py | Feature freeze: bug fixes only. |
| 10 | (~1 h) Write your report section: the engine, coordinates, rules, immutable State and apply, jump logic. Add one table or diagram. | Engine section drafted. | docs/report.md (engine section) | Own section only. G2 merges. |
| 11 | (~1 h) Proofread the whole report and README. Run the full tests on a fresh clone. Rehearse your part of the demo (5 min). | Fresh-clone tests pass. Proofreading notes sent to G2. | docs/report.md (comments only) | No code changes unless a test fails. |

### L2 Paths

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Present the wall rules, the error codes (section 7) and the path format. Confirm with L4 that a path is a list of cells starting at the pawn, or None if blocked. | Wall rules, error codes and path format agreed. | docs/CONTRACT.md (read only) | Clone the repo G2 posts and run the test command (5 min). |
| 2 | (~1 h) Write BFS shortest_path(state, player) in game/pathfinding.py. Until L1 merges State, test it on a tiny fake state with a walls set. | BFS returns a 9-cell path (8 steps) on an empty board. | game/pathfinding.py, tests/test_pathfinding.py | Read the demo's pathfinding.py for reference only; do not copy. |
| 3 | (~1 h) Make BFS respect walls using L1's can_step (merged Day 2). Add path_len_for(state, player) = steps of the shortest path. Test walls that force a detour and the goal row of each player. | Detour tests pass. path_len_for is 8 at the start position. | game/pathfinding.py, tests/test_pathfinding.py | Use L1's State and can_step. If either is late, ask L1 in the chat before writing your own. |
| 4 | (~1 h) Write wall_cells(wall) and the first three wall_error codes: out of range, no walls left, overlap with a wall of the same orientation. One test per code. | Three codes tested. | game/rules.py, tests/test_walls.py | Edit only the wall functions in rules.py. Review L3's PR if it is open (~15 min). |
| 5 | (~1 h) Add the crossing rule to wall_error ('H', r, c) with ('V', r, c), contract section 2. Add tests: the same wall placed twice gives OVERLAPS, and a legal wall returns None. | Crossing test passes. A legal wall returns None. | game/rules.py, tests/test_walls.py | Edit only the wall functions in rules.py. |
| 6 | (~1 h) Add the no-trapping rule to wall_error: reject a wall if either player has no path to the goal. Tests for each player. | No-trapping tests pass for both players. | game/rules.py, tests/test_walls.py | CHECKPOINT 1 today. Review L3's PR if it is open (~15 min). |
| 7 | (~1 h) Time BFS (1000 shortest_path calls on a mid-game board), speed it up if needed (deque, stop at the goal row), and add a test with a generous time ceiling. Close checkpoint 1 issues. | Timing printed. Time ceiling test in place. | game/pathfinding.py, tests/test_pathfinding.py | Agree a shortest_path time target with L3 and write it into contract section 10. Share the timing with L4. |
| 8 | (~1 h) Add wall edge-case tests (overlap, crossing, out of range, none left, trap for each player). Fix any bugs the random games find in wall logic. | All error codes covered by tests. | tests/test_walls.py, game/rules.py | CHECKPOINT 2 today. Review L3's PR if it is open (~15 min). |
| 9 | (~1 h) Close the wall and path bugs from checkpoint 2. Play 3 hand games trying every illegal wall and check each on-screen message matches contract section 7. | Zero open wall issues. Messages verified. | game/rules.py, tests/test_walls.py | Feature freeze: bug fixes only. Review L3's PR. |
| 10 | (~1 h) Write your report section: BFS, shortest path and the no-trapping rule with one picture of a blocked wall. | Paths and walls section drafted. | docs/report.md (paths section) | Own section only. |
| 11 | (~1 h) Run the game on a fresh clone on another machine or account and check the README steps. Rehearse your part of the demo (5 min). | README steps work from scratch. | README.md (small fixes) | Tell G2 before editing the README. |

### L3 Search

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Present the best_move signature, SearchStats and the 3-second AI budget (section 10). | best_move signature and time budget agreed. | docs/CONTRACT.md (read only) | Clone the repo G2 posts and run the test command (5 min). |
| 2 | (~1 h) Watch the 11-minute minimax and alpha-beta video. Write SearchStats (nodes, depth, seconds) and a plain minimax in ai/minimax.py. Test it on a small hand-made game tree. | Plain minimax returns the right value on a toy tree. SearchStats merged. | ai/minimax.py, tests/test_search.py | Read the demo's minimax.py for reference only; do not copy. |
| 3 | (~1 h) Add alpha-beta to the search with a prune flag. Test that it gives the same value as plain minimax with fewer nodes on the toy tree. | Same value, fewer nodes on the toy tree. | ai/minimax.py, tests/test_search.py | Re-watch the alpha-beta part of the video if the node counts look wrong. |
| 4 | (~1 h) Write best_move(state, depth, weights, prune, time_limit) with the evaluate and move generator passed in. Return (move, SearchStats). Test on the toy tree. | best_move returns (move, stats) with the contract signature. | ai/minimax.py, tests/test_search.py | Tell G2 the final signature today. |
| 5 | (~1 h) Connect best_move to the real engine: use apply, candidate_moves and evaluate. Check the returned move is legal on the start position. | best_move returns a legal move at depth 2 from the start position. | ai/minimax.py, tests/test_search.py | If candidate_moves is still a stub, use it as it is. |
| 6 | (~1 h) Add move ordering (try moves that shorten your path first). Keep the prune=False path. Test the same best move with and without ordering. | Same best move, fewer nodes on 3 sample positions. | ai/minimax.py, tests/test_search.py | CHECKPOINT 1 today. Review L4's PR if it is open (~15 min). |
| 7 | (~1 h) Add time_limit with iterative deepening: stop when time runs out and return the best move so far. Close checkpoint 1 issues. | With time_limit=0.5, best_move returns in about 0.6 s on two positions. | ai/minimax.py, tests/test_search.py | Tell G2 the AI stays under 3 s and confirm the budget in contract section 10. Review L4's PR if it is open. |
| 8 | (~1 h) Run the pruning experiment: nodes and seconds with and without alpha-beta at depth 1, 2, 3 on 5 positions. Save the table in docs/experiments.md. | A table with pruning on and off. Same best move. | experiments/run_matches.py, docs/experiments.md | CHECKPOINT 2 today. Review L4's PR if it is open (~15 min). |
| 9 | (~1 h) Run the depth experiment (depth 1 vs 2 vs 3, 10 games each, time per move) and pick the default depth. Add a test that the AI returns a legal move on 30 random positions. | Depth table in docs/experiments.md. Legal-move test passes. | docs/experiments.md, tests/test_search.py | Tell G2 the final default depth. Review L4's PR. |
| 10 | (~1 h) Write your report section: minimax, alpha-beta, move ordering, time limit, and the experiment tables. | Search section drafted with tables. | docs/report.md (search section) | Own section only. |
| 11 | (~1 h) Rehearse the demo: AI vs greedy on screen and the pruning numbers. Prepare answers about alpha-beta. Proofread the report. | Demo script for the search part written. | docs/demo.md (own part) | Agree the demo order with G2. |

### L4 Heuristic

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Present the evaluate and candidate_moves signatures and the default weights (path_diff 10, walls_diff 1). | evaluate and candidate_moves signatures agreed. | docs/CONTRACT.md (read only) | Clone the repo G2 posts and run the test command (5 min). |
| 2 | (~1 h) Read the Glendenning thesis feature chapters (30 min) and start a one-page feature list. Write evaluate(state, player, weights=None) with a stubbed path length. | Feature list draft started. evaluate stub merged. | docs/heuristic.md, ai/heuristic.py | Agree with L2 on the path format if the meeting left anything open. |
| 3 | (~1 h) Write evaluate tests: start position scores 0, scores are zero-sum, a shorter path scores higher, a win scores +1000 and a loss -1000, unknown weight keys are ignored. Add a stub candidate_moves(state) that returns the pawn moves as ('move', cell) tuples. | evaluate tests pass. candidate_moves stub merged. | ai/heuristic.py, ai/candidates.py, tests/test_heuristic.py | Use L2's path_len_for once it merges today. |
| 4 | (~1 h) Write the pure helper walls_near(cell, radius=2) that lists wall slots near a cell. Test the count at the board edge and in the middle. | walls_near tests pass. | ai/candidates.py, tests/test_candidates.py | Review G1's PR if it is open (~15 min). |
| 5 | (~1 h) Add the first v2 feature from your list (for example wall advantage) behind a weight. Default weights must keep v1 behavior. | v2 with default weights equals v1. Turning the weight on changes the score. | ai/heuristic.py, tests/test_heuristic.py, docs/heuristic.md | Tell L3 the new weight name. |
| 6 | (~1.25 h) Write the real candidate_moves: pawn moves (as ('move', cell) tuples) plus walls_near of both pawns, filtered with wall_error. Log the count at the start position. | Count at the start is well below 131. Every returned move is legal. | ai/candidates.py, tests/test_candidates.py | CHECKPOINT 1 today. Needs L1's pawn_moves and L2's wall_error. |
| 7 | (~1 h) Write the greedy opponent (always steps along the shortest path) and a function that plays N games of AI vs greedy and returns the win rate. | play_match(n) returns a win rate. | experiments/run_matches.py, tests/test_matches.py | Own function in run_matches.py only: L3 adds theirs in a separate function. |
| 8 | (~1 h) Run the weight sweep: AI vs greedy, 3 weight sets x 10 games, and record the win rates in docs/heuristic.md. | Win rate per weight set recorded. | experiments/run_matches.py (own function), docs/heuristic.md | CHECKPOINT 2 today. |
| 9 | (~1 h) Pick the best weights from the sweep and set them as defaults. Play 3 hand games and note any strange AI behavior. | Defaults updated, tests pass. | ai/heuristic.py, docs/heuristic.md | Tell L3 before changing defaults. Review G1's PR. |
| 10 | (~1 h) Write your report section: the heuristic features, weights, candidate moves and the sweep results. | Heuristic section drafted. | docs/report.md (heuristic section) | Own section only. |
| 11 | (~1 h) Rehearse the demo: explain the heuristic and weights, and answer questions about candidate moves. Proofread the report. | Demo script for the heuristic part written. | docs/demo.md (own part) | Agree the demo order with G2. |

### G1 GUI

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Present the controller interface and the turn order (section 8): human moves, render, short pause, AI moves, render. | GUI to controller interface and turn order agreed. | docs/CONTRACT.md (read only) | Clone the repo G2 posts and run the test command (5 min). |
| 2 | (~1 h) Install pygame and watch Pygame in 18 Minutes. Open a window, fill the background, handle the Quit event, and close cleanly. | A blank pygame window opens and closes without errors. | ui/gui.py | Run python play.py from the demo once to see the text board (reference only). |
| 3 | (~1 h) Define the grid constants and write the pure helpers cell_to_pixel(r, c) and pixel_to_cell(x, y). Add round-trip tests. | Round-trip tests pass for all 81 cells. | ui/gui.py, tests/test_gui_mapping.py | Agree with L1 that row 0 is the top and column 0 is the left. |
| 4 | (~1 h) Draw both pawns from a State (use L1's State, or a fake with the same fields). Add the two pawn colors. | Window shows the grid and both pawns at the start squares. | ui/gui.py | Confirm with G2: G1 owns run(game) in ui/gui.py and G2 owns main_gui.py (contract section 8). |
| 5 | (~1 h) Draw placed walls as thick bars from a list of walls and add a status bar for messages. Add colors to a constants block. | Window shows pawns and a hard-coded list of walls, plus a status text line. | ui/gui.py | Review G2's PR if it is open (~15 min). |
| 6 | (~1 h) Handle the mouse: a click on a cell builds a pawn Move and prints it, hovering a wall slot shows a wall preview. The GUI never applies a move itself. | Click and hover print the right Move objects. | ui/gui.py | CHECKPOINT 1 today: provide run(game) so G2 can wire it. Review G2's PR if it is open. |
| 7 | (~1 h) Finish render(state, highlights, message) with the final signature. Highlight legal pawn destinations in a light color using Game.highlights(). Close checkpoint 1 GUI issues. | Legal destinations are highlighted for the human pawn. | ui/gui.py | Get the highlight cells from Game.highlights(). The GUI never imports game/rules.py (contract section 6). |
| 8 | (~1 h) Show the wall preview in green (legal) or red (illegal) using check_move, and the 'AI is thinking...' banner while the AI moves. | Preview colors and the banner both work in a real game. | ui/gui.py | CHECKPOINT 2 today. Review G2's PR if it is open (~15 min). |
| 9 | (~1 h) Add the game-over screen (winner and a restart key), the error message banner, and ignore clicks while the AI is thinking. | Win and error screens appear. Clicks during thinking do nothing. | ui/gui.py | Feature freeze: bug fixes only. Review G2's PR. |
| 10 | (~1.25 h) Write your report section: layout, input handling, screenshots. Take the screenshots and record a 2-minute video of a full game. | GUI section drafted. Screenshots and video saved. | docs/report.md (GUI section), docs/img/ | Own section only. |
| 11 | (~1 h) Rehearse the live GUI demo twice and prepare the backup recording. Check the demo machine resolution. | Demo runs twice without a crash. Backup recording ready. | docs/demo.md (own part) | Agree with G2 who clicks and who talks. |

### G2 Integration

| Day | Task | Done when | Files | Agree with / extras |
|---|---|---|---|---|
| 1 | (45 min meeting) Run the meeting: walk through the contract, set the review ring and branch rules. Then (about 30 min) create the empty skeleton repo: folders, one stub file per owner with the contract signatures, empty test files, .gitignore, README, CONTRACT.md. Do NOT commit the demo. | Contract agreed. Repo live, all six added, python3 -m unittest discover tests runs clean. | README.md, .gitignore, stub files, tests/ (empty files) | Only exception to the meeting-only day: nobody can start Day 2 without the skeleton. Post the run commands in the group chat. |
| 2 | (~1 h) Write the Game class skeleton in game/controller.py: hold the state, is_over() using State.winner(), and AI_MIN_DELAY = 0.8. Test with a fake state. | Game skeleton merged with a passing is_over test. | game/controller.py, tests/test_controller.py | Ask L1 when State is merged. Use a fake winner() until apply exists. |
| 3 | (~1 h) Implement on_human_move for pawn moves: validate against pawn_moves, apply, return (accepted, message). Add the error-code to message table from contract section 7. | A legal pawn move is accepted, an illegal one returns its message. | game/controller.py, tests/test_controller.py | Use L1's pawn_moves stub for now. |
| 4 | (~1 h) Implement on_human_move for walls: validate with wall_error and map each code to its section 7 message. Test the three codes L2 has so far. Add Game.highlights() (the legal pawn destinations for the human, from pawn_moves). | Wall moves are validated with the right messages. highlights() returns cells. | game/controller.py, tests/test_controller.py | check_move, highlights and reset are already in contract section 8. Use L2's wall_error stub if the real one is not merged yet. |
| 5 | (~1.25 h) Implement check_move (read-only) and ai_move(): wait until AI_MIN_DELAY has passed, call best_move, apply, return the move. Never call the AI after the game is over. Test with a fake best_move. | check_move and ai_move tests pass: the delay is respected, no call after a win. | game/controller.py, tests/test_controller.py | Review L1's PR if it is open (~15 min). |
| 6 | (~1.5 h) CHECKPOINT 1: write main_gui.py that builds Game and calls G1's run(game). Try one full loop: human click, render, pause, AI move, render. Log every problem and assign it to its owner. Run a 30-minute sync. | A window opens, a human move is accepted and the AI answers after a visible pause. Issue list assigned. | main_gui.py, game/controller.py | Review L1's PR if it is open (~15 min). |
| 7 | (~1 h) Close checkpoint 1 loop issues. Add Game.reset() for restart (contract section 8). Add the turn-order test: human move accepted, render, pause, AI move, render. | Turn-order test passes. Restart works. | game/controller.py, main_gui.py, tests/test_controller.py | Tell G1 the restart interface. |
| 8 | (~1.5 h) CHECKPOINT 2: play a full game start to finish with every module real. List every bug and assign it. Write one integration test that plays a whole game through the controller. Run a 30-minute sync. Play against the AI and tune AI_MIN_DELAY (contract section 10). Feature freeze starts after this. | A full game is playable. The integration test passes. Bug list assigned. | tests/test_integration.py, game/controller.py | Announce the freeze in the group chat. |
| 9 | (~1 h) Close controller bugs. Run python3 -m unittest discover tests three times and fix any flaky timing test. Review L1's PR. | Suite passes 3 times in a row. | game/controller.py, tests/ | Feature freeze: bug fixes only. |
| 10 | (~1.25 h) Write the architecture, contract and testing sections. Merge all sections into docs/report.md and write the README run instructions. | report.md merged. README has run and test commands. | docs/report.md, README.md | Ask each owner to proofread the merged report on Day 11. |
| 11 | (~1.25 h) Final submission: check the deliverables list from the project guidelines, tag the release, build the zip and run the full test suite once more. Own the demo order and timing. | Release tag, zip and report ready. Checklist fully ticked. | git tag, docs/demo.md, submission zip | Final 20-minute meeting with all six. Nobody pushes after the tag. |

## 9. Prompt templates the team pastes into the assistant

Fill in the brackets, paste the task text from the sheet, and send. Keep the wording; it keeps answers consistent.

**Implement a task**
```
I am [L1 / L2 / L3 / L4 / G1 / G2]. Today is Day [N].
Task (from the sheet): [paste the Tasks cell]
Done when: [paste the Output cell]
Files I may touch: [paste the Files cell]
Follow AI_GUIDE.md section 1 exactly: files, complete code, complete unittest tests, run command, assumptions.
No overview, no alternatives.
```

**Review my code**
```
I am [role]. Review the code below against CONTRACT.md and AI_GUIDE.md.
List problems as file:line - problem - fix, most serious first, then give the corrected code and any missing tests.
[paste code]
```

**Debug**
```
I am [role]. This test fails / this error appears: [paste the traceback or test output].
Give the cause in one sentence, the corrected code, and a test that fails before the fix and passes after it.
[paste code]
```

**Check a contract detail**
```
Quote the exact contract section for: [question]. If it is not written in CONTRACT.md or AI_GUIDE.md, answer
"NOT IN THE SOURCES" and give the smallest safe assumption.
```

## 10. Common mistakes (the assistant must avoid all of these)

1. Swapping `(row, col)` for `(x, y)`. Row 0 is the top. Player 0 starts at the bottom `(8, 4)`.
2. Wall indices outside `0..7`, or reading `('H', r, c)` as sitting *above* row `r`. It is *under* row `r`.
3. Letting BFS or `shortest_path` consider pawns. Only walls and the board edge count.
4. Mutating a `State`, a `dict` inside it, or the `walls` set. `apply` must return a new `State`.
5. Returning different types from the contract: `pawn_moves` returns cells, `legal_moves` and `candidate_moves` return moves.
6. Importing `pygame` or `ui` from `game/`, or `ai` from any `game/` file except `controller.py`. Importing `game.rules` or `game.board` from `ui/`.
7. Calling `ai_move()` from `on_human_move()`, or rendering the human move and the AI reply in the same frame.
8. A global counter for search nodes. Use `SearchStats`.
9. Changing a signature, adding a required argument, or renaming a function without a contract change.
10. Writing placeholders (`pass`, `TODO`, `...`) in delivered code, or answering with a high-level plan instead of code.
11. Running tests from inside `tests/` instead of the project root (gives `No module named 'game'`).
12. A `: type` on a parameter, an `X | None`, or a composite type such as `list[int]` anywhere (return types `-> type` are required and stay).
13. Importing `typing`, `__future__` or `dataclasses`, or any import the file does not use.
14. Using `@dataclass` or any class without an explicit `__init__`.

## 11. Definition of done (every task)

- The code is complete and matches the signatures in contract section 5.
- The tests pass with `python -m unittest discover tests` from the project root.
- Only files owned by the asker were changed.
- Imports follow section 4.
- No `: type` on parameters, no `|` or `Optional`, every function except `__init__` has a `-> type`, and no `typing`, `__future__` or `dataclasses` import in any changed file.
- Anything not in the sources is flagged, not invented.

## 12. Performance budget and open items (contract section 10 and the TODOs)

- An AI move must finish in **under 3 seconds** at the default depth on a normal laptop. L3 confirms this on Day 7, when `time_limit` is done.
- `AI_MIN_DELAY = 0.8` seconds, a constant in `game/controller.py`. G2 tunes it on Day 8 while playing against the AI: long enough to feel natural, short enough not to be annoying.
- `shortest_path` time per call: **no target yet**. L2 and L3 agree one on Day 7 and write it into this guide and the contract.
- The edge-of-board jump rule (section 3.11, rule 5) is **not confirmed yet**.
- Anything marked "not confirmed" here is `NOT IN THE SOURCES`: use the stated reading, flag it in part 6 of the answer, and do not present it as agreed.

## 13. Team workflow, review ring and checkpoints (contract section 11 and the to-do list)

- Folders: `game/` (L1, L2; `controller.py` is G2), `ai/` (L3, L4), `ui/` (G1), `experiments/` (L3 and L4, each in their own function), `tests/` (everyone, one test file per owner), `docs/`. Entry point: `main_gui.py` (G2).
- One branch per feature, named `feature/<name>-<topic>`, merged by pull request. `main` must always run.
- Every pull request includes tests. Run all tests from the project root with `python -m unittest discover tests`. Run scripts from the project root too: `python main_gui.py`.
- **Review ring** (X reviews Y's pull requests): L1 -> L2 -> L3 -> L4 -> G1 -> G2 -> L1. That is: L1 reviews L2's PRs, L2 reviews L3's, L3 reviews L4's, L4 reviews G1's, G1 reviews G2's, and G2 reviews L1's.
- One owner per file (section 7). Nobody edits another person's file; ask in the group chat. Contract or guide changes need approval from the owner and everyone who uses it.
- `docs/report.md`: each owner writes only their own section and G2 merges. No two people edit the same section.

| When | Checkpoint | Who runs it | What must be true |
|---|---|---|---|
| Day 1 (2026-11-11) | Contract meeting | G2 | Contract agreed by all six; empty skeleton repo live (no demo committed); `unittest` runs clean |
| Day 6 (2026-11-16) | CHECKPOINT 1 | G2 | Window opens, a human move is accepted, the AI answers after a pause; issues assigned |
| Day 8 (2026-11-18) | CHECKPOINT 2 | G2 | Full game playable with every module real; **feature freeze starts** |
| Day 9 (2026-11-19) | Bug-fix day | Everyone | Zero open issues; the `unittest` suite passes 3 times in a row |
| Day 10 (2026-11-20) | Report merge | G2 | `docs/report.md` merged; README has run and test commands |
| Day 11 (2026-11-21) | Submission | G2 | Tag, zip, report; nobody pushes after the tag |

Day themes: 1 Meeting day, 2 Foundations, 3 Core pieces, 4 Walls and validation, 5 Engine and search, 6 Rules and wiring, 7 Jumps and tuning, 8 Full game, 9 Bug-fix day, 10 Report, 11 Submission.
