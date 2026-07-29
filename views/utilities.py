"""
Utilities view for the Library Management System.

Handles system utilities including CSV import, database backup, and restore operations.
"""

import tkinter as tk
import os
import shutil
from datetime import datetime
from tkinter import filedialog, messagebox
from config.theme import theme
from ui.widgets import Card, ModernButton
from utils.csv_import import import_books_from_csv
from ui.dialogs import confirm_restore_database


def render_utilities_tab(parent, db, on_import_complete, on_restore_complete):
    """
    Renders the system utilities tab with CSV import and backup/restore controls.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        on_import_complete: Callback after successful CSV import
        on_restore_complete: Callback after successful database restore
    """
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="System Utilities & Database Tools", font=(theme.FONT_FAMILY, 14, "bold"), fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")

    # Two-column dynamic cards setup
    utility_grid = tk.Frame(parent, bg=theme.BG_PRIMARY)
    utility_grid.pack(fill="both", expand=True, pady=5)
    utility_grid.columnconfigure((0, 1), weight=1, uniform="equal")

    # COLUMN 1: SPREADSHEET IMPORTS
    import_card = Card(utility_grid)
    import_card.grid(row=0, column=0, padx=(0, 10), sticky="nsew")

    lbl_i_head = tk.Label(import_card, text="Bulk Data Excel / CSV Import", font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.COLOR_PRIMARY, bg=theme.BG_CARD)
    lbl_i_head.pack(anchor="w", padx=10, pady=10)

    lbl_i_text = tk.Label(
        import_card,
        text="Skip manual text additions. Import your raw registry file list.\n\n"
             "Expected File columns in CSV:\n"
             "• Book Serial Number / ID Code\n"
             "• Book Title / Name\n"
             "• Author / Writer\n"
             "• Price\n"
             "• Stock Quantity",
        font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD, justify="left", wraplength=350
    )
    lbl_i_text.pack(anchor="w", padx=10, pady=10)

    def trigger_csv_import():
        filepath = filedialog.askopenfilename(
            title="Open CSV Library Import Document",
            filetypes=[("CSV Tables", "*.csv")]
        )
        if not filepath:
            return

        status, msg, success_count, fail_count = import_books_from_csv(filepath, db)
        if status:
            messagebox.showinfo("Import Summary Complete", f"Status: Successful.\n• Imported successfully: {success_count} books.\n• Skipped duplicate/invalid records: {fail_count} rows.\n\n{msg}")
            on_import_complete()
        else:
            messagebox.showerror("Spreadsheet Reading Error", msg)

    btn_launch_import = ModernButton(
        import_card, text="📂 Select CSV File & Import Books",
        bg_color=theme.COLOR_PRIMARY, command=trigger_csv_import
    )
    btn_launch_import.pack(fill="x", padx=10, pady=20)

    # COLUMN 2: HARDWARE BACKUPS & RECOVERY
    backup_card = Card(utility_grid)
    backup_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")

    lbl_b_head = tk.Label(backup_card, text="Disaster Recovery & SQLite Backups", font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.TEXT_DARK, bg=theme.BG_CARD)
    lbl_b_head.pack(anchor="w", padx=10, pady=10)

    lbl_b_text = tk.Label(
        backup_card,
        text="Since this PC works completely offline, save periodic backup copies to external storage drives "
             "(e.g., USB drive) to prevent physical computer crash failures.\n\n"
             "• Manual Backup: Creates duplicate .db file archive.\n"
             "• Restore: Overwrites database with external archive copy.",
        font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD, justify="left", wraplength=350
    )
    lbl_b_text.pack(anchor="w", padx=10, pady=10)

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
            messagebox.showinfo("Security Copy Created", f"Successfully exported physical backup snapshot of the database files to:\n\n{dest_filepath}")
        except Exception as e:
            messagebox.showerror("Backup Operation Failed", f"An file writing system error occurred: {str(e)}")

    def trigger_database_restore():
        """Restores databases while securing old system via recovery clone first."""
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
            # 1. Back up current instance in-place to allow rollback if the restore fails
            recovery_temp = db.db_path + ".temp_rollback"
            shutil.copy2(db.db_path, recovery_temp)

            try:
                shutil.copy2(src_filepath, db.db_path)

                # Verify schema layout is clean inside restored file
                from db.database import LibraryDatabase
                test_db = LibraryDatabase(db.db_path)
                conn = test_db.get_connection()
                try:
                    conn.execute("SELECT * FROM books LIMIT 1")
                finally:
                    conn.close()

                # Success - Clean safety copy
                if os.path.exists(recovery_temp):
                    os.remove(recovery_temp)
                messagebox.showinfo("System Restore Successful", "The offline database file has been successfully restored. All systems functional!")
                on_restore_complete()
            except Exception as schema_ex:
                # Schema mismatch rollback
                shutil.copy2(recovery_temp, db.db_path)
                if os.path.exists(recovery_temp):
                    os.remove(recovery_temp)
                messagebox.showerror("Error: Schema Mismatch", f"The chosen backup file structure is incompatible with this application. Auto-rollback complete.\nDetail: {str(schema_ex)}")
        except Exception as e:
            messagebox.showerror("System Recovery Error", f"A file mapping system error occurred: {str(e)}")

    # Stack control action buttons
    btn_backup = ModernButton(
        backup_card, text="💾 Run Security Backup Snapshot",
        bg_color=theme.COLOR_ACCENT, command=trigger_database_backup
    )
    btn_backup.pack(fill="x", padx=10, pady=5)

    btn_restore = ModernButton(
        backup_card, text="⚠️ Restore Database from File",
        bg_color=theme.COLOR_DANGER, command=trigger_database_restore
    )
    btn_restore.pack(fill="x", padx=10, pady=5)