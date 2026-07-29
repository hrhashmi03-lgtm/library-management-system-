"""
Dialog windows for the Library Management System.

Contains all modal dialogs: book/student forms, about dialog, date picker, and confirmations.
"""

import tkinter as tk
import calendar
import uuid
from datetime import date, datetime, timedelta
from tkinter import messagebox
from config.theme import theme
from ui.widgets import ModernButton, FormField
from utils.assets import load_sidebar_logo, load_watermark_image


def show_book_form_dialog(parent, db, on_save_callback, edit_data=None):
    """
    Launches a modal dialog for adding or editing a book.

    Args:
        parent: Parent window
        db: LibraryDatabase instance
        on_save_callback: Function to call after successful save
        edit_data: Tuple of (serial, title, author, price, total_qty) for edit mode, None for add
    """
    title_text = "Edit Book Details" if edit_data else "Add New Book"
    dialog = tk.Toplevel(parent)
    dialog.title(title_text)
    dialog.geometry("460x640")
    dialog.minsize(420, 560)
    dialog.configure(bg=theme.BG_CARD)
    dialog.grab_set()
    dialog.resizable(True, True)

    # ---- Professional header band ----
    header = tk.Frame(dialog, bg=theme.COLOR_PRIMARY)
    header.pack(fill="x")
    tk.Label(header, text="📚", font=(theme.FONT_FAMILY, 26), bg=theme.COLOR_PRIMARY, fg="white").pack(
        side="left", padx=(20, 12), pady=(14, 14))
    head_text = tk.Frame(header, bg=theme.COLOR_PRIMARY)
    head_text.pack(side="left", pady=(12, 14))
    tk.Label(head_text, text=title_text, font=(theme.FONT_FAMILY, 14, "bold"),
             fg="white", bg=theme.COLOR_PRIMARY).pack(anchor="w")
    tk.Label(head_text, text="Muslim Model School Library",
             font=(theme.FONT_FAMILY, 9), fg="#D1FAE5", bg=theme.COLOR_PRIMARY).pack(anchor="w", pady=(2, 0))

    # Subtle divider under header
    tk.Frame(dialog, bg=theme.COLOR_BORDER, height=2).pack(fill="x")

    # Reserve the footer before adding fields so Save cannot be cut off.
    btn_frame = tk.Frame(dialog, bg=theme.BG_CARD)
    btn_frame.pack(fill="x", side="bottom", padx=20, pady=(10, 18))

    # Fields
    f_serial = FormField(dialog, "Book Serial Number (Unique Index)")
    f_title = FormField(dialog, "Book Title Name")
    f_author = FormField(dialog, "Author / Writer")
    f_price = FormField(dialog, "Purchased Price ($)")
    f_qty = FormField(dialog, "Initial Stock Copies Count")

    # Disable serial if updating
    if edit_data:
        f_serial.set(edit_data[0])
        f_serial.entry.config(state="disabled")
        f_title.set(edit_data[1])
        f_author.set(edit_data[2])
        f_price.set(edit_data[3])
        f_qty.set(edit_data[4])
    else:
        f_qty.set("1")  # default copy value is 1

    def on_save():
        serial = f_serial.get()
        title = f_title.get()
        author = f_author.get()
        raw_price = f_price.get()
        raw_qty = f_qty.get()

        if not serial or not title or not author:
            messagebox.showerror("Validation Error", "All fields must be filled except Price!", parent=dialog)
            return

        try:
            price = float(raw_price) if raw_price else 0.0
            qty = int(raw_qty) if raw_qty else 1
            if price < 0 or qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Validation Error", "Price must be a number & Quantity must be a valid integer (> 0).", parent=dialog)
            return

        # Execute Save Mode
        if edit_data:
            status, msg = db.update_book(serial, title, author, price, qty)
        else:
            status, msg = db.add_book(serial, title, author, price, qty)

        if status:
            messagebox.showinfo("Success", msg, parent=dialog)
            on_save_callback()
            dialog.destroy()
        else:
            messagebox.showerror("Data Save Failure", msg, parent=dialog)

    btn_cancel = ModernButton(btn_frame, "Cancel", bg_color=theme.TEXT_LIGHT, command=dialog.destroy)
    btn_cancel.pack(side="left")

    btn_submit = ModernButton(btn_frame, "Save Details", bg_color=theme.COLOR_PRIMARY, command=on_save)
    btn_submit.pack(side="right")


