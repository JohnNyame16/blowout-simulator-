import tkinter as tk

root = tk.Tk()
root.title("My First GUI")
root.geometry("300x200")

label = tk.Label(root, text="Hello, Tkinter!", font=("Arial", 16))
label.pack(pady=20)

def button_click():
    label.config(text="Button clicked!")

button = tk.Button(root, text="Click Me", command=button_click, bg="lightblue")
button.pack(pady=10)

root.mainloop()
