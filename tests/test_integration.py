import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# We need to import main, so we wrap the execution in a check
# to prevent it from running automatically when imported.
import src.main as main

class TestIntegration(unittest.TestCase):

    @patch('src.main.capture_window')
    @patch('src.main.preprocess_image')
    @patch('src.main.extract_state')
    @patch('src.main.show_overlay')
    @patch('sys.argv', ['src/main.py', '--window', 'Calculator'])
    def test_main_pipeline_flow(self, mock_show_overlay, mock_extract_state, mock_preprocess_image, mock_capture_window):
        """
        Test the main application pipeline flow from capture to overlay.
        """
        # Arrange: Mock the return values of each step in the pipeline
        dummy_pil_image = MagicMock()
        mock_capture_window.return_value = dummy_pil_image

        dummy_processed_bytes = b'processed_image'
        mock_preprocess_image.return_value = dummy_processed_bytes

        dummy_game_state = {"pot": 100}
        mock_extract_state.return_value = dummy_game_state

        # Act
        main.main()

        # Assert: Verify that each function was called in order with the correct arguments
        mock_capture_window.assert_called_once_with("Calculator")
        mock_preprocess_image.assert_called_once_with(dummy_pil_image)
        mock_extract_state.assert_called_once_with(dummy_processed_bytes)
        mock_show_overlay.assert_called_once_with(f"Game State: {dummy_game_state}")

if __name__ == '__main__':
    unittest.main()
