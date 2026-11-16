"""Owner: G1. Tests for the GUI mapping."""
import inspect
import unittest

import ui.gui
from game.board import N
from ui.gui import CELL, MARGIN, WINDOW_HEIGHT, WINDOW_WIDTH, cell_to_pixel, pixel_to_cell, run


class TestGuiWindow(unittest.TestCase):
    def test_module_imports(self) -> None:
        self.assertIsNotNone(ui.gui)

    def test_run_accepts_game(self) -> None:
        params = list(inspect.signature(run).parameters)
        self.assertEqual(params, ["game"])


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