def show_student_form_dialog(parent, db, on_save_callback, edit_data=None):
    """
    Launches a modal dialog for adding or editing a student.

    The dialog uses a professional header band and presents the fields in the
    order: Student Name, Father Name, Class, Roll Number, followed by the
    Student ID (primary key) at the end.

    Args:
        parent: Parent window
        db: LibraryDatabase instance
        on_save_callback: Function to call after successful save
        edit_data: Tuple of (student_id, name, father, class, roll) for edit mode, None for add
    """
    title_text = "Edit Student Profile" if edit_data else "Register New Student"
    dialog = tk.Toplevel(parent)
    dialog.title(title_text)
    dialog.geometry("480x620")
    dialog.minsize(440, 560)
    dialog.configure(bg=theme.BG_CARD)
    dialog.grab_set()
    dialog.resizable(True, True)

    # ---- Professional header band ----
    header = tk.Frame(dialog, bg=theme.COLOR_PRIMARY)
    header.pack(fill="x")
    tk.Label(header, text="👨‍🎓", font=(theme.FONT_FAMILY, 26), bg=theme.COLOR_PRIMARY, fg="white").pack(
        side="left", padx=(20, 12), pady=(14, 14))
    head_text = tk.Frame(header, bg=theme.COLOR_PRIMARY)
    head_text.pack(side="left", pady=(12, 14))
    tk.Label(head_text, text=title_text, font=(theme.FONT_FAMILY, 14, "bold"),
             fg="white", bg=theme.COLOR_PRIMARY).pack(anchor="w")
    tk.Label(head_text, text="Muslim Model School Library",
             font=(theme.FONT_FAMILY, 9), fg="#D1FAE5", bg=theme.COLOR_PRIMARY).pack(anchor="w", pady=(2, 0))

    # Subtle divider under header
    tk.Frame(dialog, bg=theme.COLOR_BORDER, height=2).pack(fill="x")

    # ---- Form body ----
    body = tk.Frame(dialog, bg=theme.BG_CARD)
    body.pack(fill="both", expand=True, padx=24, pady=(16, 4))

    # Fields in requested order: Name, Father Name, Class, Roll
    f_name = FormField(body, "Student Full Name")
    f_father = FormField(body, "Father Name")
    f_class = FormField(body, "Class / Section")
    f_roll = FormField(body, "Roll Identifier Number")

    if edit_data:
        f_name.set(edit_data[1])
        f_father.set(edit_data[2])
        f_class.set(edit_data[3])
        f_roll.set(edit_data[4])

    # Reserve the footer so Save cannot be cut off.
    btn_frame = tk.Frame(dialog, bg=theme.BG_CARD)
    btn_frame.pack(fill="x", side="bottom", padx=24, pady=(10, 18))

    def on_save():
        name = f_name.get()
        father = f_father.get()
        cls = f_class.get()
        roll = f_roll.get()

        if not name or not father or not cls or not roll:
            messagebox.showerror("Validation Error", "All registration input fields are required!", parent=dialog)
            return

        # The Roll Number acts as the unique Student ID (no separate ID field).
        sid = roll
        if edit_data:
            # Keep the existing primary key (original roll number) when editing
            sid = edit_data[0]
            status, msg = db.update_student(sid, name, father, cls, "", roll)
        else:
            status, msg = db.add_student(sid, name, father, cls, "", roll)

        if status:
            messagebox.showinfo("Success", msg, parent=dialog)
            on_save_callback()
            dialog.destroy()
        else:
            messagebox.showerror("Error", msg, parent=dialog)

    btn_cancel = ModernButton(btn_frame, "Cancel", bg_color=theme.TEXT_LIGHT, command=dialog.destroy)
    btn_cancel.pack(side="left")

    btn_submit = ModernButton(btn_frame, "Save Student", bg_color=theme.COLOR_PRIMARY, command=on_save)
    btn_submit.pack(side="right")


