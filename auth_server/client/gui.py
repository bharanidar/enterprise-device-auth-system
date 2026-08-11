import tkinter as tk
from tkinter import ttk

root = tk.Tk()

root.title("Enterprise Device Authentication")
root.geometry("700x500")
root.resizable(False, False)

title = tk.Label(
    root,
    text="Enterprise Device Authentication Client",
    font=("Arial", 18, "bold")
)
title.pack(pady=20)

frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Username").grid(row=0, column=0, padx=10, pady=10)

username = tk.Entry(frame, width=35)
username.grid(row=0, column=1)

tk.Label(frame, text="Password").grid(row=1, column=0, padx=10, pady=10)

password = tk.Entry(frame, show="*", width=35)
password.grid(row=1, column=1)

login_button = ttk.Button(
    root,
    text="Login"
)
login_button.pack(pady=20)

status = tk.Label(
    root,
    text="Status : Waiting for Login",
    fg="blue",
    font=("Arial", 11)
)
status.pack()

tk.Label(
    root,
    text="Linux Command"
).pack(pady=15)

command = tk.Entry(
    root,
    width=50
)
command.pack()

execute = ttk.Button(
    root,
    text="Execute Command"
)
execute.pack(pady=15)

output = tk.Text(
    root,
    width=70,
    height=10
)
output.pack()

root.mainloop()