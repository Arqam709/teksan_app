import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class MaintenanceTab:
    def __init__(self, master):
        self.frame = ttk.Frame(master)

        tk.Label(self.frame, text="Maintenance Logs", font=("Arial", 14)).pack(pady=10)

        # --- Input Fields ---
        form_frame = tk.Frame(self.frame)
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="Generator ID:").grid(row=0, column=0, sticky="e")
        self.gen_id_entry = tk.Entry(form_frame)
        self.gen_id_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="Technician Name:").grid(row=1, column=0, sticky="e")
        self.tech_entry = tk.Entry(form_frame)
        self.tech_entry.grid(row=1, column=1)

        tk.Button(form_frame, text="Log Maintenance", command=self.log_maintenance).grid(row=2, column=0, columnspan=2, pady=10)

        # --- Maintenance Table ---
        self.tree = ttk.Treeview(self.frame, columns=("GenID", "Technician", "Date"), show="headings")
        self.tree.heading("GenID", text="Generator ID")
        self.tree.heading("Technician", text="Technician")
        self.tree.heading("Date", text="Date")
        self.tree.pack(pady=10, fill="x")

        # --- Optional Buttons ---
        btn_frame = tk.Frame(self.frame)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="Delete Selected", command=self.delete_log).pack()

    def log_maintenance(self):
        gen_id = self.gen_id_entry.get()
        technician = self.tech_entry.get()
        date = datetime.now().strftime("%Y-%m-%d %H:%M")

        if not gen_id or not technician:
            messagebox.showwarning("Missing Info", "Please enter both Generator ID and Technician Name.")
            return

        self.tree.insert("", "end", values=(gen_id, technician, date))

        self.gen_id_entry.delete(0, tk.END)
        self.tech_entry.delete(0, tk.END)

    def delete_log(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a log to delete.")
            return
        for item in selected:
            self.tree.delete(item)
