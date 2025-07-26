import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.capture.capture import capture_window

class TestCapture(unittest.TestCase):

    @patch('src.capture.capture.mss')
    def test_capture_window_found(self, mock_mss):
        """
        Test that capture_window correctly calls mss functions when the window is found.
        """
        # Arrange
        mock_sct_instance = MagicMock()
        mock_mss.mss.return_value.__enter__.return_value = mock_sct_instance

        # Mock a window
        # In the original code, the title is checked inside a loop of monitors.
        # We need to replicate that structure for the mock.
        mock_window = MagicMock()
        mock_window.title = "Calculator"
        mock_sct_instance.enum_windows.return_value = [mock_window]
        mock_sct_instance.monitors = [1] # Mock at least one monitor to enter the loop

        # Mock the grab function
        mock_sct_instance.grab.return_value = "screenshot_data"

        # Act
        result = capture_window("Calculator")

        # Assert
        mock_mss.mss.assert_called_once()
        mock_sct_instance.enum_windows.assert_called()
        mock_sct_instance.grab.assert_called_with(mock_window)
        self.assertEqual(result, "screenshot_data")

    @patch('src.capture.capture.mss')
    def test_capture_window_not_found(self, mock_mss):
        """
        Test that capture_window returns None when the window is not found.
        """
        # Arrange
        mock_sct_instance = MagicMock()
        mock_mss.mss.return_value.__enter__.return_value = mock_sct_instance

        # Mock no windows found
        mock_sct_instance.enum_windows.return_value = []
        mock_sct_instance.monitors = [1] # Mock at least one monitor

        # Act
        result = capture_window("NonExistentWindow")

        # Assert
        mock_mss.mss.assert_called_once()
        mock_sct_instance.enum_windows.assert_called()
        mock_sct_instance.grab.assert_not_called()
        self.assertIsNone(result)

if __name__ == '__main__':
    unittest.main()