def show_about_dialog(parent):
    """
    Displays the About dialog with school branding and information.

    A large, faded school logo is rendered as a centered background watermark
    so the section appears transparent with the logo showing through behind
    the text content.

    Args:
        parent: Parent window
    """
    dialog = tk.Toplevel(parent)
    dialog.title("About - Muslim Model School Library")
    dialog.geometry("540x680")
    dialog.minsize(500, 600)
    dialog.configure(bg=theme.BG_CARD)
    dialog.resizable(True, True)
    dialog.grab_set()

    # Big faded school logo as a centered background watermark (placed behind content)
    wm_img = load_watermark_image(360)
    if wm_img:
        wm_label = tk.Label(dialog, image=wm_img, bg=theme.BG_CARD, bd=0)
        wm_label.image = wm_img  # keep a reference to avoid GC
        wm_label.place(relx=0.5, rely=0.5, anchor="center")

    # Clear school logo at the top
    logo_img = load_sidebar_logo(110)
    if logo_img:
        logo_lbl = tk.Label(dialog, image=logo_img, bg=theme.BG_CARD)
        logo_lbl.image = logo_img  # keep a reference to avoid GC
        logo_lbl.pack(pady=(24, 8))

    # School name in professional blue
    tk.Label(dialog, text="Muslim Model School Library", font=(theme.FONT_FAMILY, 20, "bold"),
             fg=theme.BRAND_BLUE, bg=theme.BG_CARD).pack(anchor="center")
    tk.Frame(dialog, bg=theme.COLOR_ACCENT, height=2).pack(fill="x", padx=120, pady=(10, 0))

    desc = ("A modern offline Library Management System designed to simplify book and "
            "student management with a fast, secure, and user-friendly experience.")
    tk.Label(dialog, text=desc, font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="center", wraplength=460).pack(pady=(16, 20))

    # Structured info section (rows packed directly so the watermark shows through gaps)
    def add_row(label, value):
        row = tk.Frame(dialog, bg=theme.BG_CARD)
        row.pack(fill="x", padx=50, pady=7)
        tk.Label(row, text=label, font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.BRAND_BLUE,
                 bg=theme.BG_CARD, width=16, anchor="w").pack(side="left")
        tk.Label(row, text=value, font=(theme.FONT_FAMILY, 11), fg=theme.TEXT_DARK,
                 bg=theme.BG_CARD, anchor="w").pack(side="left")

    add_row("Developer", "HR OKZ")
    add_row("Version", "2.0")
    add_row("Technology", "Python • Tkinter • SQLite")

    # Features section
    feat_label = tk.Label(dialog, text="Features", font=(theme.FONT_FAMILY, 11, "bold"),
                          fg=theme.BRAND_BLUE, bg=theme.BG_CARD, width=16, anchor="w")
    feat_label.pack(anchor="w", padx=50, pady=(12, 0))
    features = ("• Book Management\n"
                "• Student Management\n"
                "• Issue & Return Books\n"
                "• History Tracking\n"
                "• Offline Database")
    tk.Label(dialog, text=features, font=(theme.FONT_FAMILY, 11), fg=theme.TEXT_DARK,
             bg=theme.BG_CARD, justify="left", anchor="w").pack(fill="x", padx=66, pady=(4, 0))

    # Footer (always visible at bottom)
    footer = tk.Frame(dialog, bg=theme.BG_CARD)
    footer.pack(fill="x", side="bottom", pady=(0, 8))
    tk.Label(footer, text="© 2026 HR OKZ. All Rights Reserved.", font=(theme.FONT_FAMILY, 9),
             fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).pack(side="bottom", pady=(0, 6))
    ModernButton(footer, "Close", bg_color=theme.BRAND_BLUE, command=dialog.destroy).pack(side="bottom", pady=(0, 10))


def show_due_date_picker(parent, initial_date_str, on_select_callback):
    """
    Opens a calendar dialog for selecting a due date.

    Args:
        parent: Parent window
        initial_date_str: Current due date string (YYYY-MM-DD format)
        on_select_callback: Function to call with selected date string
    """
    try:
        selected_date = datetime.strptime(initial_date_str, "%Y-%m-%d").date()
    except ValueError:
        selected_date = date.today() + timedelta(days=14)

    picker = tk.Toplevel(parent)
    picker.title("Select Due Date")
    picker.configure(bg=theme.BG_CARD)
    picker.transient(parent)
    picker.grab_set()
    picker.resizable(False, False)

    current = {"year": selected_date.year, "month": selected_date.month}
    title_var = tk.StringVar()
    calendar_body = tk.Frame(picker, bg=theme.BG_CARD)

    def choose_day(day):
        chosen = date(current["year"], current["month"], day)
        on_select_callback(chosen.strftime("%Y-%m-%d"))
        picker.destroy()

    def move_month(step):
        month = current["month"] + step
        year = current["year"]
        if month == 0:
            month, year = 12, year - 1
        elif month == 13:
            month, year = 1, year + 1
        current["month"], current["year"] = month, year
        render_calendar()

    def render_calendar():
        title_var.set(f"{calendar.month_name[current['month']]} {current['year']}")
        for widget in calendar_body.winfo_children():
            widget.destroy()

        for column, weekday in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
            tk.Label(calendar_body, text=weekday, font=(theme.FONT_FAMILY, 8, "bold"), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD, width=5).grid(row=0, column=column, padx=2, pady=(0, 4))

        for row, week in enumerate(calendar.monthcalendar(current["year"], current["month"]), start=1):
            for column, day in enumerate(week):
                if day:
                    is_selected = (current["year"], current["month"], day) == (selected_date.year, selected_date.month, selected_date.day)
                    button_color = theme.COLOR_PRIMARY if is_selected else theme.BG_PRIMARY
                    tk.Button(
                        calendar_body, text=str(day), width=4, relief="flat", bd=0,
                        font=(theme.FONT_FAMILY, 9, "bold" if is_selected else "normal"),
                        bg=button_color, fg="white" if is_selected else theme.TEXT_DARK,
                        activebackground=theme.COLOR_ACCENT, activeforeground="white",
                        command=lambda value=day: choose_day(value),
                    ).grid(row=row, column=column, padx=2, pady=2)

    header = tk.Frame(picker, bg=theme.BG_CARD)
    header.pack(fill="x", padx=12, pady=(12, 8))
    ModernButton(header, "<", bg_color=theme.TEXT_LIGHT, command=lambda: move_month(-1)).pack(side="left")
    tk.Label(header, textvariable=title_var, font=(theme.FONT_FAMILY, 11, "bold"), fg=theme.TEXT_DARK, bg=theme.BG_CARD).pack(side="left", expand=True)
    ModernButton(header, ">", bg_color=theme.TEXT_LIGHT, command=lambda: move_month(1)).pack(side="right")
    calendar_body.pack(padx=12, pady=(0, 12))
    render_calendar()


