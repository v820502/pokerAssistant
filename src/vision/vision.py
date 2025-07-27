from PIL import Image
import cv2
import numpy as np
import asyncio
import logging
from typing import Dict, Any

from .vlm_config import VLMProvider, get_default_config, validate_config
from .vlm_providers import create_vlm_provider
from ..utils.error_handling import VisionProcessingError, handle_errors

logger = logging.getLogger(__name__)

# 全局 VLM 提供者實例
_vlm_provider = None
_current_config = None

def initialize_vlm(provider: VLMProvider = VLMProvider.OPENAI_GPT4_VISION) -> bool:
    """
    初始化 VLM 提供者
    
    Args:
        provider: VLM 提供者類型
    
    Returns:
        bool: 初始化是否成功
    """
    global _vlm_provider, _current_config
    
    try:
        # 獲取配置
        config = get_default_config(provider)
        
        # 驗證配置
        is_valid, error_msg = validate_config(config)
        if not is_valid:
            logger.error(f"VLM 配置無效: {error_msg}")
            return False
        
        # 創建提供者
        _vlm_provider = create_vlm_provider(config)
        _current_config = config
        
        # 驗證連接
        if _vlm_provider.validate_connection():
            logger.info(f"VLM 提供者 {provider.value} 初始化成功")
            return True
        else:
            logger.error(f"VLM 提供者 {provider.value} 連接驗證失敗")
            return False
            
    except Exception as e:
        logger.error(f"VLM 初始化失敗: {e}")
        return False

@handle_errors(fallback_return=None)
def preprocess_image(image):
    """
    Preprocesses the image for the VLM.
    - Converts to numpy array for OpenCV
    - Resizes to optimal size based on VLM config
    - Compresses to JPG with quality settings
    """
    try:
        # Convert to numpy array
        img_np = np.array(image)
        
        # 獲取目標尺寸（如果有 VLM 配置）
        if _current_config and _current_config.max_image_size:
            target_size = _current_config.max_image_size
        else:
            target_size = (1024, 768)  # 提高默認解析度以獲得更好的識別效果
        
        # Resize the image
        resized_img = cv2.resize(img_np, target_size)
        
        # 獲取壓縮質量設置
        quality = _current_config.compression_quality if _current_config else 90
        
        # Encode to JPG with specified quality
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        _, jpeg_img = cv2.imencode('.jpg', resized_img, encode_param)
        
        logger.debug(f"圖像預處理完成: {target_size}, 質量: {quality}")
        return jpeg_img.tobytes()
        
    except Exception as e:
        logger.error(f"圖像預處理失敗: {e}")
        raise VisionProcessingError(f"圖像預處理失敗: {e}")

@handle_errors(fallback_return=None)
def extract_state(image_bytes):
    """
    Extracts the game state from the image using a VLM.
    
    如果 VLM 未初始化或分析失敗，將返回備用的遊戲狀態。
    """
    global _vlm_provider
    
    # 如果沒有 VLM 提供者，嘗試初始化默認提供者
    if not _vlm_provider:
        logger.warning("VLM 提供者未初始化，嘗試初始化默認提供者...")
        if not initialize_vlm():
            logger.warning("VLM 初始化失敗，使用備用遊戲狀態")
            return _get_fallback_game_state()
    
    try:
        # 使用 asyncio 運行異步 VLM 分析
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(_vlm_provider.analyze_poker_image(image_bytes))
            if result:
                logger.info("VLM 圖像分析完成")
                return result
            else:
                logger.warning("VLM 分析返回空結果，使用備用狀態")
                return _get_fallback_game_state()
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"VLM 圖像分析失敗: {e}")
        return _get_fallback_game_state()

def _get_fallback_game_state():
    """
    獲取備用的遊戲狀態（當 VLM 不可用時使用）
    """
    return {
        "game_stage": "unknown",
        "pot": 50,
        "current_bet": 0,
        "blinds": {"small": 1, "big": 2},
        "community_cards": ["2C", "3C", "4C"],
        "players": [
            {
                "position": "UTG",
                "name": "Player 1", 
                "stack": 100,
                "hand": ["AS", "KD"],
                "action": "call",
                "bet_amount": 2,
                "is_active": True
            },
            {
                "position": "BTN",
                "name": "Player 2", 
                "stack": 150,
                "hand": ["7H", "8H"],
                "action": "raise",
                "bet_amount": 10,
                "is_active": True
            }
        ],
        "action_on": "Player 1",
        "confidence": 0.0,
        "fallback": True,
        "note": "VLM 不可用，使用模擬數據"
    }

def get_vlm_status() -> Dict[str, Any]:
    """獲取當前 VLM 狀態"""
    global _vlm_provider, _current_config
    
    return {
        "initialized": _vlm_provider is not None,
        "provider": _current_config.provider.value if _current_config else None,
        "model": _current_config.model_name if _current_config else None,
        "connection_valid": _vlm_provider.validate_connection() if _vlm_provider else False
    }

def switch_vlm_provider(provider: VLMProvider) -> bool:
    """切換 VLM 提供者"""
    logger.info(f"切換 VLM 提供者到: {provider.value}")
    return initialize_vlm(provider)
