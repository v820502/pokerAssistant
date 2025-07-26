import argparse
import time
from src.capture.capture import capture_window
from src.vision.vision import preprocess_image, extract_state
from src.overlay.overlay import show_overlay

def main():
    parser = argparse.ArgumentParser(description="Poker Assistant")
    parser.add_argument("--window", type=str, help="Window title to capture")
    args = parser.parse_args()

    if args.window:
        start_time = time.time()

        # 1. Capture
        img = capture_window(args.window)
        if not img:
            print(f"Window '{args.window}' not found.")
            return
        capture_time = time.time()

        # 2. Preprocess and Extract State
        processed_img = preprocess_image(img)
        game_state = extract_state(processed_img)
        vision_time = time.time()

        # 3. Show Overlay
        show_overlay(f"Game State: {game_state}")
        overlay_time = time.time()

        # Print latencies
        print(f"Capture Latency: {capture_time - start_time:.4f}s")
        print(f"Vision Latency: {vision_time - capture_time:.4f}s")
        print(f"Overlay Latency: {overlay_time - vision_time:.4f}s")
        print(f"Total Latency: {overlay_time - start_time:.4f}s")

if __name__ == "__main__":
    main()