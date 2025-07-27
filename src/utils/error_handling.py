"""
錯誤處理和日誌系統模組
提供統一的異常處理和結構化日誌記錄
"""

import logging
import sys
from functools import wraps
from typing import Any, Callable, Optional

# 設置日誌配置
def setup_logging(level: str = "INFO", log_file: Optional[str] = None):
    """設置統一的日誌系統"""
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # 創建格式器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 設置根日誌記錄器
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # 清除現有的處理器
    logger.handlers.clear()
    
    # 控制台處理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件處理器（如果指定）
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

class PokerAssistantError(Exception):
    """撲克助手基礎異常類"""
    pass

class WindowCaptureError(PokerAssistantError):
    """視窗擷取相關錯誤"""
    pass

class VisionProcessingError(PokerAssistantError):
    """視覺處理相關錯誤"""
    pass

class DecisionError(PokerAssistantError):
    """決策相關錯誤"""
    pass

class OverlayError(PokerAssistantError):
    """遮罩顯示相關錯誤"""
    pass

def handle_errors(fallback_return: Any = None, reraise: bool = False):
    """
    裝飾器：統一處理函數錯誤
    
    Args:
        fallback_return: 發生錯誤時的回傳值
        reraise: 是否重新拋出異常
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(func.__module__)
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(f"函數 {func.__name__} 發生錯誤: {e}", exc_info=True)
                if reraise:
                    raise
                return fallback_return
        return wrapper
    return decorator

def safe_execute(func: Callable, *args, fallback=None, error_msg: str = "", **kwargs):
    """
    安全執行函數，捕捉異常並返回默認值
    
    Args:
        func: 要執行的函數
        *args: 函數參數
        fallback: 發生錯誤時的回傳值
        error_msg: 自定義錯誤訊息
        **kwargs: 函數關鍵字參數
    """
    logger = logging.getLogger(__name__)
    try:
        return func(*args, **kwargs)
    except Exception as e:
        if error_msg:
            logger.error(f"{error_msg}: {e}")
        else:
            logger.error(f"執行 {func.__name__} 時發生錯誤: {e}")
        return fallback

def validate_environment():
    """驗證運行環境"""
    import os
    import sys
    
    logger = logging.getLogger(__name__)
    
    # 檢查 DISPLAY 環境變數 (Linux X11)
    if sys.platform.startswith('linux'):
        if 'DISPLAY' not in os.environ:
            logger.warning("DISPLAY 環境變數未設置，可能會影響視窗擷取功能")
            os.environ['DISPLAY'] = ':0'  # 設置默認值
            logger.info("已設置 DISPLAY=:0 作為默認值")
    
    return True
