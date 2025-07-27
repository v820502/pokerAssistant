import tkinter as tk

def show_overlay(text, duration_ms=3000):
    """
    Displays a semi-transparent overlay window with the given text,
    which automatically closes after a specified duration.
    """
    root = tk.Tk()
    root.title("Overlay")
    root.geometry("300x100+100+100")
    root.attributes("-alpha", 0.7)
    root.attributes("-topmost", True)
    label = tk.Label(root, text=text, font=("Arial", 14), wraplength=280)
    label.pack(pady=20, padx=10)
    
    # Schedule the window to be destroyed after `duration_ms`
    root.after(duration_ms, root.destroy)
    
    root.mainloop()
