import csv
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

FILE = "expenses.csv"

# Ensure CSV exists with headers
if not os.path.exists(FILE):
    with open(FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["StaffID", "Staff Name", "VehicleID", "Amount", "Category", "Date"])

# Budget limits
budgets = {
    "Fuel": 5000,
    "Food": 1500,
    "Repairs": 2000,
    "Tolls": 1000,
    "Transport": 2500,
}

# Users and roles
users = {
    "driver": ("1234", "driver"),
    "manager": ("admin123", "manager"),
    "admin": ("root", "admin"),
    "S001": ("pass001", "employee"),
    "S002": ("pass002", "employee"),
    "S003": ("pass003", "employee"),
    "S004": ("pass004", "employee"),
    "S005": ("pass005", "employee"),
    "S006": ("pass006", "employee"),
    "S007": ("pass007", "employee"),
}


class ExpenseTrackerApp:
    def __init__(self):
        self.current_user = None
        self.current_role = None

        self.root = tk.Tk()
        self.root.title("Logistics Expense Tracker")
        self.root.geometry("1280x760")
        self.root.minsize(1120, 680)
        self.root.configure(bg="#EEF2F7")

        self.colors = {
            "bg": "#EEF2F7",
            "panel": "#FFFFFF",
            "panel_soft": "#F8FAFC",
            "primary": "#1D4ED8",
            "primary_dark": "#1E40AF",
            "accent": "#0F766E",
            "danger": "#DC2626",
            "warning": "#D97706",
            "text": "#0F172A",
            "muted": "#64748B",
            "border": "#CBD5E1",
            "success": "#16A34A",
        }

        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.configure_styles()

        self.login_window = None
        self.chart_window = None
        self.chart_canvas = None
        self.summary_labels = {}
        self.entries = {}
        self.tree = None
        self.user_tree = None
        self.status_var = tk.StringVar(value="Ready")

        self.show_login()
        self.root.mainloop()

    def configure_styles(self):
        self.style.configure(
            "TFrame",
            background=self.colors["bg"],
        )
        self.style.configure(
            "Panel.TFrame",
            background=self.colors["panel"],
            relief="flat",
        )
        self.style.configure(
            "SoftPanel.TFrame",
            background=self.colors["panel_soft"],
            relief="flat",
        )
        self.style.configure(
            "Header.TLabel",
            background=self.colors["bg"],
            foreground=self.colors["text"],
            font=("Segoe UI", 22, "bold"),
        )
        self.style.configure(
            "SubHeader.TLabel",
            background=self.colors["bg"],
            foreground=self.colors["muted"],
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "PanelTitle.TLabel",
            background=self.colors["panel"],
            foreground=self.colors["text"],
            font=("Segoe UI", 13, "bold"),
        )
        self.style.configure(
            "PanelText.TLabel",
            background=self.colors["panel"],
            foreground=self.colors["muted"],
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "MetricTitle.TLabel",
            background=self.colors["panel_soft"],
            foreground=self.colors["muted"],
            font=("Segoe UI", 10, "bold"),
        )
        self.style.configure(
            "MetricValue.TLabel",
            background=self.colors["panel_soft"],
            foreground=self.colors["text"],
            font=("Segoe UI", 17, "bold"),
        )
        self.style.configure(
            "TLabel",
            background=self.colors["bg"],
            foreground=self.colors["text"],
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 8),
            borderwidth=0,
        )
        self.style.map(
            "TButton",
            background=[("active", self.colors["primary_dark"]), ("!disabled", self.colors["primary"])],
            foreground=[("!disabled", "white")],
        )
        self.style.configure(
            "Secondary.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 8),
        )
        self.style.map(
            "Secondary.TButton",
            background=[("active", "#E2E8F0"), ("!disabled", "#F1F5F9")],
            foreground=[("!disabled", self.colors["text"])],
        )
        self.style.configure(
            "Danger.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=(10, 8),
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", "#B91C1C"), ("!disabled", self.colors["danger"])],
            foreground=[("!disabled", "white")],
        )
        self.style.configure(
            "TEntry",
            fieldbackground="white",
            bordercolor=self.colors["border"],
            lightcolor=self.colors["border"],
            darkcolor=self.colors["border"],
            padding=8,
        )
        self.style.configure(
            "TCombobox",
            fieldbackground="white",
            padding=6,
        )
        self.style.configure(
            "Treeview",
            background="white",
            fieldbackground="white",
            foreground=self.colors["text"],
            rowheight=30,
            bordercolor=self.colors["border"],
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=self.colors["text"],
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=8,
        )
        self.style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", self.colors["text"])])
        self.style.configure(
            "TNotebook",
            background=self.colors["bg"],
            borderwidth=0,
        )
        self.style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 8),
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", self.colors["panel"]), ("!selected", "#DCE5F0")],
            foreground=[("selected", self.colors["primary"]), ("!selected", self.colors["muted"])],
        )

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_root()
        self.root.title("Logistics Expense Tracker - Login")

        container = tk.Frame(self.root, bg=self.colors["bg"])
        container.pack(fill="both", expand=True)

        card = tk.Frame(
            container,
            bg=self.colors["panel"],
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            bd=0,
            padx=30,
            pady=30,
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=430, height=430)

        tk.Label(
            card,
            text="Logistics Expense Tracker",
            bg=self.colors["panel"],
            fg=self.colors["text"],
            font=("Segoe UI", 20, "bold"),
        ).pack(pady=(8, 5))

        tk.Label(
            card,
            text="Professional transport expense management system",
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Segoe UI", 10),
        ).pack(pady=(0, 25))

        self.login_username = ttk.Entry(card, font=("Segoe UI", 11))
        self.login_password = ttk.Entry(card, font=("Segoe UI", 11), show="*")

        for title, entry in (("Username", self.login_username), ("Password", self.login_password)):
            tk.Label(
                card,
                text=title,
                bg=self.colors["panel"],
                fg=self.colors["text"],
                font=("Segoe UI", 10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(10, 6))
            entry.pack(fill="x", ipady=6)

        ttk.Button(card, text="Login", command=self.login).pack(fill="x", pady=(25, 10))

        demo = (
            "Demo accounts:\n"
            "Admin → admin / root\n"
            "Manager → manager / admin123\n"
            "Driver → driver / 1234"
        )
        tk.Label(
            card,
            text=demo,
            justify="left",
            bg=self.colors["panel"],
            fg=self.colors["muted"],
            font=("Segoe UI", 9),
        ).pack(pady=(10, 0))

        self.login_password.bind("<Return>", lambda event: self.login())

    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()

        if username in users and users[username][0] == password:
            self.current_user = username
            self.current_role = users[username][1]
            self.build_main_ui()
            self.set_status(f"Logged in as {username} ({self.current_role})")
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def build_main_ui(self):
        self.clear_root()
        self.root.title("Logistics Expense Tracker")

        outer = tk.Frame(self.root, bg=self.colors["bg"])
        outer.pack(fill="both", expand=True, padx=18, pady=14)

        header = tk.Frame(outer, bg=self.colors["bg"])
        header.pack(fill="x", pady=(0, 10))

        ttk.Label(header, text="Logistics Expense Tracker", style="Header.TLabel").pack(side="left")

        header_right = tk.Frame(header, bg=self.colors["bg"])
        header_right.pack(side="right")

        tk.Label(
            header_right,
            text=f"User: {self.current_user} | Role: {self.current_role.title()}",
            bg=self.colors["bg"],
            fg=self.colors["muted"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 10))

        ttk.Button(header_right, text="Logout", style="Secondary.TButton", command=self.show_login).pack(side="left")

        ttk.Label(
            outer,
            text="Track driver spending, monitor monthly totals, and manage logistics expenses with a cleaner professional interface.",
            style="SubHeader.TLabel",
        ).pack(fill="x", pady=(0, 12))

        self.build_summary_cards(outer)

        notebook = ttk.Notebook(outer)
        notebook.pack(fill="both", expand=True)

        expenses_tab = ttk.Frame(notebook, style="TFrame")
        dashboard_tab = ttk.Frame(notebook, style="TFrame")
        admin_tab = ttk.Frame(notebook, style="TFrame")

        notebook.add(expenses_tab, text="Expenses")
        notebook.add(dashboard_tab, text="Dashboard & Reports")
        notebook.add(admin_tab, text="User Management")

        self.build_expenses_tab(expenses_tab)
        self.build_dashboard_tab(dashboard_tab)
        self.build_admin_tab(admin_tab)

        if self.current_role in ["driver", "employee"]:
            notebook.tab(1, state="normal")
            self.admin_disable_message(admin_tab, "You do not have permission to manage users.")
        elif self.current_role == "manager":
            self.disable_form_inputs(reason="Managers can review reports but cannot add expenses.")
        else:
            self.refresh_user_tree()

        self.refresh_tree()
        self.update_summary_cards()
        self.render_dashboard()

        status = tk.Frame(self.root, bg="#DDE7F3", height=28)
        status.pack(fill="x", side="bottom")
        tk.Label(
            status,
            textvariable=self.status_var,
            bg="#DDE7F3",
            fg=self.colors["text"],
            font=("Segoe UI", 9),
            anchor="w",
        ).pack(fill="x", padx=15, pady=5)

    def build_summary_cards(self, parent):
        wrap = tk.Frame(parent, bg=self.colors["bg"])
        wrap.pack(fill="x", pady=(0, 12))

        cards = [
            ("Total Expenses", "0.00", "#EFF6FF"),
            ("Records", "0", "#ECFDF5"),
            ("Highest Category", "-", "#FFF7ED"),
            ("Top Staff", "-", "#F5F3FF"),
        ]

        self.summary_labels = {}
        for i, (title, value, bg) in enumerate(cards):
            card = tk.Frame(
                wrap,
                bg=bg,
                highlightthickness=1,
                highlightbackground=self.colors["border"],
                padx=18,
                pady=14,
            )
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            wrap.grid_columnconfigure(i, weight=1)

            tk.Label(card, text=title, bg=bg, fg=self.colors["muted"], font=("Segoe UI", 10, "bold")).pack(anchor="w")
            value_label = tk.Label(card, text=value, bg=bg, fg=self.colors["text"], font=("Segoe UI", 18, "bold"))
            value_label.pack(anchor="w", pady=(8, 0))
            self.summary_labels[title] = value_label

    def build_expenses_tab(self, tab):
        content = tk.Frame(tab, bg=self.colors["bg"])
        content.pack(fill="both", expand=True, padx=6, pady=8)
        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        form_card = tk.Frame(
            content,
            bg=self.colors["panel"],
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            padx=18,
            pady=18,
        )
        form_card.grid(row=0, column=0, sticky="nsw", padx=(0, 12))

        tk.Label(form_card, text="Add New Expense", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(form_card, text="Fill in the transport expense details below.", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 16))

        fields = [
            ("staff_id", "Staff ID"),
            ("staff_name", "Staff Name"),
            ("vehicle_id", "Vehicle ID"),
            ("amount", "Amount (GHS)"),
        ]

        self.entries = {}
        for key, label in fields:
            tk.Label(form_card, text=label, bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 5))
            entry = ttk.Entry(form_card, width=30)
            entry.pack(fill="x", ipady=4)
            self.entries[key] = entry

        tk.Label(form_card, text="Category", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 5))
        self.category_box = ttk.Combobox(form_card, values=list(budgets.keys()), state="readonly")
        self.category_box.pack(fill="x", ipady=4)

        btn_wrap = tk.Frame(form_card, bg=self.colors["panel"])
        btn_wrap.pack(fill="x", pady=(18, 6))

        self.add_btn = ttk.Button(btn_wrap, text="Add Expense", command=self.add_expense)
        self.add_btn.pack(fill="x", pady=4)

        ttk.Button(btn_wrap, text="Clear Form", style="Secondary.TButton", command=self.clear_form).pack(fill="x", pady=4)
        ttk.Button(btn_wrap, text="Show Category Chart", style="Secondary.TButton", command=self.show_chart).pack(fill="x", pady=4)

        helper = (
            "Tips:\n"
            "• Use a unique staff ID.\n"
            "• Amount should be numeric.\n"
            "• Category helps with reporting and budgeting."
        )
        tk.Label(form_card, text=helper, justify="left", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 9)).pack(anchor="w", pady=(14, 0))

        list_card = tk.Frame(
            content,
            bg=self.colors["panel"],
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            padx=12,
            pady=12,
        )
        list_card.grid(row=0, column=1, sticky="nsew")
        list_card.grid_columnconfigure(0, weight=1)
        list_card.grid_rowconfigure(1, weight=1)

        topbar = tk.Frame(list_card, bg=self.colors["panel"])
        topbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        tk.Label(topbar, text="Expense Records", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(side="left")

        toolbar = tk.Frame(topbar, bg=self.colors["panel"])
        toolbar.pack(side="right")

        ttk.Button(toolbar, text="Refresh", style="Secondary.TButton", command=self.refresh_tree).pack(side="left", padx=4)
        self.edit_btn = ttk.Button(toolbar, text="Edit / Delete", style="Secondary.TButton", command=self.edit_expense)
        self.edit_btn.pack(side="left", padx=4)
        ttk.Button(toolbar, text="Monthly Report", style="Secondary.TButton", command=self.monthly_report).pack(side="left", padx=4)

        table_frame = tk.Frame(list_card, bg=self.colors["panel"])
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        columns = ("StaffID", "Staff Name", "VehicleID", "Amount", "Category", "Date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col, w in zip(columns, [100, 160, 100, 100, 120, 100]):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")

    def build_dashboard_tab(self, tab):
        content = tk.Frame(tab, bg=self.colors["bg"])
        content.pack(fill="both", expand=True, padx=6, pady=8)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(1, weight=1)

        action_bar = tk.Frame(content, bg=self.colors["bg"])
        action_bar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))

        ttk.Button(action_bar, text="Refresh Dashboard", command=self.render_dashboard).pack(side="left", padx=(0, 8))
        self.report_btn = ttk.Button(action_bar, text="Generate Monthly Report", style="Secondary.TButton", command=self.monthly_report)
        self.report_btn.pack(side="left", padx=4)
        ttk.Button(action_bar, text="Open Category Chart", style="Secondary.TButton", command=self.show_chart).pack(side="left", padx=4)

        budget_card = tk.Frame(
            content,
            bg=self.colors["panel"],
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            padx=16,
            pady=16,
        )
        budget_card.grid(row=1, column=0, sticky="nsew", padx=(0, 10))

        tk.Label(budget_card, text="Budget Status", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(budget_card, text="Compare category spending against approved budget limits.", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 10))

        self.budget_container = tk.Frame(budget_card, bg=self.colors["panel"])
        self.budget_container.pack(fill="both", expand=True)

        insights_card = tk.Frame(
            content,
            bg=self.colors["panel"],
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            padx=16,
            pady=16,
        )
        insights_card.grid(row=1, column=1, sticky="nsew")

        tk.Label(insights_card, text="Key Insights", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(insights_card, text="Quick professional summary for presentations and reports.", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 10))

        self.insight_box = tk.Text(
            insights_card,
            height=18,
            bg="#F8FAFC",
            fg=self.colors["text"],
            font=("Segoe UI", 10),
            relief="flat",
            wrap="word",
            padx=12,
            pady=12,
        )
        self.insight_box.pack(fill="both", expand=True)
        self.insight_box.configure(state="disabled")

    def build_admin_tab(self, tab):
        self.admin_tab = tab
        container = tk.Frame(tab, bg=self.colors["bg"])
        container.pack(fill="both", expand=True, padx=6, pady=8)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        self.admin_header = tk.Frame(container, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=14, pady=12)
        self.admin_header.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        tk.Label(self.admin_header, text="User Management", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(self.admin_header, text="Update employee passwords from a clean admin interface.", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        main = tk.Frame(container, bg=self.colors["bg"])
        main.grid(row=1, column=0, sticky="nsew")
        main.grid_columnconfigure(0, weight=2)
        main.grid_columnconfigure(1, weight=1)
        main.grid_rowconfigure(0, weight=1)

        table_card = tk.Frame(main, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=12, pady=12)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        table_card.grid_columnconfigure(0, weight=1)
        table_card.grid_rowconfigure(0, weight=1)

        cols = ("Username", "Password", "Role")
        self.user_tree = ttk.Treeview(table_card, columns=cols, show="headings")
        for col in cols:
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, anchor="center", width=180)
        self.user_tree.grid(row=0, column=0, sticky="nsew")

        user_scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.user_tree.yview)
        user_scroll.grid(row=0, column=1, sticky="ns")
        self.user_tree.configure(yscrollcommand=user_scroll.set)

        edit_card = tk.Frame(main, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=16, pady=16)
        edit_card.grid(row=0, column=1, sticky="nsew")

        tk.Label(edit_card, text="Update Password", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(edit_card, text="Select an employee and enter a new password.", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 14))

        tk.Label(edit_card, text="New Password", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 5))
        self.new_pass_entry = ttk.Entry(edit_card)
        self.new_pass_entry.pack(fill="x", ipady=4)

        ttk.Button(edit_card, text="Update Password", command=self.update_password).pack(fill="x", pady=(16, 6))
        ttk.Button(edit_card, text="Refresh Users", style="Secondary.TButton", command=self.refresh_user_tree).pack(fill="x", pady=6)

        help_text = (
            "Notes:\n"
            "• Admin, manager, and driver default accounts are protected.\n"
            "• Employee passwords can be changed here."
        )
        tk.Label(edit_card, text=help_text, justify="left", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 9)).pack(anchor="w", pady=(10, 0))

    def admin_disable_message(self, tab, message):
        for widget in tab.winfo_children():
            widget.destroy()
        card = tk.Frame(tab, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=30, pady=30)
        card.pack(padx=30, pady=30, fill="both", expand=True)
        tk.Label(card, text="Restricted Access", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 18, "bold")).pack(pady=(20, 10))
        tk.Label(card, text=message, bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 11)).pack()

    def disable_form_inputs(self, reason=""):
        self.add_btn.configure(state="disabled")
        self.edit_btn.configure(state="disabled")
        for entry in self.entries.values():
            entry.configure(state="disabled")
        self.category_box.configure(state="disabled")
        if reason:
            self.set_status(reason)

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.category_box.set("")
        self.set_status("Form cleared")

    def add_expense(self):
        staff_id = self.entries["staff_id"].get().strip()
        name = self.entries["staff_name"].get().strip()
        vehicle = self.entries["vehicle_id"].get().strip()
        amount_text = self.entries["amount"].get().strip()
        category = self.category_box.get().strip()

        if not all([staff_id, name, vehicle, amount_text, category]):
            messagebox.showwarning("Input Error", "Please fill in all fields.")
            return

        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Amount", "Amount must be a positive number.")
            return

        date = datetime.now().strftime("%Y-%m-%d")

        with open(FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([staff_id, name, vehicle, f"{amount:.2f}", category, date])

        self.clear_form()
        self.refresh_tree()
        self.update_summary_cards()
        self.render_dashboard()
        self.set_status(f"Expense added for {name} - GHS {amount:.2f}")
        messagebox.showinfo("Success", "Expense added successfully.")

    def load_expenses(self):
        records = []
        if not os.path.exists(FILE):
            return records

        with open(FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) >= 6:
                    records.append(row)
        return records

    def refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in self.load_expenses():
            self.tree.insert("", "end", values=row)

    def update_summary_cards(self):
        rows = self.load_expenses()
        total = 0.0
        category_totals = {}
        staff_totals = {}

        for row in rows:
            try:
                amount = float(row[3])
            except ValueError:
                continue
            total += amount
            category_totals[row[4]] = category_totals.get(row[4], 0) + amount
            staff_totals[row[1]] = staff_totals.get(row[1], 0) + amount

        highest_category = max(category_totals, key=category_totals.get) if category_totals else "-"
        top_staff = max(staff_totals, key=staff_totals.get) if staff_totals else "-"

        self.summary_labels["Total Expenses"].config(text=f"GHS {total:,.2f}")
        self.summary_labels["Records"].config(text=str(len(rows)))
        self.summary_labels["Highest Category"].config(text=highest_category)
        self.summary_labels["Top Staff"].config(text=top_staff)

    def monthly_report(self):
        rows = self.load_expenses()
        totals = {}
        for row in rows:
            try:
                month = row[5][:7]
                totals[month] = totals.get(month, 0) + float(row[3])
            except (ValueError, IndexError):
                continue

        if not totals:
            messagebox.showinfo("Monthly Report", "No data available for monthly report.")
            return

        report_win = tk.Toplevel(self.root)
        report_win.title("Monthly Expense Report")
        report_win.geometry("520x420")
        report_win.configure(bg=self.colors["bg"])

        card = tk.Frame(report_win, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=14, pady=14)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        tk.Label(card, text="Monthly Expense Report", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(card, text="Grouped by year and month", bg=self.colors["panel"], fg=self.colors["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 10))

        tree = ttk.Treeview(card, columns=("Month", "Total"), show="headings")
        tree.heading("Month", text="Month")
        tree.heading("Total", text="Total (GHS)")
        tree.column("Month", width=180, anchor="center")
        tree.column("Total", width=180, anchor="center")
        tree.pack(fill="both", expand=True)

        for month, total in sorted(totals.items()):
            tree.insert("", "end", values=(month, f"GHS {total:,.2f}"))

        self.set_status("Monthly report generated")

    def render_dashboard(self):
        rows = self.load_expenses()
        category_totals = {cat: 0.0 for cat in budgets}
        staff_totals = {}
        total = 0.0

        for row in rows:
            try:
                amount = float(row[3])
            except ValueError:
                continue

            total += amount
            category = row[4]
            staff_name = row[1]
            category_totals[category] = category_totals.get(category, 0) + amount
            staff_totals[staff_name] = staff_totals.get(staff_name, 0) + amount

        for widget in self.budget_container.winfo_children():
            widget.destroy()

        for i, (cat, limit) in enumerate(budgets.items()):
            spent = category_totals.get(cat, 0)
            remaining = limit - spent
            percent = 0 if limit == 0 else min((spent / limit) * 100, 100)

            row = tk.Frame(self.budget_container, bg=self.colors["panel"])
            row.pack(fill="x", pady=8)

            top = tk.Frame(row, bg=self.colors["panel"])
            top.pack(fill="x")

            tk.Label(top, text=cat, bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).pack(side="left")

            rem_color = self.colors["success"] if remaining >= 0 else self.colors["danger"]
            tk.Label(
                top,
                text=f"Spent: GHS {spent:,.2f} / Budget: GHS {limit:,.2f}",
                bg=self.colors["panel"],
                fg=self.colors["muted"],
                font=("Segoe UI", 9),
            ).pack(side="right")

            bar_bg = tk.Frame(row, bg="#E2E8F0", height=10)
            bar_bg.pack(fill="x", pady=5)
            bar_bg.pack_propagate(False)

            fill_color = self.colors["success"] if percent < 75 else self.colors["warning"] if percent < 100 else self.colors["danger"]
            fill = tk.Frame(bar_bg, bg=fill_color, height=10)
            fill.place(relwidth=max(percent / 100, 0.02), relheight=1)

            tk.Label(row, text=f"Remaining: GHS {remaining:,.2f}", bg=self.colors["panel"], fg=rem_color, font=("Segoe UI", 9, "bold")).pack(anchor="w")

        top_staff = max(staff_totals, key=staff_totals.get) if staff_totals else None
        top_category = max(category_totals, key=category_totals.get) if category_totals else None
        over_limit = [f"{staff} - GHS {amt:,.2f}" for staff, amt in staff_totals.items() if amt > 2000]

        insights = [
            "EXECUTIVE SUMMARY",
            "",
            f"• Total recorded expenses: GHS {total:,.2f}",
            f"• Number of transactions: {len(rows)}",
            f"• Highest spending category: {top_category if top_category else 'N/A'}",
            f"• Top spending staff member: {top_staff if top_staff else 'N/A'}",
            "",
            "BUDGET OBSERVATIONS",
        ]

        for cat, limit in budgets.items():
            spent = category_totals.get(cat, 0)
            status = "Within budget" if spent <= limit else "Over budget"
            insights.append(f"• {cat}: GHS {spent:,.2f} of GHS {limit:,.2f} ({status})")

        insights.append("")
        insights.append("EMPLOYEES OVER GHS 2,000 LIMIT")
        if over_limit:
            insights.extend([f"• {item}" for item in over_limit])
        else:
            insights.append("• None")

        self.insight_box.configure(state="normal")
        self.insight_box.delete("1.0", tk.END)
        self.insight_box.insert("1.0", "\n".join(insights))
        self.insight_box.configure(state="disabled")

        self.update_summary_cards()
        self.set_status("Dashboard refreshed")

    def show_chart(self):
        rows = self.load_expenses()
        totals = {}

        for row in rows:
            try:
                totals[row[4]] = totals.get(row[4], 0) + float(row[3])
            except ValueError:
                continue

        if not totals:
            messagebox.showinfo("Chart", "No data available to display chart.")
            return

        chart_win = tk.Toplevel(self.root)
        chart_win.title("Expense Category Chart")
        chart_win.geometry("760x500")
        chart_win.configure(bg=self.colors["bg"])

        card = tk.Frame(chart_win, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=12, pady=12)
        card.pack(fill="both", expand=True, padx=18, pady=18)

        fig = plt.Figure(figsize=(7, 4), dpi=100)
        ax = fig.add_subplot(111)
        bars = ax.bar(list(totals.keys()), list(totals.values()), color=["#2563EB", "#0F766E", "#D97706", "#7C3AED", "#DC2626"][: len(totals)])
        ax.set_title("Expense by Category", fontsize=14, fontweight="bold")
        ax.set_xlabel("Category")
        ax.set_ylabel("Total Spending (GHS)")
        ax.grid(axis="y", linestyle="--", alpha=0.3)

        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, height, f"{height:,.0f}", ha="center", va="bottom", fontsize=9)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        self.set_status("Chart generated")

    def edit_expense(self):
        if self.current_role not in ["admin"]:
            messagebox.showwarning("Access Denied", "Only admin can edit or delete expenses.")
            return

        rows = self.load_expenses()
        if not rows:
            messagebox.showinfo("Edit Expense", "No expenses available to edit.")
            return

        edit_win = tk.Toplevel(self.root)
        edit_win.title("Edit Expense")
        edit_win.geometry("860x520")
        edit_win.configure(bg=self.colors["bg"])

        container = tk.Frame(edit_win, bg=self.colors["panel"], highlightthickness=1, highlightbackground=self.colors["border"], padx=12, pady=12)
        container.pack(fill="both", expand=True, padx=18, pady=18)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        cols = ("StaffID", "Staff Name", "VehicleID", "Amount", "Category", "Date")
        tree_edit = ttk.Treeview(container, columns=cols, show="headings")
        for c in cols:
            tree_edit.heading(c, text=c)
            tree_edit.column(c, width=120, anchor="center")
        tree_edit.grid(row=0, column=0, columnspan=2, sticky="nsew", pady=(0, 12))

        for idx, row in enumerate(rows):
            tree_edit.insert("", "end", iid=str(idx), values=row)

        tk.Label(container, text="Amount (GHS)", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=(0, 5))
        amount_edit = ttk.Entry(container)
        amount_edit.grid(row=2, column=0, sticky="ew", padx=(0, 8), pady=(0, 12), ipady=4)

        tk.Label(container, text="Category", bg=self.colors["panel"], fg=self.colors["text"], font=("Segoe UI", 10, "bold")).grid(row=1, column=1, sticky="w", pady=(0, 5))
        category_edit = ttk.Combobox(container, values=list(budgets.keys()), state="readonly")
        category_edit.grid(row=2, column=1, sticky="ew", pady=(0, 12), ipady=4)

        def select_item(event=None):
            sel = tree_edit.selection()
            if not sel:
                return
            idx = int(sel[0])
            amount_edit.delete(0, tk.END)
            amount_edit.insert(0, rows[idx][3])
            category_edit.set(rows[idx][4])

        tree_edit.bind("<<TreeviewSelect>>", select_item)

        button_row = tk.Frame(container, bg=self.colors["panel"])
        button_row.grid(row=3, column=0, columnspan=2, sticky="ew")

        def save_changes():
            sel = tree_edit.selection()
            if not sel:
                messagebox.showwarning("Select Row", "Please select an expense to update.")
                return

            new_amt = amount_edit.get().strip()
            new_cat = category_edit.get().strip()

            if not new_amt or not new_cat:
                messagebox.showwarning("Input Error", "Please fill all edit fields.")
                return

            try:
                amt = float(new_amt)
                if amt <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Amount", "Enter a valid positive number.")
                return

            idx = int(sel[0])
            rows[idx][3] = f"{amt:.2f}"
            rows[idx][4] = new_cat
            self.write_rows(rows)
            tree_edit.item(sel[0], values=rows[idx])
            self.refresh_tree()
            self.render_dashboard()
            self.set_status("Expense updated")
            messagebox.showinfo("Success", "Expense updated successfully.")

        def delete_expense():
            sel = tree_edit.selection()
            if not sel:
                messagebox.showwarning("Select Row", "Please select an expense to delete.")
                return

            if not messagebox.askyesno("Confirm Delete", "Delete this expense record?"):
                return

            idx = int(sel[0])
            rows.pop(idx)
            self.write_rows(rows)
            tree_edit.delete(sel[0])
            amount_edit.delete(0, tk.END)
            category_edit.set("")
            self.refresh_tree()
            self.render_dashboard()
            self.set_status("Expense deleted")
            messagebox.showinfo("Deleted", "Expense deleted successfully.")

        ttk.Button(button_row, text="Save Changes", command=save_changes).pack(side="left", padx=(0, 8))
        ttk.Button(button_row, text="Delete Expense", style="Danger.TButton", command=delete_expense).pack(side="left")

    def write_rows(self, rows):
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["StaffID", "Staff Name", "VehicleID", "Amount", "Category", "Date"])
            writer.writerows(rows)

    def refresh_user_tree(self):
        if self.user_tree is None:
            return
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        for username, (pwd, role) in users.items():
            self.user_tree.insert("", "end", values=(username, pwd, role))

    def update_password(self):
        if self.current_role != "admin":
            messagebox.showwarning("Access Denied", "Only admin can update users.")
            return

        sel = self.user_tree.selection()
        if not sel:
            messagebox.showwarning("Select User", "Select a user to update.")
            return

        values = self.user_tree.item(sel[0], "values")
        username = values[0]
        new_password = self.new_pass_entry.get().strip()

        if username in ["admin", "manager", "driver"]:
            messagebox.showwarning("Protected User", f"Cannot edit password for {username}.")
            return

        if not new_password:
            messagebox.showwarning("Input Error", "Enter a new password.")
            return

        role = users[username][1]
        users[username] = (new_password, role)
        self.refresh_user_tree()
        self.new_pass_entry.delete(0, tk.END)
        self.set_status(f"Password updated for {username}")
        messagebox.showinfo("Success", f"Password updated for {username}.")

    def set_status(self, message):
        self.status_var.set(message)


if __name__ == "__main__":
    ExpenseTrackerApp()
