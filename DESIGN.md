# Design Document

This document outlines the design of the Offline Poker Assistant.

## W1: MCP+Overlay Demo

### Architecture

The initial architecture consists of three main components:

*   **`capture` module:** Responsible for capturing a screenshot of a specified window.
*   **`overlay` module:** Responsible for displaying a transparent overlay on the screen.
*   **`main.py`:** The main entry point of the application, which orchestrates the `capture` and `overlay` modules.

### `capture` module

This module uses the `mss` library to capture screenshots. The `capture_window` function takes a window title as input and returns a screenshot of that window.

### `overlay` module

This module uses the `tkinter` library to create a transparent, always-on-top window. The `show_overlay` function takes a string as input and displays it in the overlay window.

### `main.py`

This script uses `argparse` to parse command-line arguments. The user must provide the title of the window to be captured using the `--window` flag. The script then calls the `capture_window` function to capture the screen, and if successful, it calls the `show_overlay` function to display a confirmation message.

## W2: VLM Stub and Preprocessing

### `vision` module

This module is responsible for processing the captured image and extracting the game state.

*   **`preprocess_image`:** This function takes a raw image (from the `capture` module) and prepares it for the VLM. The steps are:
    1.  Resize the image to 640x400 pixels.
    2.  Compress the image into JPEG format.
    This standardization is crucial for consistent VLM performance.

*   **`extract_state`:** This function is a placeholder (stub) for the actual VLM call. For W2, it returns a hardcoded, dummy `GameState` JSON object. This allows us to build and test the surrounding pipeline without needing a live VLM model.

## W4: Randomization Strategy

### `decision` module

This module is responsible for making the final decision on what action to take.

*   **`choose_action`:** This function takes a dictionary of actions and their expected values (EVs) as input. It then uses a randomization strategy to choose an action. With a certain probability (defined by the `temperature` parameter), it will choose the second-best action instead of the best one. This is done to make the agent's behavior less predictable.
