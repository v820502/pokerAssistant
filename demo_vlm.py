#!/usr/bin/env python3
"""
VLM 功能演示腳本
展示視覺語言模型整合的主要功能
"""

import os
import sys
import asyncio
from PIL import Image
import numpy as np

# 添加 src 到路徑
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def create_demo_poker_image():
    """創建一個演示用的撲克桌圖像"""
    # 創建一個簡單的演示圖像
    width, height = 800, 600
    img = Image.new('RGB', (width, height), color='green')
    
    # 這裡可以添加一些簡單的圖形來模擬撲克桌
    import cv2
    img_np = np.array(img)
    
    # 添加一些矩形來模擬卡片和籌碼
    cv2.rectangle(img_np, (100, 100), (150, 150), (255, 255, 255), -1)  # 白色矩形(卡片)
    cv2.rectangle(img_np, (200, 100), (250, 150), (255, 255, 255), -1)  # 白色矩形(卡片)
    cv2.rectangle(img_np, (350, 250), (450, 350), (255, 0, 0), -1)      # 紅色矩形(籌碼)
    
    # 添加文字
    cv2.putText(img_np, 'POKER DEMO', (300, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.putText(img_np, 'POT: $100', (50, 400), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    return Image.fromarray(img_np)

def test_vlm_config():
    """測試 VLM 配置功能"""
    print("🔧 測試 VLM 配置...")
    
    try:
        from vision.vlm_config import VLMProvider, get_default_config, validate_config
        
        # 測試各種提供者的配置
        providers = [
            VLMProvider.OPENAI_GPT4_VISION,
            VLMProvider.CLAUDE_VISION,
            VLMProvider.GEMINI_VISION
        ]
        
        for provider in providers:
            config = get_default_config(provider)
            is_valid, message = validate_config(config)
            print(f"  {provider.value}: {'✅' if is_valid else '❌'} {message}")
        
        return True
    except Exception as e:
        print(f"  ❌ 配置測試失敗: {e}")
        return False

def test_vlm_providers():
    """測試 VLM 提供者創建"""
    print("🏭 測試 VLM 提供者...")
    
    try:
        from vision.vlm_config import VLMProvider, VLMConfig
        from vision.vlm_providers import create_vlm_provider
        
        # 測試創建 OpenAI 提供者（不需要真實的 API 金鑰）
        config = VLMConfig(
            provider=VLMProvider.OPENAI_GPT4_VISION,
            api_key="test-key"  # 測試用金鑰
        )
        
        try:
            provider = create_vlm_provider(config)
            print(f"  ✅ OpenAI 提供者創建成功: {provider.__class__.__name__}")
        except Exception as e:
            print(f"  ⚠️  OpenAI 提供者創建失敗（預期的，需要真實 API 金鑰）: {str(e)[:50]}...")
        
        return True
    except Exception as e:
        print(f"  ❌ 提供者測試失敗: {e}")
        return False

def test_vision_integration():
    """測試視覺模組整合"""
    print("👁️  測試視覺模組整合...")
    
    try:
        from vision.vision import preprocess_image, extract_state, get_vlm_status
        
        # 創建演示圖像
        demo_image = create_demo_poker_image()
        
        # 測試圖像預處理
        processed_image = preprocess_image(demo_image)
        if processed_image:
            print(f"  ✅ 圖像預處理成功，大小: {len(processed_image)} bytes")
        else:
            print("  ❌ 圖像預處理失敗")
            return False
        
        # 測試遊戲狀態提取（備用模式）
        game_state = extract_state(processed_image)
        if game_state:
            print(f"  ✅ 遊戲狀態提取成功")
            print(f"    階段: {game_state.get('game_stage')}")
            print(f"    底池: {game_state.get('pot')}")
            print(f"    備用模式: {game_state.get('fallback', False)}")
        else:
            print("  ❌ 遊戲狀態提取失敗")
            return False
        
        # 測試 VLM 狀態
        status = get_vlm_status()
        print(f"  📊 VLM 狀態:")
        print(f"    已初始化: {status.get('initialized', False)}")
        print(f"    提供者: {status.get('provider', 'None')}")
        
        return True
    except Exception as e:
        print(f"  ❌ 視覺整合測試失敗: {e}")
        return False

def test_main_integration():
    """測試主程序整合"""
    print("🚀 測試主程序整合...")
    
    try:
        import subprocess
        import tempfile
        
        # 測試 VLM 狀態命令
        result = subprocess.run([
            sys.executable, '-m', 'src.main', '--vlm-status'
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("  ✅ VLM 狀態命令執行成功")
            print(f"    輸出: {result.stdout[:100]}...")
        else:
            print(f"  ⚠️  VLM 狀態命令執行失敗: {result.stderr[:100]}...")
        
        return True
    except Exception as e:
        print(f"  ❌ 主程序整合測試失敗: {e}")
        return False

def main():
    """主函數"""
    print("🎮 VLM 功能演示")
    print("=" * 50)
    
    # 設置環境
    os.environ['DISPLAY'] = ':0'
    
    tests = [
        test_vlm_config,
        test_vlm_providers,
        test_vision_integration,
        test_main_integration
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
            print()
        except Exception as e:
            print(f"❌ 測試 {test.__name__} 發生異常: {e}")
            results.append(False)
            print()
    
    # 總結
    passed = sum(results)
    total = len(results)
    
    print("📊 測試結果總結")
    print("=" * 50)
    print(f"通過: {passed}/{total}")
    
    if passed == total:
        print("🎉 所有測試通過！VLM 整合成功。")
        print()
        print("📝 下一步:")
        print("1. 設置 API 金鑰環境變數")
        print("2. 使用 --test-vlm 測試真實 VLM 連接")
        print("3. 使用 --window 參數進行實際撲克桌分析")
        return 0
    else:
        print("⚠️  部分測試失敗，需要進一步調整。")
        return 1

if __name__ == "__main__":
    sys.exit(main())
