"""Owner: G2. Tests for Game: validation, messages, ai_move delay, turn order."""
""" Run using: python -m unittest tests/test\_controller.py """
import unittest
from game.controller import Game, AI_MIN_DELAY

class FakeState:
    def __init__(self, winner_val = None): 
        self.winner_val = winner_val 

    def winner(self): 
        return self.winner_val

class TestGameController(unittest.TestCase):
    def test_ai_min_delay_constant(self):
        self.assertEqual(AI_MIN_DELAY, 0.8)

    def test_is_over_returns_false_when_no_winner(self):
        fake_instance = FakeState(winner_val = None)
        game = Game(state = fake_instance)
        self.assertFalse(game.is_over())

    def test_is_over_returns_true_when_player_wins(self):
        fake_instance_p0 = FakeState(winner_val = 0)
        game_p0 = Game(state = fake_instance_p0)
        self.assertTrue(game_p0.is_over())

        fake_instance_p1 = FakeState(winner_val = 1)
        game_p1 = Game(state = fake_instance_p1)
        self.assertTrue(game_p1.is_over())

if __name__ == '__main__':
    unittest.main()
    
