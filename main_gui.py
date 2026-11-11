"""Entry point (owner: G2). Builds Game and starts the GUI loop. Run: python main_gui.py"""
from game.controller import Game
from ui.gui import run


def main() -> None:
    run(Game())


if __name__ == "__main__":
    main()
