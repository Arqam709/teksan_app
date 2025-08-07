import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv

class GeneratorTab:
    def __init__(self, master):
        self.frame = ttk.Frame(master)

        # Database connection
        self.conn = sqlite3.connect("generators.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        # ---- Search ----
        search_frame = tk.Frame(self.frame)
        search_frame.pack(pady=5)
        tk.Label(search_frame, text="Search:").pack(side="left")
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(search_frame, text="Go", command=self.search_generator).pack(side="left")
        tk.Button(search_frame, text="Reset", command=self.load_generators).pack(side="left", padx=5)

        # ---- Add Generator Form ----
        form_frame = tk.Frame(self.frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="Model:").grid(row=0, column=0)
        self.model_entry = tk.Entry(form_frame)
        self.model_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="Power Rating:").grid(row=1, column=0)
        self.power_entry = tk.Entry(form_frame)
        self.power_entry.grid(row=1, column=1)

        tk.Label(form_frame, text="Status:").grid(row=2, column=0)
        self.status_var = tk.StringVar()
        self.status_combo = ttk.Combobox(form_frame, textvariable=self.status_var, values=["Active", "Under Maintenance", "Retired"])
        self.status_combo.grid(row=2, column=1)
        self.status_combo.current(0)

        self.add_btn = tk.Button(form_frame, text="Add Generator", command=self.add_generator)
        self.add_btn.grid(row=3, column=0, columnspan=2, pady=5)

        # ---- Generator Table ----
        self.tree = ttk.Treeview(self.frame, columns=("ID", "Model", "Power", "Status"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Model", text="Model")
        self.tree.heading("Power", text="Power Rating")
        self.tree.heading("Status", text="Status")
        self.tree.column("ID", width=40)
        self.tree.pack(pady=10, fill='x')

        # ---- Edit/Delete/Export Buttons ----
        button_frame = tk.Frame(self.frame)
        button_frame.pack()

        tk.Button(button_frame, text="Edit Selected", command=self.edit_selected).pack(side="left", padx=10)
        tk.Button(button_frame, text="Delete Selected", command=self.delete_selected).pack(side="left", padx=10)
        tk.Button(button_frame, text="Export CSV", command=self.export_to_csv).pack(side="left", padx=10)

        self.load_generators()

    def create_table(self):
        # Add status column if not exists
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS generators (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model TEXT NOT NULL,
                power TEXT NOT NULL,
                status TEXT DEFAULT 'Active'
            )
        """)
        self.conn.commit()

    def load_generators(self):
        self.tree.delete(*self.tree.get_children())
        self.cursor.execute("SELECT * FROM generators")
        for row in self.cursor.fetchall():
            self.tree.insert("", "end", values=row)

    def add_generator(self):
        model = self.model_entry.get()
        power = self.power_entry.get()
        status = self.status_var.get()

        if not model or not power:
            messagebox.showwarning("Missing Info", "Please fill all fields.")
            return

        self.cursor.execute("INSERT INTO generators (model, power, status) VALUES (?, ?, ?)", (model, power, status))
        self.conn.commit()
        self.load_generators()

        self.model_entry.delete(0, tk.END)
        self.power_entry.delete(0, tk.END)
        self.status_combo.current(0)

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a row to delete.")
            return

        for item in selected:
            gen_id = self.tree.item(item)["values"][0]
            self.cursor.execute("DELETE FROM generators WHERE id = ?", (gen_id,))
            self.conn.commit()
            self.tree.delete(item)

    def edit_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a row to edit.")
            return

        item = selected[0]
        gen_id, model, power, status = self.tree.item(item, "values")

        self.model_entry.delete(0, tk.END)
        self.model_entry.insert(0, model)
        self.power_entry.delete(0, tk.END)
        self.power_entry.insert(0, power)
        self.status_combo.set(status)

        self.add_btn.config(text="Update Generator", command=lambda: self.update_generator(item, gen_id))

    def update_generator(self, item, gen_id):
        new_model = self.model_entry.get()
        new_power = self.power_entry.get()
        new_status = self.status_var.get()

        if not new_model or not new_power:
            messagebox.showwarning("Missing Info", "Please fill all fields.")
            return

        self.cursor.execute("UPDATE generators SET model = ?, power = ?, status = ? WHERE id = ?",
                            (new_model, new_power, new_status, gen_id))
        self.conn.commit()
        self.load_generators()

        self.model_entry.delete(0, tk.END)
        self.power_entry.delete(0, tk.END)
        self.status_combo.current(0)
        self.add_btn.config(text="Add Generator", command=self.add_generator)

    def search_generator(self):
        keyword = self.search_entry.get().strip()
        self.tree.delete(*self.tree.get_children())

        self.cursor.execute("""
            SELECT * FROM generators 
            WHERE model LIKE ? OR power LIKE ? OR status LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        for row in self.cursor.fetchall():
            self.tree.insert("", "end", values=row)

    def export_to_csv(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return

        with open(file_path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["ID", "Model", "Power", "Status"])
            self.cursor.execute("SELECT * FROM generators")
            for row in self.cursor.fetchall():
                writer.writerow(row)

        messagebox.showinfo("Export Complete", f"Data exported to:\n{file_path}")

