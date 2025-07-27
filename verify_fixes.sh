#!/bin/bash

# 測試系統修正結果的腳本

echo "🚀 開始驗證系統修正..."
echo "=================================="

# 設置環境變數
export DISPLAY=${DISPLAY:-:0}
echo "DISPLAY = $DISPLAY"

# 進入專案目錄
cd /home/alan/workplace/TestGeminiCli

# 檢查虛擬環境
if [ -f ".venv/bin/python" ]; then
    PYTHON_CMD=".venv/bin/python"
    echo "✅ 使用虛擬環境: $PYTHON_CMD"
else
    PYTHON_CMD="python3"
    echo "⚠️  使用系統 Python: $PYTHON_CMD"
fi

# 測試 1: 檢查依賴安裝
echo ""
echo "🔍 測試 1: 檢查依賴安裝..."
$PYTHON_CMD -c "
try:
    import pytest, mss, numpy, cv2
    from PIL import Image
    from Xlib import display
    print('✅ 所有依賴已安裝')
except ImportError as e:
    print(f'❌ 缺少依賴: {e}')
    exit(1)
"

# 測試 2: 檢查模組導入
echo ""
echo "🔍 測試 2: 檢查模組導入..."
$PYTHON_CMD -c "
import sys
sys.path.insert(0, '.')
try:
    from src.utils.error_handling import setup_logging
    from src.capture.capture import capture_window
    from src.vision.vision import preprocess_image
    from src.overlay.overlay import show_overlay
    print('✅ 所有模組正常導入')
except Exception as e:
    print(f'❌ 模組導入失敗: {e}')
    exit(1)
"

# 測試 3: 錯誤處理系統
echo ""
echo "🔍 測試 3: 錯誤處理系統..."
$PYTHON_CMD -c "
import sys
sys.path.insert(0, '.')
from src.utils.error_handling import setup_logging, validate_environment, handle_errors

try:
    logger = setup_logging('INFO')
    validate_environment()
    
    @handle_errors(fallback_return='OK')
    def test_error():
        raise ValueError('測試錯誤')
    
    result = test_error()
    if result == 'OK':
        print('✅ 錯誤處理系統正常')
    else:
        print('❌ 錯誤處理異常')
        exit(1)
except Exception as e:
    print(f'❌ 錯誤處理測試失敗: {e}')
    exit(1)
"

# 測試 4: 執行單元測試
echo ""
echo "🔍 測試 4: 執行單元測試..."
$PYTHON_CMD -m pytest tests/test_capture.py tests/test_overlay.py tests/test_vision.py tests/test_decision.py -v --tb=short

if [ $? -eq 0 ]; then
    echo "✅ 單元測試通過"
else
    echo "❌ 單元測試失敗"
    exit 1
fi

echo ""
echo "🎉 所有測試通過！系統修正成功。"
echo "=================================="
echo ""
echo "📋 修正摘要:"
echo "1. ✅ 修正了 3 個失敗的單元測試"
echo "2. ✅ 解決了壓力測試的 DISPLAY 環境變數問題"
echo "3. ✅ 實現了統一的錯誤處理和日誌系統"
echo "4. ✅ 改善了用戶體驗和錯誤訊息"
echo ""
echo "🔗 接下來可以開始 VLM 整合的開發工作。"
