"""
History view for the Library Management System.

Displays complete transaction log with advanced filtering and deletion capabilities.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config.theme import theme
from ui.widgets import Card, ModernButton, MetricCard
from ui.dialogs import confirm_delete_all_history, confirm_delete_record
from utils.assets import load_watermark_image


def render_history_tab(parent, db):
    """
    Renders the transaction history tab with filtering and deletion controls.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
    """
    # Theme background, consistent with the rest of the application
    parent.configure(bg=theme.BG_PRIMARY)

    # Centered, responsive background watermark (clearly visible, behind content)
    hist_watermark = load_watermark_image(560)
    if hist_watermark:
        watermark = tk.Label(parent, image=hist_watermark, bg=theme.BG_PRIMARY)
        watermark.place(relx=0.5, rely=0.5, anchor="center")
        watermark.lower()
        # Keep reference to prevent garbage collection
        parent._hist_watermark = hist_watermark

    # Title row with the red Delete History button on the right
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="Master Transaction Log Archive",
             font=(theme.FONT_FAMILY, 16, "bold"), fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")
    tk.Label(title_frame, text="Complete borrowing history",
             font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_PRIMARY).pack(side="left", padx=10, pady=(5, 0))

    def on_delete_all():
        confirm_delete_all_history(parent, lambda: delete_all_and_refresh())

    def delete_all_and_refresh():
        status, msg = db.delete_all_history()
        if status:
            messagebox.showinfo("Success", "History has been deleted successfully.")
            load_history_records()
        else:
            messagebox.showerror("Error", msg)

    def on_delete_selected():
        selected = tbl_history.selection()
        if not selected:
            messagebox.showwarning("Selection Missing",
                                   "Please select a single history record from the table to delete.")
            return
        values = tbl_history.item(selected[0], "values")
        tx_id = values[0]
        student_display = values[1]
        book_display = values[2]

        def do_delete():
            status, msg = db.delete_transaction(tx_id)
            if status:
                messagebox.showinfo("Deleted", msg)
                load_history_records()
            else:
                messagebox.showerror("Error", msg)

        confirm_delete_record(parent, tx_id, student_display, book_display, do_delete)

    ModernButton(title_frame, "🗑  Delete History", bg_color=theme.COLOR_DANGER,
                 command=on_delete_all).pack(side="right", padx=(0, 6))
    ModernButton(title_frame, "🗑  Delete Selected", bg_color=theme.COLOR_WARN,
                 command=on_delete_selected).pack(side="right")

    # Attractive statistics cards (reuse the Dashboard's MetricCard style)
    stats = db.get_history_stats()
    stat_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    stat_frame.pack(fill="x", pady=(0, 12))
    stat_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="equal")
    MetricCard(stat_frame, "Total Records", stats["total"], theme.COLOR_PRIMARY).grid(row=0, column=0, padx=5, sticky="ew")
    MetricCard(stat_frame, "Issued", stats["issued"], theme.COLOR_WARN).grid(row=0, column=1, padx=5, sticky="ew")
    MetricCard(stat_frame, "Returned", stats["returned"], theme.COLOR_SUCCESS).grid(row=0, column=2, padx=5, sticky="ew")
    MetricCard(stat_frame, "Overdue", stats["overdue"], theme.COLOR_DANGER).grid(row=0, column=3, padx=5, sticky="ew")

    # Filter card (consistent white Card style)
    filter_card = Card(parent)
    filter_card.pack(fill="x", pady=5)
    tk.Label(filter_card, text="Dynamic Search Filter:", font=(theme.FONT_FAMILY, 9, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_CARD).grid(row=0, column=0, sticky="w", padx=5)
    cb_hist_type = ttk.Combobox(filter_card,
        values=["Any Field", "Student Name/ID", "Book Name/Serial", "Status"],
        state="readonly", width=18)
    cb_hist_type.set("Any Field")
    cb_hist_type.grid(row=0, column=1, padx=5, pady=5)
    ent_hist_val = tk.Entry(filter_card, font=(theme.FONT_FAMILY, 9), bd=1, relief="solid", width=35)
    ent_hist_val.grid(row=0, column=2, padx=5, pady=5)

    def on_reset_filters():
        cb_hist_type.set("Any Field")
        ent_hist_val.delete(0, tk.END)
        load_history_records()

    btn_reset = ModernButton(filter_card, "Clear Filters", bg_color=theme.TEXT_LIGHT,
                             command=on_reset_filters)
    btn_reset.grid(row=0, column=3, padx=10, pady=5)

    # Table container (light Card, default Treeview)
    tbl_container = Card(parent)
    tbl_container.pack(fill="both", expand=True, pady=10)

    cols = ("Tx ID", "Student Name (ID)", "Book Title (Serial)", "Issue Date", "Due Date", "Return Date", "Status")
    tbl_history = ttk.Treeview(tbl_container, columns=cols, show="headings")

    for col in cols:
        tbl_history.heading(col, text=col)
        tbl_history.column(col, anchor="center")

    tbl_history.column("Tx ID", width=50)
    tbl_history.column("Student Name (ID)", width=200)
    tbl_history.column("Book Title (Serial)", width=220)
    tbl_history.column("Issue Date", width=90)
    tbl_history.column("Due Date", width=90)
    tbl_history.column("Return Date", width=90)
    tbl_history.column("Status", width=90)

    sb_y = ttk.Scrollbar(tbl_container, orient="vertical", command=tbl_history.yview)
    tbl_history.configure(yscrollcommand=sb_y.set)

    tbl_history.pack(side="left", fill="both", expand=True, padx=5, pady=5)
    sb_y.pack(side="right", fill="y", pady=5)

    ent_hist_val.bind("<KeyRelease>", lambda e: load_history_records())
    cb_hist_type.bind("<<ComboboxSelected>>", lambda e: load_history_records())

    def load_history_records():
        """Builds composite SQL lookup string based on complex user interface filters."""
        filter_type = cb_hist_type.get()
        search_term = ent_hist_val.get().strip()

        for item in tbl_history.get_children():
            tbl_history.delete(item)

        base_query = """
            SELECT t.id, s.name, s.student_id, b.title, b.serial_number, t.issue_date, t.due_date, t.return_date, t.status
            FROM transactions t
            JOIN students s ON t.student_id = s.student_id
            JOIN books b ON t.book_serial = b.serial_number
        """

        conditions = []
        params = []

        if search_term:
            if filter_type == "Any Field":
                conditions.append("(s.name LIKE ? OR s.student_id LIKE ? OR b.title LIKE ? OR b.serial_number LIKE ? OR t.status LIKE ?)")
                params.extend([f"%{search_term}%"] * 5)
            elif filter_type == "Student Name/ID":
                conditions.append("(s.name LIKE ? OR s.student_id LIKE ?)")
                params.extend([f"%{search_term}%"] * 2)
            elif filter_type == "Book Name/Serial":
                conditions.append("(b.title LIKE ? OR b.serial_number LIKE ?)")
                params.extend([f"%{search_term}%"] * 2)
            elif filter_type == "Status":
                conditions.append("t.status LIKE ?")
                params.append(f"%{search_term}%")

        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)

        # Force sort to show most recent transaction actions first
        base_query += " ORDER BY t.id DESC"

        conn = db.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(base_query, params)
            for r in cursor.fetchall():
                ret_d = r["return_date"] if r["return_date"] else "-"
                student_display = f"{r['name']} ({r['student_id']})"
                book_display = f"{r['title']} ({r['serial_number']})"

                tbl_history.insert("", "end", values=(
                    r["id"], student_display, book_display, r["issue_date"], r["due_date"], ret_d, r["status"]
                ))
        finally:
            conn.close()

    load_history_records()