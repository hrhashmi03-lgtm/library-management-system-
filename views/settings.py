"""
Settings view for the Library Management System.

Consolidated settings panel containing Appearance (theme), Database
(backup / restore), and About (version / developer) sections.
"""

import tkinter as tk
import os
import shutil
from datetime import datetime
from tkinter import filedialog, messagebox
from config.theme import theme, get_theme_name
from ui.widgets import Card, ModernButton
from ui.dialogs import confirm_restore_database
from utils.csv_import import import_books_from_csv, import_students_from_csv


def _make_header_band(parent, icon, title, subtitle="Muslim Model School Library"):
    """Renders a professional colored header band (icon + title + subtitle)
    with a divider, matching the look used across the application."""
    header = tk.Frame(parent, bg=theme.COLOR_PRIMARY)
    header.pack(side="top", fill="x")
    tk.Label(header, text=icon, font=(theme.FONT_FAMILY, 24), bg=theme.COLOR_PRIMARY, fg="white").pack(
        side="left", padx=(16, 10), pady=(12, 12))
    head_text = tk.Frame(header, bg=theme.COLOR_PRIMARY)
    head_text.pack(side="left", pady=(10, 12))
    tk.Label(head_text, text=title, font=(theme.FONT_FAMILY, 13, "bold"),
             fg="white", bg=theme.COLOR_PRIMARY).pack(anchor="w")
    tk.Label(head_text, text=subtitle, font=(theme.FONT_FAMILY, 8),
             fg="#D1FAE5", bg=theme.COLOR_PRIMARY).pack(anchor="w", pady=(1, 0))
    tk.Frame(parent, bg=theme.COLOR_BORDER, height=2).pack(side="top", fill="x")


