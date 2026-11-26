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
HIGHLIGHT_COLOR = (160, 210, 255)
PAWN_A_COLOR = (70, 130, 240)
PAWN_B_COLOR = (230, 75, 75)
WALL_COLOR = (210, 140, 40)
WALL_PREVIEW_COLOR = (240, 200, 100)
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


def pixel_to_wall(x, y) -> tuple:
    """Wall slot ('H' | 'V', r, c) near pixel (x, y), or None."""
    if x < MARGIN or y < MARGIN or x >= WINDOW_WIDTH or y >= WINDOW_HEIGHT:
        return None
    c_line = round((x - MARGIN) / CELL)
    r_line = round((y - MARGIN) / CELL)
    dx = abs((x - MARGIN) - c_line * CELL)
    dy = abs((y - MARGIN) - r_line * CELL)
    threshold = 18
    if min(dx, dy) > threshold:
        return None
    if dy < dx and 1 <= r_line <= BOARD_SIZE - 1:
        r = r_line - 1
        c = round((x - MARGIN) / CELL) - 1
        c = max(0, min(7, c))
        return ("H", r, c)
    if dx <= dy and 1 <= c_line <= BOARD_SIZE - 1:
        c = c_line - 1
        r = round((y - MARGIN) / CELL) - 1
        r = max(0, min(7, r))
        return ("V", r, c)
    return None


def human_highlights(game) -> list:
    """Legal pawn destinations from the controller when it is the human's turn."""
    if not hasattr(game, "highlights"):
        return []
    if hasattr(game, "is_over") and game.is_over():
        return []
    state = getattr(game, "state", None)
    if state is not None and getattr(state, "turn", 0) != 0:
        return []
    return list(game.highlights())


def render(state, highlights, message, hovered_wall = None) -> None:
    """Draw the board, pawns, walls, highlights and the status message."""
    screen = pygame.display.get_surface()
    if screen is None:
        return
    screen.fill(BACKGROUND)

    # 1. Legal pawn destination highlights
    for cell in highlights or []:
        r, c = cell
        if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
            highlight_rect = pygame.Rect(
                MARGIN + c * CELL + 4,
                MARGIN + r * CELL + 4,
                CELL - 8,
                CELL - 8,
            )
            pygame.draw.rect(screen, HIGHLIGHT_COLOR, highlight_rect)

    # 2. Grid
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            rect = pygame.Rect(MARGIN + c * CELL, MARGIN + r * CELL, CELL, CELL)
            pygame.draw.rect(screen, GRID_COLOR, rect, 1)

    # 3. Status bar
    winner = state.winner() if hasattr(state, "winner") else None
    if winner is not None:
        status_text = f"Player {'A' if winner == 0 else 'B'} wins!"
    else:
        turn = getattr(state, "turn", 0)
        status_text = message if message else f"Player {'A' if turn == 0 else 'B'} to move"
    status_rect = pygame.Rect(0, WINDOW_HEIGHT - STATUS_BAR_HEIGHT, WINDOW_WIDTH, STATUS_BAR_HEIGHT)
    pygame.draw.rect(screen, STATUS_BG_COLOR, status_rect)
    if not pygame.font.get_init():
        pygame.font.init()
    font = pygame.font.Font(None, 22)
    text_surf = font.render(status_text, True, STATUS_TEXT_COLOR)
    screen.blit(text_surf, (16, WINDOW_HEIGHT - STATUS_BAR_HEIGHT + (STATUS_BAR_HEIGHT - text_surf.get_height()) // 2))

    # 4. Walls
    walls_to_draw = []
    if hasattr(state, "walls"):
        walls_to_draw = list(state.walls)
    elif isinstance(state, dict) and "walls" in state:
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

    # 5. Hovered wall preview
    if hovered_wall is not None:
        ori, r, c = hovered_wall
        if ori == "H":
            preview_rect = pygame.Rect(
                MARGIN + c * CELL,
                MARGIN + (r + 1) * CELL - WALL_THICKNESS // 2,
                2 * CELL,
                WALL_THICKNESS,
            )
        else:
            preview_rect = pygame.Rect(
                MARGIN + (c + 1) * CELL - WALL_THICKNESS // 2,
                MARGIN + r * CELL,
                WALL_THICKNESS,
                2 * CELL,
            )
        pygame.draw.rect(screen, WALL_PREVIEW_COLOR, preview_rect)

    # 6. Pawns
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
    pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")
    clock = pygame.time.Clock()
    running = True
    message = ""

    while running:
        mx, my = pygame.mouse.get_pos()
        hovered_wall = pixel_to_wall(mx, my)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if hasattr(game, "is_over") and game.is_over():
                    continue
                ex, ey = event.pos
                wall = pixel_to_wall(ex, ey)
                move = None
                if wall is not None:
                    move = ("wall", wall)
                else:
                    cell = pixel_to_cell(ex, ey)
                    if cell is not None:
                        move = ("move", cell)
                if move is not None and hasattr(game, "on_human_move"):
                    accepted, message = game.on_human_move(move)
                    render(game.state, human_highlights(game), message, hovered_wall)
                    if accepted and not game.is_over():
                        render(game.state, [], "AI is thinking...", hovered_wall)
                        pygame.event.pump()
                        game.ai_move()
                        pygame.event.clear()
                        message = ""
                        render(game.state, human_highlights(game), message, hovered_wall)

        state = getattr(game, "state", game)
        render(state, human_highlights(game), message, hovered_wall = hovered_wall)
        clock.tick(30)
    pygame.quit()
