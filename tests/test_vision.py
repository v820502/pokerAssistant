import unittest
from unittest.mock import patch
import sys
import os
from PIL import Image
import numpy as np
import cv2

# Add src to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.vision.vision import preprocess_image, extract_state

class TestVision(unittest.TestCase):

    def test_preprocess_image(self):
        """
        Test that the image preprocessing function correctly resizes and compresses the image.
        """
        # Arrange: Create a dummy image
        dummy_pil_image = Image.new('RGB', (1024, 768), color = 'red')

        # Act
        processed_image_bytes = preprocess_image(dummy_pil_image)

        # Assert
        # 1. Check that the output is bytes
        self.assertIsInstance(processed_image_bytes, bytes)

        # 2. Decode the bytes and check the dimensions
        nparr = np.frombuffer(processed_image_bytes, np.uint8)
        img_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        height, width, _ = img_np.shape
        self.assertEqual(height, 400)
        self.assertEqual(width, 640)

    def test_extract_state(self):
        """
        Test that the extract_state function returns a valid game state JSON.
        (This is a placeholder test for W2)
        """
        # Arrange: Create some dummy image bytes
        dummy_image_bytes = b'dummy_image_data'

        # Act
        game_state = extract_state(dummy_image_bytes)

        # Assert
        self.assertIn("players", game_state)
        self.assertIn("community_cards", game_state)
        self.assertIn("pot", game_state)
        self.assertIsInstance(game_state["players"], list)
        self.assertIsInstance(game_state["community_cards"], list)
        self.assertIsInstance(game_state["pot"], int)

if __name__ == '__main__':
    unittest.main()
