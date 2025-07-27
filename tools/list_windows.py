from Xlib import X, display
from Xlib.error import XError

def list_all_windows():
    """
    Uses Xlib to list all visible windows with a title.
    Uses the more basic query_tree approach for maximum compatibility.
    """
    try:
        d = display.Display()
        root = d.screen().root
        
        def get_windows_recursive(window):
            """Recursively get all child windows."""
            windows = []
            try:
                tree = window.query_tree()
                for child in tree.children:
                    windows.append(child)
                    windows.extend(get_windows_recursive(child))
            except XError:
                # Ignore errors for individual windows
                pass
            return windows

        # Get all windows starting from root
        all_windows = get_windows_recursive(root)
        
        if not all_windows:
            print("找不到任何視窗。")
            return

        print("===== 所有可見視窗標題 =====")
        found_windows = 0
        
        for window in all_windows:
            try:
                # Get window name
                window_name = window.get_wm_name()
                
                # Skip windows without names
                if not window_name:
                    continue
                
                # Check geometry to filter out invisible windows
                geom = window.get_geometry()
                if geom.width > 10 and geom.height > 10:  # Filter out tiny windows
                    print(f"- \"{window_name}\"")
                    found_windows += 1
                    
            except XError:
                # Skip windows that cause errors
                continue
                
        if found_windows == 0:
            print("沒有找到具有標題的可見視窗。")
        else:
            print("=============================")
            print(f"\n共找到 {found_windows} 個視窗。")

    except Exception as e:
        print(f"嘗試使用 Xlib 列出視窗時發生錯誤: {e}")
        print("請確認您正在 X11 環境下執行。")

if __name__ == "__main__":
    list_all_windows() 