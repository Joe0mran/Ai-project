"""Pygame GUI (owner: G1). Talks only to game.controller.Game. Never applies a move or checks a rule."""
import pygame

WINDOW_WIDTH = 720
WINDOW_HEIGHT = 720
BACKGROUND = (30, 30, 30)


def cell_to_pixel(r, c) -> tuple:
    raise NotImplementedError("G1: Day 3")


def pixel_to_cell(x, y):
    raise NotImplementedError("G1: Day 3")


def render(state, highlights, message) -> None:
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
