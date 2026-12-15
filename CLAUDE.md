# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Two-player Quoridor on a 9x9 board (Python, pygame GUI). The human is player 0 (A, bottom, goal row 0); the AI is player 1 (B, top, goal row 8). The AI is minimax with alpha-beta pruning over a BFS shortest-path heuristic. `docs/CONTRACT.md` is the frozen interface spec between team members (coordinates, wall semantics, move tuples, error codes, `Game` API); read it before changing any signature or data shape. `docs/AI_GUIDE.md` covers ownership rules.

## Commands

Run everything from the project root.

```
python3 main_gui.py                                  # play (needs: pip install pygame)
python3 -m unittest discover tests                   # all tests (what CI runs)
python3 -m unittest tests.test_moves                 # one file
python3 -m unittest tests.test_walls.TestX.test_y    # one test
python3 -m pytest -q tests/test_search.py            # pytest also works
coverage run -m unittest discover tests && coverage report --fail-under=50   # CI coverage gate
```

CI (`.github/workflows/tests.yaml`) uses Python 3.12 and fails under 50% coverage. No linter is configured. A few full-game tests are skipped for performance.

## Architecture

Layering is strict: `game/board.py` imports nothing from the project; `game/` never imports `ai/` except `game/controller.py`, which is the only module the GUI (`ui/gui.py`) may talk to. The GUI never applies moves or checks rules itself.

- **State** (`game/board.py`) is immutable. `apply(state, move)` returns a new `State` and flips `turn`; the search depends on this. A move is `("move", (r, c))` or `("wall", ("H"|"V", r, c))`. Wall `(o, r, c)` is "under row r" (H) or "right of column c" (V), `r, c` in 0..7.
- **Rules** (`game/rules.py`) is shared by two owners: pawn functions (`pawn_moves`, jumps) vs wall functions (`wall_error` returns an error code string or `None`; `legal_moves` combines both). `can_step` in `board.py` is the single edge/wall blocking primitive.
- **Pathfinding** (`game/pathfinding.py`): BFS that ignores pawns. It is cached (`_search`, `_blocked_edges` via `lru_cache`) because search calls it thousands of times, from `wall_error` (anti-trap check) and from `evaluate`. It builds its own blocked-edge set rather than calling `can_step`; tests monkeypatch `pathfinding.can_step`, so keep that import.
- **AI** (`ai/`): `candidate_moves` (pawn moves + walls near both pawns, filtered by `wall_error`) feeds `search_root`/`minimax` in `ai/minimax.py`, which scores leaves with `evaluate` (`ai/heuristic.py`: path-length difference + wall counts, ±1000 on win). `search_root` takes moves/apply/eval as parameters so tests can inject toy states, and its score cache skips states without `.pos`. Root ties keep the first move in generation order.
- **Controller** (`game/controller.py`): `Game` holds the state, validates human moves (`on_human_move` returns `(ok, message)`; error codes map to text in `ERROR_MESSAGES`), and runs the AI via `ai_move` at `DEFAULT_DEPTH` with a minimum `AI_MIN_DELAY`. `Game.reset()` is still unimplemented.
- **GUI** (`ui/gui.py`): pygame; `pixel_to_wall`/`pixel_to_cell` convert clicks; `render(state, highlights, message, hovered_wall)` draws everything and the status bar (shows the winner when the game is over). The main loop currently passes no highlights.

## Ownership workflow

Files are owned per team member (README layout: L1 board/pawn rules, L2 walls/pathfinding, L3 minimax, L4 heuristic/candidates, G1 GUI, G2 controller/entry). Only edit files you own unless asked, and keep changes to shared interfaces consistent with `docs/CONTRACT.md`. Branch per task, small PRs.
