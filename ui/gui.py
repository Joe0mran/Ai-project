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
WALL_PREVIEW_LEGAL_COLOR = (80, 200, 120)
WALL_PREVIEW_ILLEGAL_COLOR = (220, 70, 70)
STATUS_BG_COLOR = (20, 20, 20)
THINKING_BG_COLOR = (45, 75, 130)
ERROR_BG_COLOR = (150, 40, 40)
GAME_OVER_BG_COLOR = (25, 25, 35)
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


def wall_preview(game, wall) -> tuple:
    """Return (wall, is_legal) via game.check_move, or None when no preview should show."""
    if wall is None:
        return None
    if hasattr(game, "is_over") and game.is_over():
        return None
    state = getattr(game, "state", None)
    if state is not None and getattr(state, "turn", 0) != 0:
        return None
    if hasattr(game, "check_move"):
        accepted, _ = game.check_move(("wall", wall))
        return (wall, accepted)
    return (wall, True)


def can_accept_input(game, ai_thinking = False) -> bool:
    """True only when the game is active, it is the human's turn, and the AI is not thinking."""
    if ai_thinking:
        return False
    if hasattr(game, "is_over") and game.is_over():
        return False
    state = getattr(game, "state", None)
    if state is not None and getattr(state, "turn", 0) != 0:
        return False
    return True


def click_to_move(pos) -> tuple:
    """Translate click pixel (x, y) into a move tuple, or None if outside the board."""
    ex, ey = pos
    wall = pixel_to_wall(ex, ey)
    if wall is not None:
        return ("wall", wall)
    cell = pixel_to_cell(ex, ey)
    if cell is not None:
        return ("move", cell)
    return None


def handle_restart(game, key, ai_thinking = False) -> bool:
    """Reset the game when R is pressed and the AI is not thinking."""
    if ai_thinking or key != pygame.K_r or not hasattr(game, "reset"):
        return False
    game.reset()
    return True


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

    # 3. Status bar, error banner, and 'AI is thinking...' banner
    winner = state.winner() if hasattr(state, "winner") else None
    is_thinking = winner is None and message == "AI is thinking..."
    is_error = winner is None and bool(message) and not is_thinking
    if winner is not None:
        status_text = f"Player {'A' if winner == 0 else 'B'} wins! Press R to restart"
    else:
        turn = getattr(state, "turn", 0)
        status_text = message if message else f"Player {'A' if turn == 0 else 'B'} to move"
    status_rect = pygame.Rect(0, WINDOW_HEIGHT - STATUS_BAR_HEIGHT, WINDOW_WIDTH, STATUS_BAR_HEIGHT)
    if is_thinking:
        bar_color = THINKING_BG_COLOR
    elif is_error:
        bar_color = ERROR_BG_COLOR
    else:
        bar_color = STATUS_BG_COLOR
    pygame.draw.rect(screen, bar_color, status_rect)
    if not pygame.font.get_init():
        pygame.font.init()
    font = pygame.font.Font(None, 22)
    text_surf = font.render(status_text, True, STATUS_TEXT_COLOR)
    text_x = (WINDOW_WIDTH - text_surf.get_width()) // 2 if (is_thinking or is_error) else 16
    text_y = WINDOW_HEIGHT - STATUS_BAR_HEIGHT + (STATUS_BAR_HEIGHT - text_surf.get_height()) // 2
    screen.blit(text_surf, (text_x, text_y))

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

    # 5. Hovered wall preview (green when legal, red when illegal)
    if hovered_wall is not None:
        if len(hovered_wall) == 2:
            wall, is_legal = hovered_wall
            preview_color = WALL_PREVIEW_LEGAL_COLOR if is_legal else WALL_PREVIEW_ILLEGAL_COLOR
        else:
            wall = hovered_wall
            preview_color = WALL_PREVIEW_LEGAL_COLOR
        ori, r, c = wall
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
        pygame.draw.rect(screen, preview_color, preview_rect)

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

    # 7. Game-over screen (winner and restart key)
    if winner is not None:
        box_w = 420
        box_h = 130
        box_x = (WINDOW_WIDTH - box_w) // 2
        box_y = (WINDOW_HEIGHT - box_h) // 2
        overlay_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(screen, GAME_OVER_BG_COLOR, overlay_rect)
        border_color = PAWN_A_COLOR if winner == 0 else PAWN_B_COLOR
        pygame.draw.rect(screen, border_color, overlay_rect, 3)

        title_font = pygame.font.Font(None, 40)
        title_surf = title_font.render(f"Player {'A' if winner == 0 else 'B'} wins!", True, STATUS_TEXT_COLOR)
        screen.blit(title_surf, ((WINDOW_WIDTH - title_surf.get_width()) // 2, box_y + 28))

        hint_font = pygame.font.Font(None, 26)
        hint_surf = hint_font.render("Press R to restart", True, STATUS_TEXT_COLOR)
        screen.blit(hint_surf, ((WINDOW_WIDTH - hint_surf.get_width()) // 2, box_y + 80))

    pygame.display.flip()


def run(game) -> None:
    """The GUI loop. main_gui.py builds Game() and calls run(game)."""
    pygame.init()
    pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")
    clock = pygame.time.Clock()
    running = True
    ai_thinking = False
    message = ""

    while running:
        mx, my = pygame.mouse.get_pos()
        hovered_wall = pixel_to_wall(mx, my)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if handle_restart(game, event.key, ai_thinking):
                    message = ""
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not can_accept_input(game, ai_thinking):
                    continue
                move = click_to_move(event.pos)
                if move is not None and hasattr(game, "on_human_move"):
                    accepted, message = game.on_human_move(move)
                    render(game.state, human_highlights(game), message, wall_preview(game, hovered_wall))
                    pygame.event.pump()
                    if accepted and not game.is_over():
                        ai_thinking = True
                        render(game.state, [], "AI is thinking...", None)
                        pygame.event.pump()
                        game.ai_move()
                        pygame.event.clear(pygame.MOUSEBUTTONDOWN)
                        ai_thinking = False
                        message = ""
                        mx, my = pygame.mouse.get_pos()
                        hovered_wall = pixel_to_wall(mx, my)
                        render(game.state, human_highlights(game), message, wall_preview(game, hovered_wall))

        state = getattr(game, "state", game)
        render(state, human_highlights(game), message, hovered_wall = wall_preview(game, hovered_wall))
        clock.tick(30)
    pygame.quit()
