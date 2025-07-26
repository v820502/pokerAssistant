import unittest
from unittest.mock import patch
import sys
import os

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.decision.decision import choose_action

class TestDecision(unittest.TestCase):

    def test_choose_action_best(self):
        """
        Test that choose_action returns the best action when random number is high.
        """
        ev_dict = {'call': 0.8, 'fold': 0.1, 'raise': 0.7}
        with patch('random.random', return_value=0.5):
            action = choose_action(ev_dict, temperature=0.1)
            self.assertEqual(action, 'call')

    def test_choose_action_second_best(self):
        """
        Test that choose_action returns the second best action when random number is low.
        """
        ev_dict = {'call': 0.8, 'fold': 0.1, 'raise': 0.7}
        with patch('random.random', return_value=0.05):
            action = choose_action(ev_dict, temperature=0.1)
            self.assertEqual(action, 'raise')

if __name__ == '__main__':
    unittest.main()
