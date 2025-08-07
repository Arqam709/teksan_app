import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class ClientTab:
    def __init__(self, master):
        self.conn = sqlite3.connect("clients.db")
        self.cursor = self.conn.cursor()
        self.create_table()

        self.frame = ttk.Frame(master)
        tk.Label(self.frame, text="Client Management", font=("Arial", 14)).pack(pady=10)

        # ---- Search Bar ----
        search_frame = tk.Frame(self.frame)
        search_frame.pack(pady=5)

        tk.Label(search_frame, text="Search:").pack(side="left")
        self.search_entry = tk.Entry(search_frame)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(search_frame, text="Search", command=self.search_clients).pack(side="left")
        tk.Button(search_frame, text="Clear", command=self.load_clients).pack(side="left", padx=5)

        # ---- Form ----
        form_frame = tk.Frame(self.frame)
        form_frame.pack()

        tk.Label(form_frame, text="Company Name:").grid(row=0, column=0)
        self.name_entry = tk.Entry(form_frame)
        self.name_entry.grid(row=0, column=1)

        tk.Label(form_frame, text="Contact Person:").grid(row=1, column=0)
        self.contact_entry = tk.Entry(form_frame)
        self.contact_entry.grid(row=1, column=1)

        tk.Button(form_frame, text="Add Client", command=self.add_client).grid(row=2, column=0, columnspan=2, pady=5)

        # ---- Table ----
        self.tree = ttk.Treeview(self.frame, columns=("ID", "Company", "Contact", "Status"), show="headings")
        self.tree.heading("ID", text="ID")
        self.tree.heading("Company", text="Company")
        self.tree.heading("Contact", text="Contact Person")
        self.tree.heading("Status", text="Status")
        self.tree.column("ID", width=30)
        self.tree.pack(pady=10, fill="x")

        # ---- Buttons ----
        btn_frame = tk.Frame(self.frame)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="Edit", command=self.edit_client).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete", command=self.delete_client).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Mark Resolved", command=self.mark_resolved).pack(side="left", padx=5)

        self.load_clients()

    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS clients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                contact TEXT NOT NULL,
                status TEXT DEFAULT 'Pending'
            )
        """)
        self.conn.commit()

    def load_clients(self):
        self.tree.delete(*self.tree.get_children())
        for row in self.cursor.execute("SELECT * FROM clients"):
            self.tree.insert("", "end", values=row)

    def add_client(self):
        name = self.name_entry.get()
        contact = self.contact_entry.get()
        if not name or not contact:
            messagebox.showwarning("Missing Info", "Please fill all fields.")
            return
        self.cursor.execute("INSERT INTO clients (company, contact, status) VALUES (?, ?, ?)",
                            (name, contact, "Pending"))
        self.conn.commit()
        self.tree.insert("", "end", values=(self.cursor.lastrowid, name, contact, "Pending"))
        self.name_entry.delete(0, tk.END)
        self.contact_entry.delete(0, tk.END)

    def delete_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a client to delete.")
            return
        for item in selected:
            client_id = self.tree.item(item, "values")[0]
            self.cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
            self.conn.commit()
            self.tree.delete(item)

    def mark_resolved(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a client to update.")
            return
        for item in selected:
            client_id, company, contact, _ = self.tree.item(item, "values")
            self.cursor.execute("UPDATE clients SET status='Resolved' WHERE id=?", (client_id,))
            self.conn.commit()
            self.tree.item(item, values=(client_id, company, contact, "Resolved"))

    def edit_client(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("No selection", "Please select a client to edit.")
            return
        item = selected[0]
        client_id, company, contact, status = self.tree.item(item, "values")

        # Load to form
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, company)
        self.contact_entry.delete(0, tk.END)
        self.contact_entry.insert(0, contact)

        def update():
            new_company = self.name_entry.get()
            new_contact = self.contact_entry.get()
            self.cursor.execute("UPDATE clients SET company=?, contact=? WHERE id=?",
                                (new_company, new_contact, client_id))
            self.conn.commit()
            self.tree.item(item, values=(client_id, new_company, new_contact, status))
            self.name_entry.delete(0, tk.END)
            self.contact_entry.delete(0, tk.END)
            update_btn.destroy()

        update_btn = tk.Button(self.frame, text="Update Client", command=update)
        update_btn.pack(pady=5)

    def search_clients(self):
        keyword = self.search_entry.get().strip()

        if not keyword:
            messagebox.showinfo("Search", "Please enter a keyword to search.")
            return

        self.tree.delete(*self.tree.get_children())

        self.cursor.execute("""
            SELECT * FROM clients
            WHERE company LIKE ? OR contact LIKE ? OR status LIKE ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))

        for row in self.cursor.fetchall():
            self.tree.insert("", "end", values=row)

