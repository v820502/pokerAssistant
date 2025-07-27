import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.capture.capture import capture_window

class TestCapture(unittest.TestCase):

    @patch('src.capture.capture.mss')
    @patch('src.capture.capture.find_window_by_title')
    def test_capture_window_found(self, mock_find_window, mock_mss):
        """
        Test that capture_window correctly calls mss functions when the window is found.
        """
        # Arrange
        mock_sct_instance = MagicMock()
        mock_mss.mss.return_value.__enter__.return_value = mock_sct_instance

        # Mock window geometry returned by find_window_by_title
        mock_find_window.return_value = {"left": 0, "top": 0, "width": 100, "height": 100}

        # Mock the grab function
        mock_sct_instance.grab.return_value = "screenshot_data"

        # Act
        result = capture_window("Calculator")

        # Assert
        mock_mss.mss.assert_called_once()
        mock_find_window.assert_called_with("Calculator")
        mock_sct_instance.grab.assert_called_with({"left": 0, "top": 0, "width": 100, "height": 100})
        self.assertEqual(result, "screenshot_data")

    @patch('src.capture.capture.mss')
    @patch('src.capture.capture.find_window_by_title')
    def test_capture_window_not_found(self, mock_find_window, mock_mss):
        """
        Test that capture_window returns fullscreen capture when the window is not found.
        """
        # Arrange
        mock_sct_instance = MagicMock()
        mock_mss.mss.return_value.__enter__.return_value = mock_sct_instance

        # Mock no window found
        mock_find_window.return_value = None
        mock_sct_instance.monitors = [None, {"left": 0, "top": 0, "width": 1920, "height": 1080}]  # Mock monitors list
        mock_sct_instance.grab.return_value = "fullscreen_data"

        # Act
        result = capture_window("NonExistentWindow")

        # Assert
        mock_mss.mss.assert_called_once()
        mock_find_window.assert_called_with("NonExistentWindow")
        mock_sct_instance.grab.assert_called_with(mock_sct_instance.monitors[1])
        self.assertEqual(result, "fullscreen_data")

if __name__ == '__main__':
    unittest.main()
