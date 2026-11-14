"""Owner: G1. Tests for the GUI window and mapping helpers."""
import inspect
import unittest

import ui.gui
from ui.gui import run


class TestGuiWindow(unittest.TestCase):
    def test_module_imports(self):
        self.assertIsNotNone(ui.gui)

    def test_run_accepts_game(self):
        params = list(inspect.signature(run).parameters)
        self.assertEqual(params, ["game"])
