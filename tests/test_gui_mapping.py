"""Owner: G1. Tests for the GUI mapping."""
import unittest

import ui.gui
from game.board import N, State
from ui.gui import (
    BACKGROUND,
    CELL,
    HIGHLIGHT_COLOR,
    MARGIN,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    cell_to_pixel,
    human_highlights,
    pixel_to_cell,
    pixel_to_wall,
    render,
    run,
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
    def __init__(self, state, cells, over = False):
        self.state = state
        self._cells = cells
        self._over = over
        self.calls = 0

    def highlights(self) -> list:
        self.calls += 1
        return list(self._cells)

    def is_over(self) -> bool:
        return self._over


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
        surface = ui.gui.pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        real_get_surface = ui.gui.pygame.display.get_surface
        real_flip = ui.gui.pygame.display.flip
        ui.gui.pygame.display.get_surface = lambda: surface
        ui.gui.pygame.display.flip = lambda: None
        try:
            render(State(), [(-1, 0), (9, 9)], "")
        finally:
            ui.gui.pygame.display.get_surface = real_get_surface
            ui.gui.pygame.display.flip = real_flip
        self.assertEqual(surface.get_at(cell_to_pixel(0, 0))[:3], BACKGROUND)
