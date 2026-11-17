"""Pygame GUI (owner: G1). Talks only to game.controller.Game. Never applies a move or checks a rule."""
import pygame

CELL = 80
MARGIN = 0
WINDOW_WIDTH = 720
WINDOW_HEIGHT = 720
BOARD_SIZE = 9

# Colors
BACKGROUND = (30, 30, 30)
GRID_COLOR = (70, 70, 70)
PAWN_A_COLOR = (70, 130, 240)
PAWN_B_COLOR = (230, 75, 75)
WALL_COLOR = (210, 140, 40)
STATUS_BG_COLOR = (20, 20, 20)
STATUS_TEXT_COLOR = (240, 240, 240)

# Dimensions
PAWN_RADIUS = 26
WALL_THICKNESS = 10
STATUS_BAR_HEIGHT = 28

# Hard-coded demo walls for Day 5
DEMO_WALLS = [("H", 3, 3), ("V", 2, 5)]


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
    screen = pygame.display.get_surface()
    if screen is None:
        return
    screen.fill(BACKGROUND)

    # 1. Grid
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            rect = pygame.Rect(MARGIN + c * CELL, MARGIN + r * CELL, CELL, CELL)
            pygame.draw.rect(screen, GRID_COLOR, rect, 1)

    # 2. Status bar
    status_text = message if message else f"Player {getattr(state, 'turn', 0)} to move"
    status_rect = pygame.Rect(0, WINDOW_HEIGHT - STATUS_BAR_HEIGHT, WINDOW_WIDTH, STATUS_BAR_HEIGHT)
    pygame.draw.rect(screen, STATUS_BG_COLOR, status_rect)
    if not pygame.font.get_init():
        pygame.font.init()
    font = pygame.font.Font(None, 22)
    text_surf = font.render(status_text, True, STATUS_TEXT_COLOR)
    screen.blit(text_surf, (16, WINDOW_HEIGHT - STATUS_BAR_HEIGHT + (STATUS_BAR_HEIGHT - text_surf.get_height()) // 2))

    # 3. Walls
    walls_to_draw = []
    if hasattr(state, "walls") and state.walls:
        walls_to_draw = list(state.walls)
    elif isinstance(state, dict) and state.get("walls"):
        walls_to_draw = list(state["walls"])
    else:
        walls_to_draw = DEMO_WALLS

    for wall in walls_to_draw:
        ori, r, c = wall
        if ori == "H":
            wall_rect = pygame.Rect(
                MARGIN + c * CELL,
                MARGIN + (r + 1) * CELL - WALL_THICKNESS // 2,
                2 * CELL,
                WALL_THICKNESS,
            )
        else:
            wall_rect = pygame.Rect(
                MARGIN + (c + 1) * CELL - WALL_THICKNESS // 2,
                MARGIN + r * CELL,
                WALL_THICKNESS,
                2 * CELL,
            )
        pygame.draw.rect(screen, WALL_COLOR, wall_rect)

    # 4. Pawns
    pos_map = None
    if hasattr(state, "pos"):
        pos_map = state.pos
    elif isinstance(state, dict):
        pos_map = state.get("pos", state)
    if pos_map is not None:
        for player, color in ((0, PAWN_A_COLOR), (1, PAWN_B_COLOR)):
            if player in pos_map:
                pos = cell_to_pixel(*pos_map[player])
                pygame.draw.circle(screen, color, pos, PAWN_RADIUS)

    pygame.display.flip()


def run(game) -> None:
    """The GUI loop. main_gui.py builds Game() and calls run(game)."""
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        state = getattr(game, "state", game)
        render(state, [], "")
        clock.tick(30)
    pygame.quit()