def confirm_delete_all_history(parent, on_confirm_callback):
    """
    Displays a confirmation dialog before deleting all history records.

    Args:
        parent: Parent window
        on_confirm_callback: Function to call if user confirms
    """
    confirm = messagebox.askyesno(
        "Delete All History",
        "Are you sure you want to permanently delete all history records? This action cannot be undone.",
        parent=parent
    )
    if confirm:
        on_confirm_callback()


def confirm_delete_record(parent, tx_id, student_display, book_display, on_confirm_callback):
    """
    Displays a confirmation dialog before deleting a single record.

    Args:
        parent: Parent window
        tx_id: Transaction ID
        student_display: Student display string
        book_display: Book display string
        on_confirm_callback: Function to call if user confirms
    """
    confirm = messagebox.askyesno(
        "Delete Selected Record",
        "Are you sure you want to delete this single record?\n\n"
        f"Tx ID: {tx_id}\n"
        f"Student: {student_display}\n"
        f"Book: {book_display}\n\n"
        "Only this record will be removed (other history stays intact).",
        parent=parent
    )
    if confirm:
        on_confirm_callback()


def confirm_issue_book(parent, student_name, student_roll, book_title, book_serial,
                       issue_date, due_date, loan_days):
    """
    Displays a confirmation dialog summarizing the issue before committing.

    Mirrors the style of ``confirm_book_return`` so the librarian gets a
    consistent, professional confirmation step for both issue and return.

    Args:
        parent: Parent window
        student_name: Student name
        student_roll: Student roll number
        book_title: Book title
        book_serial: Book serial number
        issue_date: Issue date (YYYY-MM-DD)
        due_date: Due date (YYYY-MM-DD)
        loan_days: Loan period in days (int)

    Returns:
        bool: True if user confirms, False otherwise
    """
    return messagebox.askyesno(
        "Confirm Book Issue",
        "Please confirm the issue details:\n\n"
        f"Student: {student_name}\n"
        f"Roll No: {student_roll}\n"
        f"Book: {book_title}\n"
        f"Serial Number: {book_serial}\n"
        f"Issue Date: {issue_date}\n"
        f"Due Date: {due_date}\n"
        f"Loan Period: {loan_days} day(s)\n\n"
        "Issue this book to the student?",
        parent=parent
    )


def confirm_book_return(parent, student_name, book_title, book_serial, due_date, return_date):
    """
    Displays a confirmation dialog for returning a book.

    Args:
        parent: Parent window
        student_name: Student name
        book_title: Book title
        book_serial: Book serial number
        due_date: Due date
        return_date: Return date (today)

    Returns:
        bool: True if user confirms, False otherwise
    """
    return messagebox.askyesno(
        "Confirm Book Return",
        "Please confirm the return details:\n\n"
        f"Student: {student_name}\n"
        f"Book: {book_title}\n"
        f"Serial Number: {book_serial}\n"
        f"Due Date: {due_date}\n"
        f"Return Date: {return_date}\n\n"
        "Mark this book as returned?",
        parent=parent
    )


def confirm_restore_database(parent):
    """
    Displays a critical warning before restoring database.

    Args:
        parent: Parent window

    Returns:
        bool: True if user confirms, False otherwise
    """
    return messagebox.askyesno(
        "CRITICAL SYSTEM WARNING",
        "Restoring database overwrites current library database. Active transaction configurations and modifications "
        "made since the date of this backup file will be permanently lost!\n\n"
        "Are you absolutely sure you want to proceed?",
        parent=parent
    )