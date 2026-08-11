from api import API
from device_info import DeviceInfo
from tkinter import messagebox
import tkinter as tk
from tkinter import ttk
token = ""
device_id = None
salt_file = ""  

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
def login():

    global token
    global device_id
    global salt_file

    user = username.get()
    pwd = password.get()

    response, status_code = API.login(user, pwd)

    if status_code != 200:
        status.config(
            text="✖ Login Failed",
            fg="red"
        )

        messagebox.showerror(
            "Error",
            response["message"]
        )
        return

    token = response["token"]

    device = DeviceInfo.get_device_details()

    device["username"] = user
    device["full_name"] = user
    device["email"] = f"{user}@company.com"

    register_response, register_status = API.register_device(
        token,
        device
    )

    if register_status == 201:

        device_id = register_response["device_id"]
        salt_file = ""

        status.config(
            text="🟡 Waiting for Admin Approval",
            fg="orange"
        )

        command.config(state="disabled")
        execute.config(state="disabled")

        messagebox.showinfo(
            "Device Registered",
            "Device registered successfully.\nWaiting for Admin Approval."
        )

        return

    elif register_status == 200:

        device_id = register_response["device_id"]

        if not register_response["approved"]:

            status.config(
                text="🟡 Waiting for Admin Approval",
                fg="orange"
            )

            command.config(state="disabled")
            execute.config(state="disabled")

            messagebox.showinfo(
                "Pending",
                "Device is waiting for Admin Approval."
            )

            return

        salt_file = ""

        status.config(
            text="🟢 Device Approved",
            fg="green"
        )

        command.config(state="normal")
        execute.config(state="normal")

        messagebox.showinfo(
            "Success",
            "Login Successful. Device Approved."
        )

    else:

        messagebox.showerror(
            "Error",
            "Device registration failed."
        )
login_button = ttk.Button(
    root,
    text="Login",
    command=login
)
login_button.pack(pady=20)
# 👇 INSERT HERE
check = ttk.Button(
    root,
    text="Check Approval"
)
check.pack(pady=5)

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

def execute_command():

    global token

    cmd = command.get()

    response, status_code = API.execute_command(
    token,
    cmd
    )
    

    output.delete("1.0", tk.END)
    if status_code == 200:
        output.insert(
            tk.END,
            "🔐 Verifying Salt File...\n"
            )
        output.insert(
            tk.END,
            "✅ " + response["verification"] + "\n\n"
            )
        output.insert(
            tk.END,
            "🚀 Executing Command...\n\n"
            )
        output.insert(
            tk.END,
            response["output"]["result"]
            )
        
    else:
        output.insert(
            tk.END,
            response["message"]
        )

execute = ttk.Button(
    root,
    text="Execute Command",
    command=execute_command
)
execute.pack(pady=15)

output = tk.Text(
    root,
    width=70,
    height=10
)
output.pack()

root.mainloop()