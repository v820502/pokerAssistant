
import os
import mss
import sys
import logging
from Xlib import X, display
from Xlib.error import XError
from ..utils.error_handling import WindowCaptureError, handle_errors, validate_environment

# 設置日誌
logger = logging.getLogger(__name__)

@handle_errors(fallback_return=None)
def find_window_by_title(title):
    """
    Finds a window by its title using python-xlib with query_tree method.
    Returns a dictionary with geometry {left, top, width, height} or None.
    """
    try:
        d = display.Display()
        root = d.screen().root
    except Exception as e:
        logger.error(f"無法連接到 X11 顯示器: {e}")
        raise WindowCaptureError(f"X11 連接失敗: {e}")
    
    def search_windows_recursive(window):
        """Recursively search for a window with the given title."""
        try:
            # Check current window
            window_name = window.get_wm_name()
            if window_name == title:
                geom = window.get_geometry()
                if geom.width > 0 and geom.height > 0:
                    # Get absolute coordinates
                    abs_coords = root.translate_coords(window, 0, 0)
                    logger.info(f"找到視窗 '{title}': {abs_coords.x}, {abs_coords.y}, {geom.width}x{geom.height}")
                    return {"left": abs_coords.x, "top": abs_coords.y, "width": geom.width, "height": geom.height}
            
            # Check child windows
            tree = window.query_tree()
            for child in tree.children:
                result = search_windows_recursive(child)
                if result:
                    return result
                    
        except XError as e:
            # Skip windows that cause errors
            logger.debug(f"跳過無法訪問的視窗: {e}")
            pass
        return None
    
    return search_windows_recursive(root)

@handle_errors(fallback_return=None)
def capture_window(title):
    """
    Captures a specific window or the entire screen, using python-xlib on Linux.
    """
    # 驗證環境
    validate_environment()
    
    bbox = None
    # On Linux, directly use our robust Xlib-based function if on X11.
    if title and 'linux' in sys.platform:
        try:
            bbox = find_window_by_title(title)
        except Exception as e:
            logger.error(f"使用 Xlib 尋找視窗時出錯: {e}")
            bbox = None # Fallback to full-screen capture

    # Fallback or non-Linux platforms would go here.
    # For now, we focus on making the Linux/X11 case solid.
    
    try:
        with mss.mss() as sct:
            if bbox:
                logger.info(f"成功找到視窗 '{title}'，進行擷取...")
                return sct.grab(bbox)
            else:
                logger.warning(f"找不到標題為 '{title}' 的視窗，將改為擷取整個主螢幕。")
                return sct.grab(sct.monitors[1])
    except Exception as e:
        logger.error(f"螢幕擷取失敗: {e}")
        raise WindowCaptureError(f"螢幕擷取失敗: {e}")
