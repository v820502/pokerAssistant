#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

echo "--- Running Unit Tests ---"

echo "
[1/4] Testing: capture module..."
python3 tests/test_capture.py

echo "
[2/4] Testing: overlay module..."
python3 tests/test_overlay.py

echo "
[3/4] Testing: vision module..."
python3 tests/test_vision.py

echo "
[4/4] Testing: decision module..."
python3 tests/test_decision.py

echo "
--- Running Integration Tests ---"

python3 tests/test_integration.py

echo "
---------------------------------"
echo "✅ All tests passed successfully!"
