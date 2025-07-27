import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.overlay.overlay import show_overlay

class TestOverlay(unittest.TestCase):

    @patch('src.overlay.overlay.tk')
    def test_show_overlay(self, mock_tk):
        """
        Test that show_overlay correctly configures the Tkinter window.
        """
        # Arrange
        mock_root = MagicMock()
        mock_tk.Tk.return_value = mock_root
        mock_label = MagicMock()
        mock_tk.Label.return_value = mock_label

        # Act
        show_overlay("Test Text")

        # Assert
        mock_tk.Tk.assert_called_once()
        mock_root.title.assert_called_with("Overlay")
        mock_root.geometry.assert_called_with("300x100+100+100")
        mock_root.attributes.assert_any_call("-alpha", 0.7)
        mock_root.attributes.assert_any_call("-topmost", True)
        mock_tk.Label.assert_called_with(mock_root, text="Test Text", font=("Arial", 14), wraplength=280)
        mock_label.pack.assert_called_with(pady=20, padx=10)
        mock_root.after.assert_called_with(3000, mock_root.destroy)
        mock_root.mainloop.assert_called_once()

if __name__ == '__main__':
    unittest.main()
