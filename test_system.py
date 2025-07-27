#!/usr/bin/env python3
"""
測試系統整體功能和修正項目的驗證腳本
"""

import os
import sys
import subprocess
import tempfile

def test_python_environment():
    """測試 Python 環境配置"""
    print("🔍 測試 Python 環境...")
    try:
        import mss
        import numpy as np
        import cv2
        from PIL import Image
        from Xlib import display
        print("✅ 所有必要的依賴包都已安裝")
        return True
    except ImportError as e:
        print(f"❌ 缺少依賴包: {e}")
        return False

def test_display_environment():
    """測試 DISPLAY 環境變數"""
    print("🔍 測試 DISPLAY 環境變數...")
    if 'DISPLAY' not in os.environ:
        print("⚠️  DISPLAY 環境變數未設置，嘗試設置為 :0")
        os.environ['DISPLAY'] = ':0'
    
    try:
        from Xlib import display
        d = display.Display()
        print(f"✅ X11 顯示器連接成功: {os.environ['DISPLAY']}")
        return True
    except Exception as e:
        print(f"❌ X11 顯示器連接失敗: {e}")
        return False

def test_imports():
    """測試模組導入"""
    print("🔍 測試模組導入...")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from src.utils.error_handling import setup_logging, validate_environment
        from src.capture.capture import capture_window, find_window_by_title
        from src.vision.vision import preprocess_image, extract_state
        from src.overlay.overlay import show_overlay
        from src.decision.decision import choose_action
        
        print("✅ 所有模組導入成功")
        return True
    except Exception as e:
        print(f"❌ 模組導入失敗: {e}")
        return False

def test_unit_tests():
    """運行單元測試"""
    print("🔍 運行單元測試...")
    
    venv_python = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.venv', 'bin', 'python')
    if not os.path.exists(venv_python):
        venv_python = sys.executable
    
    env = os.environ.copy()
    env['DISPLAY'] = ':0'
    
    try:
        result = subprocess.run([
            venv_python, '-m', 'pytest', 'tests/', '-v', '--tb=short'
        ], capture_output=True, text=True, env=env, cwd=os.path.dirname(os.path.abspath(__file__)))
        
        if result.returncode == 0:
            print("✅ 所有單元測試通過")
            print(result.stdout)
            return True
        else:
            print("❌ 單元測試失敗")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
    except Exception as e:
        print(f"❌ 無法執行單元測試: {e}")
        return False

def test_error_handling():
    """測試錯誤處理功能"""
    print("🔍 測試錯誤處理功能...")
    try:
        from src.utils.error_handling import setup_logging, validate_environment, handle_errors
        
        # 測試日誌設置
        logger = setup_logging(level="INFO")
        
        # 測試環境驗證
        validate_environment()
        
        # 測試錯誤處理裝飾器
        @handle_errors(fallback_return="測試失敗")
        def test_function():
            raise ValueError("這是一個測試錯誤")
        
        result = test_function()
        if result == "測試失敗":
            print("✅ 錯誤處理機制正常運作")
            return True
        else:
            print("❌ 錯誤處理機制異常")
            return False
    except Exception as e:
        print(f"❌ 錯誤處理測試失敗: {e}")
        return False

def main():
    """主測試函數"""
    print("🚀 開始系統驗證...\n")
    
    tests = [
        test_python_environment,
        test_display_environment,
        test_imports,
        test_error_handling,
        test_unit_tests,
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
            print()
        except Exception as e:
            print(f"❌ 測試過程發生異常: {e}\n")
            results.append(False)
    
    # 總結
    passed = sum(results)
    total = len(results)
    
    print("📊 測試結果總結:")
    print(f"通過: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有測試通過！系統已就緒。")
        return 0
    else:
        print("⚠️  部分測試失敗，需要進一步修正。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
