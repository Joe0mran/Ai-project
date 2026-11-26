"""Owner: G1. Tests for the GUI mapping."""
import unittest

import ui.gui
from game.board import N, State
from ui.gui import (
    BACKGROUND,
    CELL,
    ERROR_BG_COLOR,
    GAME_OVER_BG_COLOR,
    HIGHLIGHT_COLOR,
    MARGIN,
    PAWN_A_COLOR,
    PAWN_B_COLOR,
    THINKING_BG_COLOR,
    WALL_PREVIEW_ILLEGAL_COLOR,
    WALL_PREVIEW_LEGAL_COLOR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    can_accept_input,
    cell_to_pixel,
    click_to_move,
    handle_restart,
    human_highlights,
    pixel_to_cell,
    pixel_to_wall,
    render,
    run,
    wall_preview,
)


class TestGuiWindow(unittest.TestCase):
    def test_module_imports(self) -> None:
        self.assertIsNotNone(ui.gui)

    def test_run_accepts_game(self) -> None:
        params = list(run.__code__.co_varnames[:run.__code__.co_argcount])
        self.assertEqual(params, ["game"])

    def test_render_signature_accepts_hovered_wall(self) -> None:
        params = list(render.__code__.co_varnames[:render.__code__.co_argcount])
        self.assertEqual(params, ["state", "highlights", "message", "hovered_wall"])


class TestCellPixelMapping(unittest.TestCase):
    def test_round_trip_every_cell(self) -> None:
        for r in range(N):
            for c in range(N):
                self.assertEqual(pixel_to_cell(*cell_to_pixel(r, c)), (r, c))

    def test_cell_to_pixel_returns_centre(self) -> None:
        self.assertEqual(cell_to_pixel(0, 0), (40, 40))
        self.assertEqual(cell_to_pixel(4, 4), (360, 360))
        self.assertEqual(cell_to_pixel(8, 8), (680, 680))

    def test_pixel_to_cell_boundaries(self) -> None:
        self.assertEqual(pixel_to_cell(0, 0), (0, 0))
        self.assertEqual(pixel_to_cell(79, 79), (0, 0))
        self.assertEqual(pixel_to_cell(80, 80), (1, 1))
        self.assertEqual(pixel_to_cell(719, 719), (8, 8))

    def test_pixel_to_cell_outside_board_returns_none(self) -> None:
        self.assertIsNone(pixel_to_cell(-1, 40))
        self.assertIsNone(pixel_to_cell(40, -1))
        self.assertIsNone(pixel_to_cell(720, 40))
        self.assertIsNone(pixel_to_cell(40, 720))
        self.assertIsNone(pixel_to_cell(800, 800))

    def test_grid_fills_window(self) -> None:
        self.assertEqual(WINDOW_WIDTH, N * CELL + 2 * MARGIN)
        self.assertEqual(WINDOW_HEIGHT, N * CELL + 2 * MARGIN)
        self.assertEqual(WINDOW_WIDTH, 720)
        self.assertEqual(WINDOW_HEIGHT, 720)


