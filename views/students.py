"""
Students view for the Library Management System.

Handles student directory display, search, and CRUD operations with a
polished, professional layout: a styled search bar with a live count
badge, a zebra-striped table, and a clean action panel.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config.theme import theme
from ui.widgets import Card, ModernButton
from ui.dialogs import show_student_form_dialog
from ui.styles import style_table_rows


def render_students_tab(parent, db, show_student_dialog_callback):
    """
    Renders the students management tab with search, table, and action controls.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        show_student_dialog_callback: Callback to show student form dialog
    """
    # ---- Top title + live count badge ----
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="👨‍🎓 Students Directory", font=(theme.FONT_FAMILY, 14, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")

    count_badge = tk.Label(title_frame, text="0 students", font=(theme.FONT_FAMILY, 9, "bold"),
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
    ent_student_search = tk.Entry(search_card, font=(theme.FONT_FAMILY, 10),
                                  bd=0, relief="flat", bg=theme.BG_CARD,
                                  fg=theme.TEXT_DARK, insertbackground=theme.TEXT_DARK)
    ent_student_search.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 8))
    ent_student_search.insert(0, "Search by name, ID or roll...")
    ent_student_search.config(fg=theme.TEXT_LIGHT)

    def on_search_focus_in(event=None):
        if ent_student_search.get() == "Search by name, ID or roll...":
            ent_student_search.delete(0, tk.END)
            ent_student_search.config(fg=theme.TEXT_DARK)

    def on_search_focus_out(event=None):
        if not ent_student_search.get().strip():
            ent_student_search.insert(0, "Search by name, ID or roll...")
            ent_student_search.config(fg=theme.TEXT_LIGHT)

    ent_student_search.bind("<FocusIn>", on_search_focus_in)
    ent_student_search.bind("<FocusOut>", on_search_focus_out)

    def on_search(event=None):
        load_students_data(tbl_students, ent_student_search, db, count_badge)

    ent_student_search.bind("<KeyRelease>", on_search)

    btn_new_student = ModernButton(search_bar, text="➕ Add New Student",
                                 bg_color=theme.COLOR_PRIMARY, command=show_student_dialog_callback)
    btn_new_student.pack(side="right", padx=(8, 0))

    # ---- Split view: table (left) + control panel (right) ----
    main_view_split = tk.Frame(parent, bg=theme.BG_PRIMARY)
    main_view_split.pack(fill="both", expand=True, pady=6)

    # Left: table card
    table_card = Card(main_view_split)
    table_card.pack(side="left", fill="both", expand=True)

    columns = ("Full Name", "Father Name", "Class", "Roll Number")
    tbl_students = ttk.Treeview(table_card, columns=columns, show="headings", height=20)

    for col in columns:
        tbl_students.heading(col, text=col)
        tbl_students.column(col, anchor="center" if "Roll" in col or "Class" in col else "w")

    tbl_students.column("Full Name", width=220)
    tbl_students.column("Father Name", width=200)
    tbl_students.column("Class", width=130)
    tbl_students.column("Roll Number", width=140)

    # Zebra striping
    style_table_rows(tbl_students)

    sb_y = ttk.Scrollbar(table_card, orient="vertical", command=tbl_students.yview)
    tbl_students.configure(yscrollcommand=sb_y.set)

    tbl_students.pack(side="left", fill="both", expand=True, padx=4, pady=4)
    sb_y.pack(side="right", fill="y")

    # Right: control panel
    control_panel = Card(main_view_split, width=260)
    control_panel.pack(side="right", fill="y", padx=(10, 0))
    control_panel.pack_propagate(False)

    tk.Label(control_panel, text="⚙ Student Actions", font=(theme.FONT_FAMILY, 11, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_CARD).pack(anchor="w", padx=12, pady=(12, 10))

    def on_edit():
        selected = tbl_students.selection()
        if not selected:
            messagebox.showwarning("Selection Missing", "Please select a student row first!")
            return
        iid = selected[0]
        sid = tbl_students.sid_map.get(iid)
        r = db.get_student_by_id(sid)
        if not r:
            return
        # edit_data tuple matches dialog order: (student_id, name, father, class, roll)
        show_student_dialog_callback(edit_data=(
            r["student_id"], r["name"], r["father_name"],
            r["student_class"], r["roll_number"]
        ))

    def on_delete():
        selected = tbl_students.selection()
        if not selected:
            messagebox.showwarning("Selection Missing", "Please select a student record to remove!")
            return
        iid = selected[0]
        sid = tbl_students.sid_map.get(iid)
        name = tbl_students.item(iid, "values")[0]
        confirm = messagebox.askyesno("Confirm Deletion",
                                      f"Are you sure you want to delete registration for '{name}' (ID: {sid})?")
        if confirm:
            status, msg = db.delete_student(sid)
            if status:
                messagebox.showinfo("Deleted", msg)
                load_students_data(tbl_students, ent_student_search, db, count_badge)
            else:
                messagebox.showerror("Error", msg)

    def on_refresh():
        load_students_data(tbl_students, ent_student_search, db, count_badge)

    btn_edit = ModernButton(control_panel, text="✏️ Edit Info",
                             bg_color=theme.COLOR_ACCENT, command=on_edit)
    btn_edit.pack(fill="x", padx=12, pady=5)

    btn_delete = ModernButton(control_panel, text="❌ Delete Student",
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
             text="Select a row to edit or remove a student's registration record.",
             font=(theme.FONT_FAMILY, 8, "italic"), fg=theme.TEXT_LIGHT,
             bg=theme.HOVER_SURFACE, wraplength=210, justify="left").pack(anchor="w", padx=10, pady=(0, 8))

    load_students_data(tbl_students, ent_student_search, db, count_badge)


def load_students_data(tbl_students, ent_student_search, db, count_badge=None):
    """
    Fetches and displays student list filtered by search term.

    Args:
        tbl_students: Treeview widget
        ent_student_search: Entry widget for search
        db: LibraryDatabase instance
        count_badge: Optional Label showing total row count
    """
    search_term = ent_student_search.get().strip()
    if search_term == "Search by name, ID or roll...":
        search_term = ""

    for item in tbl_students.get_children():
        tbl_students.delete(item)

    # Map visible row iid -> student_id (PK hidden from display)
    tbl_students.sid_map = {}
    conn = db.get_connection()
    try:
        cursor = conn.cursor()
        if search_term:
            cursor.execute("""
                SELECT * FROM students
                WHERE student_id LIKE ? OR name LIKE ? OR father_name LIKE ? OR roll_number LIKE ?
            """, (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
        else:
            cursor.execute("SELECT * FROM students")

        rows = cursor.fetchall()
        for i, r in enumerate(rows):
            tag = "odd" if i % 2 == 0 else "even"
            iid = tbl_students.insert("", "end", values=(
                r["name"], r["father_name"], r["student_class"], r["roll_number"]
            ), tags=(tag,))
            tbl_students.sid_map[iid] = r["student_id"]
    finally:
        conn.close()

    if count_badge is not None:
        total = len(tbl_students.get_children())
        count_badge.config(text=f"{total} student{'s' if total != 1 else ''}")