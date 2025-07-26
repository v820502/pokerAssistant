import tkinter as tk

def show_overlay(text):
    root = tk.Tk()
    root.title("Overlay")
    root.geometry("300x100+100+100")
    root.attributes("-alpha", 0.5)
    root.attributes("-topmost", True)
    label = tk.Label(root, text=text, font=("Arial", 16))
    label.pack(pady=20)
    root.mainloop()
