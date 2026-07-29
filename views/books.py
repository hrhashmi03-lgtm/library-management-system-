"""
Books view for the Library Management System.

Handles book registry display, search, and CRUD operations with a
polished, professional layout: a styled search bar with a live count
badge, a zebra-striped table, and a clean action panel.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config.theme import theme
from ui.widgets import Card, ModernButton
from ui.dialogs import show_book_form_dialog
from ui.styles import style_table_rows


def render_books_tab(parent, db, show_book_dialog_callback):
    """
    Renders the books management tab with search, table, and action controls.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        show_book_dialog_callback: Callback to show book form dialog
    """
    # ---- Top title + live count badge ----
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="📚 Books Registry", font=(theme.FONT_FAMILY, 14, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")

    count_badge = tk.Label(title_frame, text="0 books", font=(theme.FONT_FAMILY, 9, "bold"),
                            fg="white", bg=theme.COLOR_PRIMARY, padx=10, pady=4)
    count_badge.pack(side="right")

    # ---- Styled search bar ----
    search_bar = tk.Frame(parent, bg=theme.BG_PRIMARY)
    search_bar.pack(fill="x", pady=(0, 8))

    search_card = tk.Frame(search_bar, bg=theme.BG_CARD, bd=1,
                           highlightbackground=theme.COLOR_BORDER, highlightthickness=1)
    search_card.pack(side="left", fill="x", expand=True, ipady=4, padx=4)

    tk.Label(search_card, text="🔍", font=(theme.FONT_FAMILY, 11),
             bg=theme.BG_CARD, fg=theme.TEXT_LIGHT).pack(side="left", padx=(8, 4))
    ent_book_search = tk.Entry(search_card, font=(theme.FONT_FAMILY, 10),
                               bd=0, relief="flat", bg=theme.BG_CARD,
                               fg=theme.TEXT_DARK, insertbackground=theme.TEXT_DARK)
    ent_book_search.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 8))
    ent_book_search.insert(0, "Search by serial, title or author...")
    ent_book_search.config(fg=theme.TEXT_LIGHT)

    def on_search_focus_in(event=None):
        if ent_book_search.get() == "Search by serial, title or author...":
            ent_book_search.delete(0, tk.END)
            ent_book_search.config(fg=theme.TEXT_DARK)

    def on_search_focus_out(event=None):
        if not ent_book_search.get().strip():
            ent_book_search.insert(0, "Search by serial, title or author...")
            ent_book_search.config(fg=theme.TEXT_LIGHT)

    ent_book_search.bind("<FocusIn>", on_search_focus_in)
    ent_book_search.bind("<FocusOut>", on_search_focus_out)

    def on_search(event=None):
        load_books_data(tbl_books, ent_book_search, db, count_badge)

    ent_book_search.bind("<KeyRelease>", on_search)

    btn_new_book = ModernButton(search_bar, text="➕ Add New Book",
                               bg_color=theme.COLOR_PRIMARY, command=show_book_dialog_callback)
    btn_new_book.pack(side="right", padx=(8, 0))

    # ---- Split view: table (left) + control panel (right) ----
    main_view_split = tk.Frame(parent, bg=theme.BG_PRIMARY)
    main_view_split.pack(fill="both", expand=True, pady=6)

    # Left: table card
    table_card = Card(main_view_split)
    table_card.pack(side="left", fill="both", expand=True)

    columns = ("Serial No", "Book Title", "Author", "Price", "Total Qty", "Available")
    tbl_books = ttk.Treeview(table_card, columns=columns, show="headings", height=20)

    for col in columns:
        tbl_books.heading(col, text=col)
        tbl_books.column(col, anchor="w" if "Title" in col or "Author" in col else "center")

    tbl_books.column("Serial No", width=100)
    tbl_books.column("Book Title", width=250)
    tbl_books.column("Author", width=160)
    tbl_books.column("Price", width=70)
    tbl_books.column("Total Qty", width=80)
    tbl_books.column("Available", width=80)

    # Zebra striping
    style_table_rows(tbl_books)

    sb_y = ttk.Scrollbar(table_card, orient="vertical", command=tbl_books.yview)
    tbl_books.configure(yscrollcommand=sb_y.set)

    tbl_books.pack(side="left", fill="both", expand=True, padx=4, pady=4)
    sb_y.pack(side="right", fill="y")

    # Right: control panel
    control_panel = Card(main_view_split, width=260)
    control_panel.pack(side="right", fill="y", padx=(10, 0))
    control_panel.pack_propagate(False)

    tk.Label(control_panel, text="⚙ Book Actions", font=(theme.FONT_FAMILY, 11, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_CARD).pack(anchor="w", padx=12, pady=(12, 10))

    def on_edit():
        selected = tbl_books.selection()
        if not selected:
            messagebox.showwarning("Selection Missing", "Please select a book row from the table first!")
            return
        values = tbl_books.item(selected[0], "values")
        show_book_dialog_callback(edit_data=values)

    def on_delete():
        selected = tbl_books.selection()
        if not selected:
            messagebox.showwarning("Selection Missing", "Please select a book row to delete!")
            return
        values = tbl_books.item(selected[0], "values")
        serial = values[0]
        title = values[1]
        confirm = messagebox.askyesno("Confirm Deletion",
                                      f"Are you absolutely sure you want to delete book '{title}' (Serial: {serial})?")
        if confirm:
            status, msg = db.delete_book(serial)
            if status:
                messagebox.showinfo("Deleted", msg)
                load_books_data(tbl_books, ent_book_search, db, count_badge)
            else:
                messagebox.showerror("Error", msg)

    def on_refresh():
        load_books_data(tbl_books, ent_book_search, db, count_badge)

    btn_edit = ModernButton(control_panel, text="✏️ Edit Selected",
                            bg_color=theme.COLOR_ACCENT, command=on_edit)
    btn_edit.pack(fill="x", padx=12, pady=5)

    btn_delete = ModernButton(control_panel, text="❌ Delete Book",
                             bg_color=theme.COLOR_DANGER, command=on_delete)
    btn_delete.pack(fill="x", padx=12, pady=5)

    btn_refresh = ModernButton(control_panel, text="🔄 Refresh List",
                              bg_color=theme.TEXT_LIGHT, command=on_refresh)
    btn_refresh.pack(fill="x", padx=12, pady=5)

    # Subtle divider
    tk.Frame(control_panel, bg=theme.COLOR_BORDER, height=1).pack(fill="x", padx=12, pady=10)

    # Styled info box
    info_box = tk.Frame(control_panel, bg=theme.HOVER_SURFACE, bd=0)
    info_box.pack(fill="x", padx=12, pady=(0, 12))
    tk.Label(info_box, text="💡 Tip",
             font=(theme.FONT_FAMILY, 9, "bold"), fg=theme.COLOR_PRIMARY,
             bg=theme.HOVER_SURFACE).pack(anchor="w", padx=10, pady=(8, 2))
    tk.Label(info_box,
             text="Double-click a row to review individual transaction records for that book.",
             font=(theme.FONT_FAMILY, 8, "italic"), fg=theme.TEXT_LIGHT,
             bg=theme.HOVER_SURFACE, wraplength=210, justify="left").pack(anchor="w", padx=10, pady=(0, 8))

    load_books_data(tbl_books, ent_book_search, db, count_badge)


def load_books_data(tbl_books, ent_book_search, db, count_badge=None):
    """
    Fetches and displays book list filtered by search term.

    Args:
        tbl_books: Treeview widget
        ent_book_search: Entry widget for search
        db: LibraryDatabase instance
        count_badge: Optional Label showing total row count
    """
    search_term = ent_book_search.get().strip()
    if search_term == "Search by serial, title or author...":
        search_term = ""

    # Clear existing items
    for item in tbl_books.get_children():
        tbl_books.delete(item)

    conn = db.get_connection()
    try:
        cursor = conn.cursor()
        if search_term:
            cursor.execute("""
                SELECT * FROM books
                WHERE serial_number LIKE ? OR title LIKE ? OR author LIKE ?
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
        else:
            cursor.execute("SELECT * FROM books")

        rows = cursor.fetchall()
        for i, r in enumerate(rows):
            tag = "odd" if i % 2 == 0 else "even"
            tbl_books.insert("", "end", values=(
                r["serial_number"], r["title"], r["author"],
                r["price"], r["total_quantity"], r["available_quantity"]
            ), tags=(tag,))
    finally:
        conn.close()

    if count_badge is not None:
        total = len(tbl_books.get_children())
        count_badge.config(text=f"{total} book{'s' if total != 1 else ''}")