def render_settings_tab(parent, db, on_theme_change, on_backup_complete, on_restore_complete):
    """
    Renders the unified Settings tab.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        on_theme_change: Callback(name) invoked when the user picks a theme
        on_backup_complete: Callback after a successful backup (unused hook)
        on_restore_complete: Callback after a successful restore
    """
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="⚙ Settings", font=(theme.FONT_FAMILY, 14, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")

    # Scrollable content area
    canvas = tk.Canvas(parent, bg=theme.BG_PRIMARY, highlightthickness=0)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    content = tk.Frame(canvas, bg=theme.BG_PRIMARY)
    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=content, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Two-column layout: Appearance + Database on the LEFT (narrow), About on the RIGHT (wide).
    # All three sections stay visible at once — no scrolling required.
    body = tk.Frame(content, bg=theme.BG_PRIMARY)
    body.pack(fill="x", pady=(0, 14))
    body.columnconfigure(0, weight=4, uniform="set")
    body.columnconfigure(1, weight=6, uniform="set")

    # ---- LEFT COLUMN (narrow) ----
    left_col = tk.Frame(body, bg=theme.BG_PRIMARY)
    left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

    # ============ APPEARANCE ============
    appearance_card = Card(left_col)
    appearance_card.pack(fill="x", pady=(0, 14))

    _make_header_band(appearance_card, "🎨", "Appearance")

    theme_var = tk.StringVar(value=get_theme_name())

    def on_select_theme():
        on_theme_change(theme_var.get())

    theme_options = [
        ("☀️  Light", "light"),
        ("🌙  Dark", "dark"),
        ("🔵  Blue", "blue"),
    ]
    for label, name in theme_options:
        rb = tk.Radiobutton(
            appearance_card, text=label, value=name, variable=theme_var,
            font=(theme.FONT_FAMILY, 11), fg=theme.TEXT_DARK, bg=theme.BG_CARD,
            activebackground=theme.BG_CARD, selectcolor=theme.BG_CARD,
            command=on_select_theme
        )
        rb.pack(anchor="w", padx=24, pady=4)

    # ============ DATABASE ============
    db_card = Card(left_col)
    db_card.pack(fill="x", pady=(0, 14))

    _make_header_band(db_card, "🗄️", "Database")

    tk.Label(db_card, text="Create a secure offline copy of the database, or restore "
             "from a previously saved archive.",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="left", wraplength=420).pack(anchor="w", padx=24, pady=(0, 8))

    def trigger_database_backup():
        dest_filepath = filedialog.asksaveasfilename(
            title="Select Path to Store Database Backup",
            defaultextension=".db",
            filetypes=[("Database Archives", "*.db")],
            initialfile=f"Library_Backup_{datetime.now().strftime('%Y_%m_%d')}.db"
        )
        if not dest_filepath:
            return
        if os.path.abspath(db.db_path) == os.path.abspath(dest_filepath):
            messagebox.showerror("Error", "Cannot backup onto the active database file itself.")
            return
        try:
            shutil.copy2(db.db_path, dest_filepath)
            messagebox.showinfo("Security Copy Created",
                                f"Successfully exported physical backup snapshot of the database files to:\n\n{dest_filepath}")
            if on_backup_complete:
                on_backup_complete()
        except Exception as e:
            messagebox.showerror("Backup Operation Failed", f"A file writing system error occurred: {str(e)}")

    def trigger_database_restore():
        if not confirm_restore_database(parent):
            return
        src_filepath = filedialog.askopenfilename(
            title="Select Database Archive File to Restore",
            filetypes=[("Database Archives", "*.db")]
        )
        if not src_filepath:
            return
        if os.path.abspath(db.db_path) == os.path.abspath(src_filepath):
            messagebox.showerror("Error", "Cannot perform recovery using the active database file.")
            return
        try:
            recovery_temp = db.db_path + ".temp_rollback"
            shutil.copy2(db.db_path, recovery_temp)
            try:
                shutil.copy2(src_filepath, db.db_path)
                from db.database import LibraryDatabase
                test_db = LibraryDatabase(db.db_path)
                conn = test_db.get_connection()
                try:
                    conn.execute("SELECT * FROM books LIMIT 1")
                finally:
                    conn.close()
                if os.path.exists(recovery_temp):
                    os.remove(recovery_temp)
                messagebox.showinfo("System Restore Successful",
                                    "The offline database file has been successfully restored. All systems functional!")
                if on_restore_complete:
                    on_restore_complete()
            except Exception as schema_ex:
                shutil.copy2(recovery_temp, db.db_path)
                if os.path.exists(recovery_temp):
                    os.remove(recovery_temp)
                messagebox.showerror("Error: Schema Mismatch",
                                     f"The chosen backup file structure is incompatible with this application. "
                                     f"Auto-rollback complete.\nDetail: {str(schema_ex)}")
        except Exception as e:
            messagebox.showerror("System Recovery Error", f"A file mapping system error occurred: {str(e)}")

    btn_backup = ModernButton(db_card, text="💾 Backup Database",
                              bg_color=theme.COLOR_ACCENT, command=trigger_database_backup)
    btn_backup.pack(fill="x", padx=24, pady=(4, 6))

    btn_restore = ModernButton(db_card, text="⚠️ Restore Database",
                               bg_color=theme.COLOR_DANGER, command=trigger_database_restore)
    btn_restore.pack(fill="x", padx=24, pady=(0, 14))

    # ---- RIGHT COLUMN (larger About) ----
    about_card = Card(body)
    about_card.grid(row=0, column=1, sticky="nsew")

    _make_header_band(about_card, "ℹ️", "About")

    def add_row(label, value):
        row = tk.Frame(about_card, bg=theme.BG_CARD)
        row.pack(fill="x", padx=24, pady=8)
        tk.Label(row, text=label, font=(theme.FONT_FAMILY, 12, "bold"),
                 fg=theme.BRAND_BLUE, bg=theme.BG_CARD, width=16, anchor="w").pack(side="left")
        tk.Label(row, text=value, font=(theme.FONT_FAMILY, 12),
                 fg=theme.TEXT_DARK, bg=theme.BG_CARD, anchor="w").pack(side="left")

    add_row("Application", "Muslim Model School Library")
    add_row("Version", "2.0")
    add_row("Developer", "HR OKZ")
    add_row("Technology", "Python • Tkinter • SQLite")

    tk.Label(about_card, text="© 2026 HR OKZ. All Rights Reserved.",
             font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).pack(anchor="w", padx=24, pady=(16, 14))

    # ============ BULK IMPORT (below About, scrollable) ============
    import_card = Card(content)
    import_card.pack(fill="x", pady=(0, 14))

    _make_header_band(import_card, "\U0001F4C2", "Bulk Import")

    # ---- BOOKS IMPORT SECTION ----
    tk.Label(import_card, text="📚 Books Import",
             font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.TEXT_DARK,
             bg=theme.BG_CARD).pack(anchor="w", padx=24, pady=(10, 2))

    tk.Label(import_card,
             text="Import many books at once from a CSV file.\n\n"
                  "Expected columns:\n"
                  "• Serial Number / ID\n"
                  "• Book Title / Name\n"
                  "• Author / Writer\n"
                  "• Price\n"
                  "(Quantity optional — defaults to 1)",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="left", wraplength=440).pack(anchor="w", padx=24, pady=10)

    book_summary_lbl = tk.Label(import_card, text="No book import yet.",
                                font=(theme.FONT_FAMILY, 8, "italic"),
                                fg=theme.TEXT_LIGHT, bg=theme.BG_CARD, justify="left",
                                wraplength=440)
    book_summary_lbl.pack(anchor="w", padx=24, pady=(0, 10))

    def trigger_settings_csv_import():
        filepath = filedialog.askopenfilename(
            title="Open CSV Library Import Document",
            filetypes=[("CSV Tables", "*.csv")]
        )
        if not filepath:
            return
        status, msg, success_count, fail_count = import_books_from_csv(filepath, db)
        if status:
            book_summary_lbl.config(
                text=f"Last import: {success_count} book(s) added, "
                     f"{fail_count} skipped.\n{msg}")
            messagebox.showinfo(
                "Import Summary Complete",
                f"Status: Successful.\n• Imported successfully: {success_count} books.\n"
                f"• Skipped duplicate/invalid records: {fail_count} rows.\n\n{msg}")
        else:
            book_summary_lbl.config(text=f"Import failed: {msg}")
            messagebox.showerror("Spreadsheet Reading Error", msg)

    btn_import_csv = ModernButton(
        import_card, text="\U0001F4C2 Select CSV & Import Books",
        bg_color=theme.COLOR_PRIMARY, command=trigger_settings_csv_import
    )
    btn_import_csv.pack(fill="x", padx=24, pady=(4, 14))

    # ---- STUDENTS IMPORT SECTION ----
    tk.Frame(import_card, bg=theme.COLOR_BORDER, height=1).pack(fill="x", padx=24, pady=(0, 10))

    tk.Label(import_card, text="👨‍🎓 Students Import",
             font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.TEXT_DARK,
             bg=theme.BG_CARD).pack(anchor="w", padx=24, pady=(0, 2))

    tk.Label(import_card,
             text="Import many students at once from a CSV file. They are added\n"
                  "directly to the Students section in one click.\n\n"
                  "Expected columns:\n"
                  "• Student Name\n"
                  "• Father Name\n"
                  "• Class\n"
                  "• Roll Number\n"
                  "(Student ID & Grade optional — ID auto-generated if missing)",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="left", wraplength=440).pack(anchor="w", padx=24, pady=10)

    student_summary_lbl = tk.Label(import_card, text="No student import yet.",
                                   font=(theme.FONT_FAMILY, 8, "italic"),
                                   fg=theme.TEXT_LIGHT, bg=theme.BG_CARD, justify="left",
                                   wraplength=440)
    student_summary_lbl.pack(anchor="w", padx=24, pady=(0, 10))

    def trigger_student_csv_import():
        filepath = filedialog.askopenfilename(
            title="Open CSV Student Import Document",
            filetypes=[("CSV Tables", "*.csv")]
        )
        if not filepath:
            return
        status, msg, success_count, fail_count = import_students_from_csv(filepath, db)
        if status:
            student_summary_lbl.config(
                text=f"Last import: {success_count} student(s) added, "
                     f"{fail_count} skipped.\n{msg}")
            messagebox.showinfo(
                "Student Import Summary",
                f"Status: Successful.\n• Students added: {success_count}.\n"
                f"• Skipped duplicate/invalid records: {fail_count} rows.\n\n{msg}")
        else:
            student_summary_lbl.config(text=f"Import failed: {msg}")
            messagebox.showerror("Spreadsheet Reading Error", msg)

    btn_import_students = ModernButton(
        import_card, text="\U0001F4C2 Select CSV & Import Students",
        bg_color=theme.COLOR_ACCENT, command=trigger_student_csv_import
    )
    btn_import_students.pack(fill="x", padx=24, pady=(4, 16))
