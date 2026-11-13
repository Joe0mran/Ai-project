"""The only thing the GUI talks to (owner: G2). The one file in game/ allowed to import ai/."""
from game.board import State, apply
from game.rules import pawn_moves, wall_error
from ai.minimax import best_move

AI_MIN_DELAY = 0.8      # seconds
DEFAULT_DEPTH = 2       # L3 sets the final value on Day 9

# Error code -> text shown by the GUI (contract section 7). G2 fills this table on Day 3.
MESSAGES = {}


class Game:
    state: State

    def __init__(self, state = None):
        # raise NotImplementedError("G2: Day 2")
        if state is None:
            state = State()
        self.state = state

    def on_human_move(self, move) -> tuple:
        """Validate and apply the human move only. Returns (True, "") or (False, message). Never starts the AI."""
        raise NotImplementedError("G2: Day 3 (pawn), Day 4 (walls)")

    def ai_move(self) -> tuple:
        """Search and apply the AI move. Takes at least AI_MIN_DELAY seconds. Returns (move, SearchStats)."""
        raise NotImplementedError("G2: Day 5")

    def is_over(self) -> bool:
        # raise NotImplementedError("G2: Day 2")
        return self.state.winner() is not None

    def check_move(self, move) -> tuple:
        """Read-only: would this move be accepted? Returns (bool, str). Never changes the state."""
        raise NotImplementedError("G2: Day 5")

    def highlights(self) -> list:
        """Cells the human can move to now (from pawn_moves)."""
        raise NotImplementedError("G2: Day 4")

    def reset(self) -> None:
        """Start a new game."""
        raise NotImplementedError("G2: Day 7")
