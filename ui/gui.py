"""Pygame GUI (owner: G1). Talks only to game.controller.Game. Never applies a move or checks a rule."""
import pygame

CELL = 80
MARGIN = 0
WINDOW_WIDTH = 720
WINDOW_HEIGHT = 720
BACKGROUND = (30, 30, 30)



def cell_to_pixel(r, c) -> tuple:
    """Pixel position of the centre of cell (r, c)."""
    return (MARGIN + c * CELL + CELL // 2, MARGIN + r * CELL + CELL // 2)


def pixel_to_cell(x, y) -> tuple:
    """Cell (r, c) containing pixel (x, y), or None if outside the board."""
    if x < MARGIN or y < MARGIN or x >= WINDOW_WIDTH or y >= WINDOW_HEIGHT:
        return None
    c = (x - MARGIN) // CELL
    r = (y - MARGIN) // CELL
    return (r, c)


def render(state, highlights, message) -> None:
    """Draw the board, pawns, walls, highlights and the status message."""
    raise NotImplementedError("G1: Day 4 to Day 8")


def run(game) -> None:
    """The GUI loop. main_gui.py builds Game() and calls run(game)."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        screen.fill(BACKGROUND)
        pygame.display.flip()
    pygame.quit()
