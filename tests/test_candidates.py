
"""Owner: L4. Tests for candidate move helpers."""

import unittest

from ai.candidates import walls_near


class TestWallsNear(unittest.TestCase):

    def test_count_at_top_edge(self) -> None:
        """The top-edge cell has 30 nearby wall slots at radius two."""
        self.assertEqual(len(walls_near((0, 4))), 30)

    def test_count_at_top_left_corner(self) -> None:
        """The top-left corner has 18 nearby wall slots at radius two."""
        self.assertEqual(len(walls_near((0, 0))), 18)

    def test_count_in_middle(self) -> None:
        """A middle cell has 50 nearby wall slots at radius two."""
        self.assertEqual(len(walls_near((4, 4))), 50)

    def test_radius_zero_returns_two_slots_at_matching_coordinates(self) -> None:
        """A zero radius returns the H and V slots at the cell coordinates."""
        expected = {("H", 4, 4), ("V", 4, 4)}
        self.assertEqual(set(walls_near((4, 4), radius = 0)), expected)

    def test_negative_radius_returns_no_slots(self) -> None:
        """A negative radius returns an empty list."""
        self.assertEqual(walls_near((4, 4), radius = -1), [])

    def test_slots_have_valid_orientations_and_coordinates(self) -> None:
        """Every returned wall slot has valid orientation and board indices."""
        slots = walls_near((0, 0))

        self.assertEqual(len(slots), len(set(slots)))

        for orientation, row, col in slots:
            self.assertIn(orientation, ("H", "V"))
            self.assertIn(row, range(8))
            self.assertIn(col, range(8))


if __name__ == "__main__":
    unittest.main()
