import argparse
import time
import logging
import sys
from src.capture.capture import capture_window
from src.vision.vision import preprocess_image, extract_state, initialize_vlm, get_vlm_status, switch_vlm_provider
from src.vision.vlm_config import VLMProvider
from src.overlay.overlay import show_overlay
from src.utils.error_handling import setup_logging, PokerAssistantError, validate_environment

def main():
    # 設置日誌系統
    setup_logging(level="INFO")
    logger = logging.getLogger(__name__)
    
    # 驗證環境
    validate_environment()
    
    parser = argparse.ArgumentParser(description="Poker Assistant with VLM Integration")
    parser.add_argument("--window", type=str, help="Window title to capture")
    parser.add_argument("--vlm", type=str, choices=["openai", "claude", "gemini", "ollama", "moondream", "llava"], 
                       default="openai", help="VLM provider to use")
    parser.add_argument("--test-vlm", action="store_true", help="Test VLM connection only")
    parser.add_argument("--vlm-status", action="store_true", help="Show VLM status")
    args = parser.parse_args()
    
    # VLM 提供者映射
    vlm_mapping = {
        "openai": VLMProvider.OPENAI_GPT4_VISION,
        "claude": VLMProvider.CLAUDE_VISION,
        "gemini": VLMProvider.GEMINI_VISION,
        "ollama": VLMProvider.OLLAMA_LLAVA,
        "moondream": VLMProvider.MOONDREAM_LOCAL,
        "llava": VLMProvider.LLAVA_LOCAL
    }
    
    # 初始化 VLM
    selected_vlm = vlm_mapping.get(args.vlm, VLMProvider.OPENAI_GPT4_VISION)
    logger.info(f"初始化 VLM 提供者: {selected_vlm.value}")
    
    vlm_initialized = initialize_vlm(selected_vlm)
    if vlm_initialized:
        logger.info("✅ VLM 初始化成功")
    else:
        logger.warning("⚠️ VLM 初始化失敗，將使用備用模式")
    
    # 顯示 VLM 狀態
    if args.vlm_status:
        status = get_vlm_status()
        logger.info("=== VLM 狀態 ===")
        logger.info(f"已初始化: {status['initialized']}")
        logger.info(f"提供者: {status['provider']}")
        logger.info(f"模型: {status['model']}")
        logger.info(f"連接有效: {status['connection_valid']}")
        return
    
    # 測試 VLM 連接
    if args.test_vlm:
        if vlm_initialized:
            logger.info("✅ VLM 連接測試成功")
        else:
            logger.error("❌ VLM 連接測試失敗")
            sys.exit(1)
        return

    if args.window:
        logger.info(f"開始處理視窗: {args.window}")
        start_time = time.time()

        try:
            # 1. Capture
            img = capture_window(args.window)
            if not img:
                logger.error(f"無法擷取視窗: {args.window}")
                sys.exit(1)
            capture_time = time.time()
            logger.info(f"視窗擷取完成，耗時: {capture_time - start_time:.4f}s")

            # 2. Preprocess and Extract State
            processed_img = preprocess_image(img)
            if not processed_img:
                logger.error("圖像預處理失敗")
                sys.exit(1)
            
            game_state = extract_state(processed_img)
            if not game_state:
                logger.error("遊戲狀態提取失敗")
                sys.exit(1)
                
            vision_time = time.time()
            logger.info(f"視覺處理完成，耗時: {vision_time - capture_time:.4f}s")
            
            # 顯示遊戲狀態詳細信息
            logger.info("=== 遊戲狀態 ===")
            logger.info(f"階段: {game_state.get('game_stage', 'unknown')}")
            logger.info(f"底池: {game_state.get('pot', 0)}")
            logger.info(f"公共牌: {game_state.get('community_cards', [])}")
            logger.info(f"玩家數量: {len(game_state.get('players', []))}")
            logger.info(f"信心度: {game_state.get('confidence', 0.0):.2f}")
            
            if game_state.get('fallback'):
                logger.warning("⚠️ 使用備用數據（VLM 不可用）")

            # 3. Show Overlay with enhanced info
            overlay_text = f"""遊戲階段: {game_state.get('game_stage', 'unknown')}
底池: {game_state.get('pot', 0)}
公共牌: {len(game_state.get('community_cards', []))} 張
玩家: {len(game_state.get('players', []))} 人
VLM: {selected_vlm.value.split('_')[0].upper()}"""
            
            show_overlay(overlay_text)
            overlay_time = time.time()
            logger.info(f"遮罩顯示完成，耗時: {overlay_time - vision_time:.4f}s")

            # Print latencies
            logger.info("=== 效能統計 ===")
            logger.info(f"擷取延遲: {capture_time - start_time:.4f}s")
            logger.info(f"視覺延遲: {vision_time - capture_time:.4f}s")
            logger.info(f"遮罩延遲: {overlay_time - vision_time:.4f}s")
            logger.info(f"總延遲: {overlay_time - start_time:.4f}s")
            
        except PokerAssistantError as e:
            logger.error(f"撲克助手錯誤: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"未預期的錯誤: {e}", exc_info=True)
            sys.exit(1)
    else:
        logger.error("請指定要擷取的視窗標題 (使用 --window 參數)")
        logger.info("或使用 --vlm-status 查看 VLM 狀態")
        logger.info("或使用 --test-vlm 測試 VLM 連接")
        sys.exit(1)

if __name__ == "__main__":
    main()