class TestWallPixelMapping(unittest.TestCase):
    def test_pixel_to_wall_horizontal_slots(self) -> None:
        self.assertEqual(pixel_to_wall(100, 80), ("H", 0, 0))
        self.assertEqual(pixel_to_wall(180, 80), ("H", 0, 1))
        self.assertEqual(pixel_to_wall(660, 80), ("H", 0, 7))
        self.assertEqual(pixel_to_wall(100, 640), ("H", 7, 0))
        self.assertEqual(pixel_to_wall(660, 640), ("H", 7, 7))

    def test_pixel_to_wall_vertical_slots(self) -> None:
        self.assertEqual(pixel_to_wall(80, 100), ("V", 0, 0))
        self.assertEqual(pixel_to_wall(80, 180), ("V", 1, 0))
        self.assertEqual(pixel_to_wall(80, 660), ("V", 7, 0))
        self.assertEqual(pixel_to_wall(640, 100), ("V", 0, 7))
        self.assertEqual(pixel_to_wall(640, 660), ("V", 7, 7))

    def test_pixel_to_wall_cell_centre_returns_none(self) -> None:
        self.assertIsNone(pixel_to_wall(40, 40))
        self.assertIsNone(pixel_to_wall(360, 360))
        self.assertIsNone(pixel_to_wall(680, 680))

    def test_pixel_to_wall_outside_window_returns_none(self) -> None:
        self.assertIsNone(pixel_to_wall(-10, 80))
        self.assertIsNone(pixel_to_wall(80, -10))
        self.assertIsNone(pixel_to_wall(720, 80))
        self.assertIsNone(pixel_to_wall(80, 720))

    def test_pixel_to_wall_outer_board_boundaries_return_none(self) -> None:
        self.assertIsNone(pixel_to_wall(100, 0))
        self.assertIsNone(pixel_to_wall(0, 100))
        self.assertIsNone(pixel_to_wall(100, 719))
        self.assertIsNone(pixel_to_wall(719, 100))


class TestMouseMoves(unittest.TestCase):
    def test_cell_click_builds_pawn_move(self) -> None:
        cell = pixel_to_cell(40, 40)
        self.assertEqual(cell, (0, 0))
        self.assertIsNone(pixel_to_wall(40, 40))
        move = ("move", cell)
        self.assertEqual(move, ("move", (0, 0)))

    def test_wall_hover_builds_wall_move(self) -> None:
        wall = pixel_to_wall(100, 80)
        self.assertEqual(wall, ("H", 0, 0))
        move = ("wall", wall)
        self.assertEqual(move, ("wall", ("H", 0, 0)))


class TestRenderHeadless(unittest.TestCase):
    def test_render_runs_safely_without_display_surface(self) -> None:
        state = State()
        render(state, [], "", hovered_wall = ("H", 0, 0))
        render(state, [], "")


class FakeController:
    def __init__(self, state, cells, over = False, check_ok = True):
        self.state = state
        self._cells = cells
        self._over = over
        self._check_ok = check_ok
        self.calls = 0
        self.checked_moves = []
        self.resets = 0

    def highlights(self) -> list:
        self.calls += 1
        return list(self._cells)

    def is_over(self) -> bool:
        return self._over

    def check_move(self, move) -> tuple:
        self.checked_moves.append(move)
        return (self._check_ok, "" if self._check_ok else "That wall overlaps another wall.")

    def reset(self) -> None:
        self.resets += 1
        self.state = State()
        self._over = False


def render_to_surface(state, highlights, message, hovered_wall = None) -> object:
    surface = ui.gui.pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
    real_get_surface = ui.gui.pygame.display.get_surface
    real_flip = ui.gui.pygame.display.flip
    ui.gui.pygame.display.get_surface = lambda: surface
    ui.gui.pygame.display.flip = lambda: None
    try:
        render(state, highlights, message, hovered_wall)
    finally:
        ui.gui.pygame.display.get_surface = real_get_surface
        ui.gui.pygame.display.flip = real_flip
    return surface


class TestHighlights(unittest.TestCase):
    def test_human_highlights_calls_controller_on_human_turn(self) -> None:
        game = FakeController(State(turn = 0), [(7, 4), (8, 3), (8, 5)])
        self.assertEqual(set(human_highlights(game)), {(7, 4), (8, 3), (8, 5)})
        self.assertEqual(game.calls, 1)

    def test_human_highlights_empty_on_ai_turn(self) -> None:
        game = FakeController(State(turn = 1), [(1, 4), (0, 3), (0, 5)])
        self.assertEqual(human_highlights(game), [])
        self.assertEqual(game.calls, 0)

    def test_human_highlights_empty_when_game_is_over(self) -> None:
        game = FakeController(State(turn = 0), [(7, 4)], over = True)
        self.assertEqual(human_highlights(game), [])
        self.assertEqual(game.calls, 0)

    def test_human_highlights_empty_for_plain_state(self) -> None:
        self.assertEqual(human_highlights(State()), [])


