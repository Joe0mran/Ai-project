"""Pygame GUI (owner: G1). Talks only to game.controller.Game. Never applies a move or checks a rule."""
from game.controller import Game


def cell_to_pixel(r: int, c: int) -> tuple:
    raise NotImplementedError("G1: Day 3")


def pixel_to_cell(x: int, y: int):
    raise NotImplementedError("G1: Day 3")


def render(state, highlights: list, message: str) -> None:
    raise NotImplementedError("G1: Day 4 to Day 8")


def run(game: Game) -> None:
    """The GUI loop. main_gui.py builds Game() and calls run(game)."""
    raise NotImplementedError("G1: Day 2 (window), Day 6 (mouse)")
