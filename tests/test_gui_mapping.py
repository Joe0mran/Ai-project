"""Owner: G1. Tests for the GUI mapping."""
import unittest

import ui.gui
from game.board import N, State
from ui.gui import CELL, MARGIN, WINDOW_HEIGHT, WINDOW_WIDTH, cell_to_pixel, pixel_to_cell, pixel_to_wall, render, run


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
