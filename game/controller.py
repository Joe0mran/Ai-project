"""The only thing the GUI talks to (owner: G2). The one file in game/ allowed to import ai/."""
from game.board import State, apply
from game.rules import pawn_moves, wall_error
from ai.minimax import best_move

AI_MIN_DELAY = 0.8      # seconds
DEFAULT_DEPTH = 2       # L3 sets the final value on Day 9

# Error code -> text shown by the GUI (contract section 7).
ERROR_MESSAGES = {
    "OUT_OF_RANGE": "Walls must be placed inside the board.",
    "OVERLAPS": "That wall overlaps another wall.",
    "CROSSES": "That wall crosses another wall.",
    "NO_WALLS_LEFT": "You have no walls left.",
    "TRAPS_PLAYER_A": "That wall would completely block player A.",
    "TRAPS_PLAYER_B": "That wall would completely block player B.",
}

MOVE_NOT_ALLOWED = "That move isn't allowed."

class Game:
    """Holds the current State and is the only object the GUI talks to (contract section 8)."""

    def __init__(self, state = None):
        """Start from the given state, or from State() if none is given."""
        if state is None:
            state = State()
        self.state = state

    def on_human_move(self, move) -> tuple:
        """Validate and apply the human move only. Returns (True, "") or (False, message). Never starts the AI."""
        if self.is_over():
            return False, MOVE_NOT_ALLOWED
        if isinstance(move, tuple) and move[0] == "move":
            dest = move[1]
            if dest in pawn_moves(self.state):
                self.state = apply(self.state, move)
                return True, ""
            return False, MOVE_NOT_ALLOWED
        if isinstance(move, tuple) and move[0] == "wall":
            code = wall_error(self.state, move[1])
            if code is not None:
                return False, ERROR_MESSAGES.get(code, MOVE_NOT_ALLOWED)
            self.state = apply(self.state, move)
            return True, ""
        return False, MOVE_NOT_ALLOWED

    def highlights(self) -> list:
        """"Return legal pawn destinations for the human player.""" 
        return pawn_moves(self.state)
    
    def ai_move(self) -> tuple:
        """Search and apply the AI move. Takes at least AI_MIN_DELAY seconds. Returns (move, SearchStats)."""
        raise NotImplementedError("G2: Day 5")

    def is_over(self) -> bool:
        """True when State.winner() is 0 or 1."""
        return self.state.winner() is not None

    def check_move(self, move) -> tuple:
        """Read-only: would this move be accepted? Returns (bool, str). Never changes the state."""
        raise NotImplementedError("G2: Day 5")


    def reset(self) -> None:
        """Start a new game."""
        raise NotImplementedError("G2: Day 7")
