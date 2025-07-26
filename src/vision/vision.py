from PIL import Image
import cv2
import numpy as np

def preprocess_image(image):
    """
    Preprocesses the image for the VLM.
    - Converts to numpy array for OpenCV
    - Resizes to 640x400
    - Compresses to JPG
    """
    # Convert to numpy array
    img_np = np.array(image)

    # Resize the image
    resized_img = cv2.resize(img_np, (640, 400))

    # Encode to JPG
    _, jpeg_img = cv2.imencode('.jpg', resized_img)

    return jpeg_img.tobytes()

def extract_state(image_bytes):
    """
    (Placeholder) Extracts the game state from the image using a VLM.
    In a real implementation, this would involve a call to a VLM API.
    For now, it returns a dummy GameState JSON.
    """
    # In a real implementation, you would call the VLM here.
    # For W2, we will just return a dummy JSON object.
    game_state = {
        "players": [
            {"name": "Player 1", "hand": ["AS", "KD"], "stack": 100},
            {"name": "Player 2", "hand": ["7H", "8H"], "stack": 150}
        ],
        "community_cards": ["2C", "3C", "4C"],
        "pot": 50
    }
    return game_state