class TestRenderHighlights(unittest.TestCase):
    def test_highlight_color_is_light(self) -> None:
        self.assertGreater(sum(HIGHLIGHT_COLOR), sum(BACKGROUND))
        self.assertGreater(sum(HIGHLIGHT_COLOR), 450)

    def test_render_draws_highlights_with_three_arg_signature(self) -> None:
        surface = ui.gui.pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        real_get_surface = ui.gui.pygame.display.get_surface
        real_flip = ui.gui.pygame.display.flip
        ui.gui.pygame.display.get_surface = lambda: surface
        ui.gui.pygame.display.flip = lambda: None
        try:
            state = State()
            render(state, [(7, 4), (8, 3), (8, 5)], "")
        finally:
            ui.gui.pygame.display.get_surface = real_get_surface
            ui.gui.pygame.display.flip = real_flip

        for cell in ((7, 4), (8, 3), (8, 5)):
            self.assertEqual(surface.get_at(cell_to_pixel(*cell))[:3], HIGHLIGHT_COLOR)
        self.assertEqual(surface.get_at(cell_to_pixel(0, 0))[:3], BACKGROUND)
        self.assertEqual(surface.get_at(cell_to_pixel(6, 4))[:3], BACKGROUND)

    def test_render_ignores_out_of_bounds_highlights(self) -> None:
        surface = render_to_surface(State(), [(-1, 0), (9, 9)], "")
        self.assertEqual(surface.get_at(cell_to_pixel(0, 0))[:3], BACKGROUND)


class TestWallPreview(unittest.TestCase):
    def test_wall_preview_uses_check_move_for_legal_wall(self) -> None:
        game = FakeController(State(turn = 0), [], check_ok = True)
        self.assertEqual(wall_preview(game, ("H", 2, 2)), (("H", 2, 2), True))
        self.assertEqual(game.checked_moves, [("wall", ("H", 2, 2))])

    def test_wall_preview_uses_check_move_for_illegal_wall(self) -> None:
        game = FakeController(State(turn = 0), [], check_ok = False)
        self.assertEqual(wall_preview(game, ("H", 2, 2)), (("H", 2, 2), False))
        self.assertEqual(game.checked_moves, [("wall", ("H", 2, 2))])

    def test_wall_preview_none_when_no_wall_or_not_human_turn(self) -> None:
        self.assertIsNone(wall_preview(FakeController(State(turn = 0), []), None))
        self.assertIsNone(wall_preview(FakeController(State(turn = 1), []), ("H", 2, 2)))
        self.assertIsNone(wall_preview(FakeController(State(turn = 0), [], over = True), ("H", 2, 2)))

    def test_render_draws_legal_preview_in_green(self) -> None:
        surface = render_to_surface(State(), [], "", hovered_wall = (("H", 2, 2), True))
        self.assertEqual(surface.get_at((2 * CELL + 20, 3 * CELL))[:3], WALL_PREVIEW_LEGAL_COLOR)

    def test_render_draws_illegal_preview_in_red(self) -> None:
        surface = render_to_surface(State(), [], "", hovered_wall = (("H", 2, 2), False))
        self.assertEqual(surface.get_at((2 * CELL + 20, 3 * CELL))[:3], WALL_PREVIEW_ILLEGAL_COLOR)


class TestThinkingBanner(unittest.TestCase):
    def test_render_draws_thinking_banner_when_ai_moves(self) -> None:
        surface = render_to_surface(State(turn = 1), [], "AI is thinking...")
        self.assertEqual(surface.get_at((4, WINDOW_HEIGHT - 4))[:3], THINKING_BG_COLOR)

    def test_render_draws_default_bar_when_not_thinking(self) -> None:
        surface = render_to_surface(State(turn = 0), [], "")
        self.assertNotEqual(surface.get_at((4, WINDOW_HEIGHT - 4))[:3], THINKING_BG_COLOR)


