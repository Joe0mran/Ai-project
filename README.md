# Ai project: Intelligent Quoridor Player

Two-player Quoridor on a 9x9 board. The human plays A, the AI plays B. The AI uses minimax with alpha-beta pruning,
a depth limit, and a BFS shortest-path heuristic. Python, with pygame for the GUI.

Read first: `docs/CONTRACT.md` (the interfaces everyone follows) and `docs/AI_GUIDE.md` (how to ask the AI assistant).

## Run (always from the project root)

```
python main_gui.py                      # play against the AI (needs: pip install pygame)
python -m unittest discover tests       # run all tests
python -m unittest tests.test_moves     # run one test file
```

## Layout

```
main_gui.py      entry point (G2)
game/            board.py, rules.py, pathfinding.py (L1, L2), controller.py (G2)
ai/              candidates.py, heuristic.py (L4), minimax.py (L3)
ui/              gui.py (G1)
experiments/     run_matches.py (L3, L4, each in their own functions)
tests/           one test file per owner
docs/            CONTRACT.md, AI_GUIDE.md, heuristic.md, experiments.md, report.md, demo.md, img/
```

## Team workflow

- Branch per task (`l1/day-02-state`), small pull requests, pull before you start.
- Review ring: L1 reviews L2's PRs, L2 reviews L3's, L3 reviews L4's, L4 reviews G1's, G1 reviews G2's, G2 reviews L1's.
- Only edit files you own (see `docs/AI_GUIDE.md` section 7). `game/rules.py` is shared: L1 edits the pawn functions, L2 edits the wall functions.
