import tkinter as tk
from tkinter import ttk, messagebox

# Import tab modules
from modules.generator_manager import GeneratorTab
from modules.client_manager import ClientTab
from modules.maintenance_manager import MaintenanceTab

# --- Global Password ---
VALID_PASSWORD = "teksan123"

# --- Login Window ---
def show_login():
    login = tk.Tk()
    login.title("Teksan App - Login")
    login.geometry("300x150")

    tk.Label(login, text="Enter Password:").pack(pady=10)
    password_entry = tk.Entry(login, show="*")
    password_entry.pack()

    def check_password():
        if password_entry.get() == VALID_PASSWORD:
            login.destroy()
            show_dashboard()
        else:
            messagebox.showerror("Access Denied", "Incorrect password")

    tk.Button(login, text="Login", command=check_password).pack(pady=10)
    login.mainloop()

# --- Main Dashboard Window ---
def show_dashboard():
    root = tk.Tk()
    root.title("Teksan Management System")
    root.geometry("900x600")

    notebook = ttk.Notebook(root)
    notebook.pack(expand=True, fill='both')

    # Create tabs
    generator_tab = GeneratorTab(notebook)
    client_tab = ClientTab(notebook)
    maintenance_tab = MaintenanceTab(notebook)

    # Add tabs to notebook
    notebook.add(generator_tab.frame, text="Generators")
    notebook.add(client_tab.frame, text="Clients")
    notebook.add(maintenance_tab.frame, text="Maintenance")

    root.mainloop()

# Start the app
if __name__ == "__main__":
    show_login()