class TestErrorBanner(unittest.TestCase):
    def test_render_draws_error_banner_for_error_message(self) -> None:
        surface = render_to_surface(State(turn = 0), [], "That wall overlaps another wall.")
        self.assertEqual(surface.get_at((4, WINDOW_HEIGHT - 4))[:3], ERROR_BG_COLOR)

    def test_render_does_not_draw_error_banner_when_empty_or_thinking(self) -> None:
        empty_surface = render_to_surface(State(turn = 0), [], "")
        thinking_surface = render_to_surface(State(turn = 1), [], "AI is thinking...")
        self.assertNotEqual(empty_surface.get_at((4, WINDOW_HEIGHT - 4))[:3], ERROR_BG_COLOR)
        self.assertNotEqual(thinking_surface.get_at((4, WINDOW_HEIGHT - 4))[:3], ERROR_BG_COLOR)


class TestGameOverScreen(unittest.TestCase):
    def test_render_draws_game_over_overlay_for_player_a_win(self) -> None:
        win_state = State(pos = {0: (0, 4), 1: (5, 4)})
        surface = render_to_surface(win_state, [], "")
        box_x = (WINDOW_WIDTH - 420) // 2
        box_y = (WINDOW_HEIGHT - 130) // 2
        self.assertEqual(surface.get_at((box_x, box_y))[:3], PAWN_A_COLOR)
        self.assertEqual(surface.get_at((box_x + 10, box_y + 10))[:3], GAME_OVER_BG_COLOR)

    def test_render_draws_game_over_overlay_for_player_b_win(self) -> None:
        win_state = State(pos = {0: (4, 4), 1: (8, 4)})
        surface = render_to_surface(win_state, [], "")
        box_x = (WINDOW_WIDTH - 420) // 2
        box_y = (WINDOW_HEIGHT - 130) // 2
        self.assertEqual(surface.get_at((box_x, box_y))[:3], PAWN_B_COLOR)
        self.assertEqual(surface.get_at((box_x + 10, box_y + 10))[:3], GAME_OVER_BG_COLOR)

    def test_handle_restart_resets_on_r_key(self) -> None:
        game = FakeController(State(pos = {0: (0, 4), 1: (5, 4)}), [], over = True)
        self.assertTrue(handle_restart(game, ui.gui.pygame.K_r))
        self.assertEqual(game.resets, 1)
        self.assertFalse(game.is_over())

    def test_handle_restart_ignores_other_keys_and_thinking(self) -> None:
        game = FakeController(State(), [])
        self.assertFalse(handle_restart(game, ui.gui.pygame.K_SPACE))
        self.assertFalse(handle_restart(game, ui.gui.pygame.K_r, ai_thinking = True))
        self.assertEqual(game.resets, 0)


class TestInputGuard(unittest.TestCase):
    def test_can_accept_input_true_on_active_human_turn(self) -> None:
        game = FakeController(State(turn = 0), [])
        self.assertTrue(can_accept_input(game, ai_thinking = False))

    def test_can_accept_input_ignores_clicks_while_ai_thinking(self) -> None:
        game = FakeController(State(turn = 0), [])
        self.assertFalse(can_accept_input(game, ai_thinking = True))
        self.assertFalse(can_accept_input(FakeController(State(turn = 1), []), ai_thinking = False))

    def test_can_accept_input_false_when_game_is_over(self) -> None:
        game = FakeController(State(turn = 0), [], over = True)
        self.assertFalse(can_accept_input(game, ai_thinking = False))

    def test_click_to_move_maps_cell_wall_and_outside(self) -> None:
        self.assertEqual(click_to_move((40, 40)), ("move", (0, 0)))
        self.assertEqual(click_to_move((100, 80)), ("wall", ("H", 0, 0)))
        self.assertIsNone(click_to_move((-5, 40)))
