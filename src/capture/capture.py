
import mss
import mss.tools

def capture_window(title):
    with mss.mss() as sct:
        # Get a list of all monitors
        monitors = sct.monitors

        # Find the window with the specified title
        for monitor in monitors:
            for window in sct.enum_windows():
                if window.title == title:
                    # Capture the window
                    sct_img = sct.grab(window)
                    return sct_img

    return None
