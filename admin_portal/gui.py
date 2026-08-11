from api import API
import tkinter as tk
from tkinter import ttk, messagebox


root = tk.Tk()
root.title("Enterprise Admin Portal")
root.geometry("900x600")
root.resizable(False, False)


# ==========================================
# ADMIN LOGIN
# ==========================================

def admin_login():

    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showerror(
            "Login Failed",
            "Username and password are required"
        )
        return

    response, status_code = API.admin_login(
        username,
        password
    )

    if status_code == 200:
        login_frame.destroy()
        show_dashboard()

    else:
        messagebox.showerror(
            "Access Denied",
            response.get("message", "Admin login failed")
        )


login_frame = tk.Frame(root)

login_frame.pack(expand=True)


title = tk.Label(
    login_frame,
    text="Enterprise Admin Portal",
    font=("Arial", 20, "bold")
)
title.pack(pady=20)


tk.Label(
    login_frame,
    text="Admin Username"
).pack()

username_entry = tk.Entry(
    login_frame,
    width=30
)
username_entry.pack(pady=5)


tk.Label(
    login_frame,
    text="Admin Password"
).pack()

password_entry = tk.Entry(
    login_frame,
    width=30,
    show="*"
)
password_entry.pack(pady=5)


login_button = ttk.Button(
    login_frame,
    text="Admin Login",
    command=admin_login
)
login_button.pack(pady=20)


# ==========================================
# ADMIN DASHBOARD
# ==========================================

def show_dashboard():

    title = tk.Label(
        root,
        text="Enterprise Device Administration",
        font=("Arial", 18, "bold")
    )
    title.pack(pady=20)

    columns = (
        "Device ID",
        "Hostname",
        "Username",
        "Status"
    )

    table = ttk.Treeview(
        root,
        columns=columns,
        show="headings",
        height=15
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=180)

    table.pack(pady=20)


    def load_devices():

        response, status_code = API.get_devices()

        if status_code == 200:

            for row in table.get_children():
                table.delete(row)

            for device in response["devices"]:

                table.insert(
                    "",
                    tk.END,
                    values=(
                        device["device_id"],
                        device["hostname"],
                        device["username"],
                        "Approved"
                        if device["approved"]
                        else "Pending"
                    )
                )
    def approve_device():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "No Device Selected",
                "Please select a device."
            )
            return

        values = table.item(
            selected[0]
        )["values"]

        device_id = values[0]

        response, status_code = API.approve_device(
            device_id
        )

        if status_code == 200:
            messagebox.showinfo(
                "Success",
                "Device approved successfully."
            )
            load_devices()

        else:
            messagebox.showerror(
                "Error",
                response.get(
                    "message",
                    "Failed to approve device"
                )
            )


    def reject_device():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "No Device Selected",
                "Please select a device."
            )
            return

        values = table.item(
            selected[0]
        )["values"]

        device_id = values[0]

        response, status_code = API.reject_device(
            device_id
        )

        if status_code == 200:
            messagebox.showinfo(
                "Success",
                "Device rejected successfully."
            )
            load_devices()

        else:
            messagebox.showerror(
                "Error",
                response.get(
                    "message",
                    "Failed to reject device"
                )
            )

    approve = ttk.Button(
        root,
        text="Approve Device",
        command=approve_device
    )

    approve.pack(pady=10)

    reject = ttk.Button(
        root,
        text="Reject Device",
        command=reject_device
    )

    reject.pack(pady=5)

    load_devices()

# ==========================================
# START APPLICATION
# ==========================================

root.mainloop()