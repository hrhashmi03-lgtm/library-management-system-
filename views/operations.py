"""
Operations view for the Library Management System.

Contains two independent sub-views selected via `sub_key`:
  - "issue"  : Issue Book form (student + book + dates with calendar pickers)
  - "return" : Return Center (return transactions, due books, student history)

The Return Center code is kept exactly as the original implementation and must
NOT be modified. Only the Issue Book view is maintained here.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from config.theme import theme
from ui.widgets import Card, ModernButton
from ui.dialogs import confirm_book_return, confirm_issue_book


# ---------------------------------------------------------------------------
# Calendar Picker (pure Tkinter, no external dependency)
# ---------------------------------------------------------------------------

class CalendarPicker(tk.Toplevel):
    """A small pop-up calendar that lets the user pick a YYYY-MM-DD date."""

    def __init__(self, parent, initial_date=None, on_select=None):
        super().__init__(parent)
        self.title("Select Date")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_select = on_select

        today = initial_date or datetime.now().date()
        self._year = today.year
        self._month = today.month
        self._day = today.day

        self._build()
        self._position_next_to(parent)

    def _position_next_to(self, parent):
        """Places the calendar pop-up on the right side of the parent window,
        keeping it fully visible on screen."""
        self.update_idletasks()
        try:
            px = parent.winfo_rootx()
            py = parent.winfo_rooty()
            pw = parent.winfo_width()
            cw = self.winfo_width()
            sw = self.winfo_screenwidth()
            # Right side of the form, but clamp so the calendar stays fully
            # on-screen (never off the right edge).
            x = px + pw - cw - 10
            if x + cw > sw - 10:
                x = sw - cw - 10
            if x < 10:
                x = 10
            self.geometry(f"+{x}+{py + 60}")
        except Exception:
            pass

    def _build(self):
        nav = tk.Frame(self, bg=theme.BG_CARD)
        nav.pack(fill="x", padx=6, pady=6)
        prev_btn = tk.Button(nav, text="\u25C0", command=self._prev_month,
                             bg=theme.COLOR_PRIMARY, fg="white", bd=0, width=3,
                             activebackground=theme.COLOR_ACCENT, cursor="hand2")
        prev_btn.pack(side="left")
        prev_btn.bind("<Enter>", lambda e: prev_btn.config(bg=theme.COLOR_ACCENT))
        prev_btn.bind("<Leave>", lambda e: prev_btn.config(bg=theme.COLOR_PRIMARY))
        self._title = tk.Label(nav, text="", font=(theme.FONT_FAMILY, 10, "bold"),
                               bg=theme.BG_CARD, fg=theme.TEXT_DARK)
        self._title.pack(side="left", expand=True, fill="x")
        next_btn = tk.Button(nav, text="\u25B6", command=self._next_month,
                             bg=theme.COLOR_PRIMARY, fg="white", bd=0, width=3,
                             activebackground=theme.COLOR_ACCENT, cursor="hand2")
        next_btn.pack(side="right")
        next_btn.bind("<Enter>", lambda e: next_btn.config(bg=theme.COLOR_ACCENT))
        next_btn.bind("<Leave>", lambda e: next_btn.config(bg=theme.COLOR_PRIMARY))

        self._grid = tk.Frame(self, bg=theme.BG_CARD)
        self._grid.pack(padx=6, pady=(0, 6))

        self._draw_grid()

    def _draw_grid(self):
        for w in self._grid.winfo_children():
            w.destroy()

        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        self._title.config(text=f"{months[self._month - 1]} {self._year}")

        for i, d in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            tk.Label(self._grid, text=d, font=(theme.FONT_FAMILY, 8, "bold"),
                     bg=theme.BG_CARD, fg=theme.TEXT_LIGHT, width=4).grid(row=0, column=i)

        first = datetime(self._year, self._month, 1)
        start_col = (first.weekday()) % 7
        days_in_month = (datetime(self._year + (self._month // 12),
                                  (self._month % 12) + 1, 1) - timedelta(days=1)).day

        row = 1
        col = start_col
        for day in range(1, days_in_month + 1):
            is_today = (day == self._day and self._month == datetime.now().month
                        and self._year == datetime.now().year)
            btn = tk.Button(self._grid, text=str(day), width=4, bd=0,
                            bg=theme.COLOR_PRIMARY if is_today else theme.BG_CARD,
                            fg="white" if is_today else theme.TEXT_DARK,
                            command=lambda d=day: self._pick(d))
            btn.grid(row=row, column=col, padx=1, pady=1)
            col += 1
            if col > 6:
                col = 0
                row += 1

    def _prev_month(self):
        self._month -= 1
        if self._month < 1:
            self._month = 12
            self._year -= 1
        self._draw_grid()

    def _next_month(self):
        self._month += 1
        if self._month > 12:
            self._month = 1
            self._year += 1
        self._draw_grid()

    def _pick(self, day):
        picked = datetime(self._year, self._month, day).strftime("%Y-%m-%d")
        if self.on_select:
            self.on_select(picked)
        self.destroy()


# ---------------------------------------------------------------------------
# Shared header band
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# ISSUE BOOK VIEW
# ---------------------------------------------------------------------------

def render_issue_view(parent, db, on_issue_complete):
    """Renders a simple, easy-to-understand Issue Book form.

    Fields: book search bar, student name, roll number, book name, price,
    availability status, issue date and return date (calendar pickers).
    """
    # Title
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="\U0001F4D6 Issue Book", font=(theme.FONT_FAMILY, 16, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")
    tk.Label(title_frame, text="Search a student & book, pick dates, then issue",
             font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_PRIMARY).pack(
        side="left", padx=10, pady=(6, 0))

    # Scrollable container so the whole form is always reachable
    canvas = tk.Canvas(parent, bg=theme.BG_PRIMARY, highlightthickness=0)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    form_area = tk.Frame(canvas, bg=theme.BG_PRIMARY)
    form_area.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=form_area, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Centered card
    center = tk.Frame(form_area, bg=theme.BG_PRIMARY)
    center.pack(fill="both", expand=True, padx=20, pady=10)
    center.grid_columnconfigure(0, weight=1)
    card = Card(center)
    card.pack(fill="x", padx=10, pady=10, ipadx=10, ipady=10)
    _make_header_band(card, "\U0001F4D6", "Issue Book")

    body = tk.Frame(card, bg=theme.BG_CARD)
    body.pack(fill="x", padx=24, pady=16)

    # ---- State ----
    selected_student_id = {"id": None}
    selected_book_serial = {"serial": None}
    _student_map = {}
    _book_map = {}

    # =====================================================================
    # STUDENT SEARCH
    # =====================================================================
    tk.Label(body, text="Student (search by name or roll number):",
             font=(theme.FONT_FAMILY, 10, "bold"), fg=theme.TEXT_DARK,
             bg=theme.BG_CARD).pack(anchor="w", pady=(0, 4))
    stu_search_row = tk.Frame(body, bg=theme.BG_CARD)
    stu_search_row.pack(fill="x", pady=(0, 10))
    stu_search_var = tk.StringVar()
    stu_search_entry = tk.Entry(stu_search_row, textvariable=stu_search_var,
                                font=(theme.FONT_FAMILY, 10), bd=1, relief="solid")
    stu_search_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
    stu_search_btn = ModernButton(
        stu_search_row, text="\U0001F50D Search",
        bg_color=theme.STUDENT_DETAILS_COLOR, command=lambda: _do_student_search())
    stu_search_btn.pack(side="right")

    stu_result_var = tk.StringVar()
    stu_result_cb = ttk.Combobox(body, textvariable=stu_result_var, state="readonly",
                                 font=(theme.FONT_FAMILY, 10))
    stu_result_cb.pack(fill="x", pady=(0, 10))
    stu_result_cb.bind("<<ComboboxSelected>>", lambda e: _on_student_picked())

    stu_fields_frame = tk.Frame(body, bg=theme.BG_CARD)
    stu_fields_frame.pack(fill="x", pady=(0, 12))
    stu_fields_frame.columnconfigure(0, weight=1)
    stu_fields_frame.columnconfigure(1, weight=1)
    stu_name_var = tk.StringVar()
    stu_roll_var = tk.StringVar()
    _simple_field(stu_fields_frame, "Student Name", stu_name_var, 0)
    _simple_field(stu_fields_frame, "Roll Number", stu_roll_var, 1)

    # =====================================================================
    # BOOK SEARCH
    # =====================================================================
    tk.Label(body, text="Book (search by title or serial number):",
             font=(theme.FONT_FAMILY, 10, "bold"), fg=theme.TEXT_DARK,
             bg=theme.BG_CARD).pack(anchor="w", pady=(0, 4))
    book_search_row = tk.Frame(body, bg=theme.BG_CARD)
    book_search_row.pack(fill="x", pady=(0, 10))
    book_search_var = tk.StringVar()
    book_search_entry = tk.Entry(book_search_row, textvariable=book_search_var,
                                 font=(theme.FONT_FAMILY, 10), bd=1, relief="solid")
    book_search_entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 6))
    book_search_btn = ModernButton(
        book_search_row, text="\U0001F50D Search",
        bg_color=theme.BOOK_DETAILS_COLOR, command=lambda: _do_book_search())
    book_search_btn.pack(side="right")

    book_result_var = tk.StringVar()
    book_result_cb = ttk.Combobox(body, textvariable=book_result_var, state="readonly",
                                  font=(theme.FONT_FAMILY, 10))
    book_result_cb.pack(fill="x", pady=(0, 10))
    book_result_cb.bind("<<ComboboxSelected>>", lambda e: _on_book_picked())

    book_fields_frame = tk.Frame(body, bg=theme.BG_CARD)
    book_fields_frame.pack(fill="x", pady=(0, 12))
    book_fields_frame.columnconfigure(0, weight=1)
    book_fields_frame.columnconfigure(1, weight=1)
    book_fields_frame.columnconfigure(2, weight=1)
    book_name_var = tk.StringVar()
    book_price_var = tk.StringVar()
    book_avail_var = tk.StringVar()
    _simple_field(book_fields_frame, "Book Name", book_name_var, 0)
    _simple_field(book_fields_frame, "Price", book_price_var, 1)
    _simple_field(book_fields_frame, "Availability", book_avail_var, 2)

    # =====================================================================
    # DATES (calendar pickers)
    # =====================================================================
    dates_frame = tk.Frame(body, bg=theme.BG_CARD)
    dates_frame.pack(fill="x", pady=(0, 12))
    dates_frame.columnconfigure(0, weight=1, uniform="d")
    dates_frame.columnconfigure(1, weight=1, uniform="d")

    issue_date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
    return_date_var = tk.StringVar(
        value=(datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"))

    _date_field(dates_frame, "Issue Date", issue_date_var, 0, parent, theme)
    _date_field(dates_frame, "Return Date", return_date_var, 1, parent, theme)

    # =====================================================================
    # ISSUE BUTTON
    # =====================================================================
    def handle_issue():
        sid = selected_student_id["id"]
        serial = selected_book_serial["serial"]
        if not sid:
            messagebox.showwarning("Missing Student", "Please search and select a student first.")
            return
        if not serial:
            messagebox.showwarning("Missing Book", "Please search and select a book first.")
            return
        issue_date = issue_date_var.get()
        return_date = return_date_var.get()
        if datetime.strptime(return_date, "%Y-%m-%d") < datetime.strptime(issue_date, "%Y-%m-%d"):
            messagebox.showerror("Invalid Dates", "Return date cannot be before issue date.")
            return
        status, msg = db.issue_book(sid, serial, issue_date, return_date)
        if status:
            messagebox.showinfo("Success", msg)
            _reset_form()
            if on_issue_complete:
                on_issue_complete()
        else:
            messagebox.showerror("Error", msg)

    btn_row = tk.Frame(body, bg=theme.BG_CARD)
    btn_row.pack(fill="x", pady=(6, 0))
    btn_issue = ModernButton(
        btn_row, text="\U0001F4D6  Issue Book",
        bg_color=theme.COLOR_PRIMARY, command=handle_issue)
    btn_issue.pack(side="left", fill="x", expand=True, padx=(0, 6))
    btn_reset = ModernButton(
        btn_row, text="\u21BB  Reset",
        bg_color=theme.TEXT_LIGHT, command=lambda: _reset_form())
    btn_reset.pack(side="right")

    # =====================================================================
    # HELPERS
    # =====================================================================
    def _do_student_search():
        typed = stu_search_var.get().strip()
        if not typed:
            messagebox.showinfo("Search", "Type a student name or roll number.")
            return
        tlow = typed.lower()
        conn = db.get_connection()
        try:
            rows = conn.execute(
                "SELECT student_id, name, roll_number FROM students "
                "WHERE lower(name) LIKE ? OR lower(roll_number) LIKE ? "
                "ORDER BY name LIMIT 20",
                (f"%{tlow}%", f"%{tlow}%")).fetchall()
        finally:
            conn.close()
        if not rows:
            messagebox.showinfo("No Results", "No student found.")
            stu_result_cb["values"] = []
            return
        labels = [f"{r['name']}  (Roll: {r['roll_number']})" for r in rows]
        stu_result_cb["values"] = labels
        stu_result_cb.set("")
        _student_map.clear()
        for r, lbl in zip(rows, labels):
            _student_map[lbl] = r

    def _on_student_picked():
        key = stu_result_var.get()
        r = _student_map.get(key)
        if not r:
            return
        selected_student_id["id"] = r["student_id"]
        stu_name_var.set(r["name"])
        stu_roll_var.set(r["roll_number"])

    def _do_book_search():
        typed = book_search_var.get().strip()
        if not typed:
            messagebox.showinfo("Search", "Type a book title or serial number.")
            return
        tlow = typed.lower()
        conn = db.get_connection()
        try:
            rows = conn.execute(
                "SELECT serial_number, title, author, price, available_quantity FROM books "
                "WHERE lower(title) LIKE ? OR lower(serial_number) LIKE ? OR lower(author) LIKE ? "
                "ORDER BY title LIMIT 20",
                (f"%{tlow}%", f"%{tlow}%", f"%{tlow}%")).fetchall()
        finally:
            conn.close()
        if not rows:
            messagebox.showinfo("No Results", "No book found.")
            book_result_cb["values"] = []
            return
        labels = [f"{r['title']}  (Serial: {r['serial_number']})" for r in rows]
        book_result_cb["values"] = labels
        book_result_cb.set("")
        _book_map.clear()
        for r, lbl in zip(rows, labels):
            _book_map[lbl] = r

    def _on_book_picked():
        key = book_result_var.get()
        r = _book_map.get(key)
        if not r:
            return
        selected_book_serial["serial"] = r["serial_number"]
        book_name_var.set(r["title"])
        try:
            book_price_var.set(f"Rs {float(r['price']):.2f}")
        except (ValueError, TypeError):
            book_price_var.set(str(r["price"]))
        avail = r["available_quantity"] or 0
        if avail > 0:
            book_avail_var.set(f"Available ({avail})")
        else:
            book_avail_var.set("OUT OF STOCK")

    def _reset_form():
        selected_student_id["id"] = None
        selected_book_serial["serial"] = None
        stu_search_var.set("")
        stu_result_var.set("")
        stu_result_cb["values"] = []
        stu_name_var.set("")
        stu_roll_var.set("")
        book_search_var.set("")
        book_result_var.set("")
        book_result_cb["values"] = []
        book_name_var.set("")
        book_price_var.set("")
        book_avail_var.set("")
        issue_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        return_date_var.set((datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"))


# ---------------------------------------------------------------------------
# Issue view helpers (professional styling)
# ---------------------------------------------------------------------------

def _section_label(parent, text):
    """Renders a small section header with an accent left-border."""
    f = tk.Frame(parent, bg=theme.BG_CARD)
    f.pack(fill="x", pady=(8, 4))
    tk.Frame(f, bg=theme.COLOR_PRIMARY, width=3).pack(side="left", fill="y", padx=(0, 8))
    tk.Label(f, text=text, font=(theme.FONT_FAMILY, 11, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_CARD).pack(side="left")


def _readonly_field(parent, label, col):
    """Creates a labelled read-only entry inside a grid column."""
    tk.Label(parent, text=label, font=(theme.FONT_FAMILY, 8, "bold"),
             fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).grid(
        row=0, column=col, sticky="w", padx=(0, 8) if col < 2 else 0)
    ent = tk.Entry(parent, font=(theme.FONT_FAMILY, 10), bd=1, relief="solid",
                   state="readonly", readonlybackground=theme.BG_CARD)
    padx = (0, 8) if col < 2 else 0
    ent.grid(row=1, column=col, sticky="ew", padx=padx, pady=(2, 0), ipady=5)
    return ent


def _clear_placeholder(entry, placeholder):
    """Removes the grey placeholder text when the field gains focus."""
    if entry.get() == placeholder:
        entry.delete(0, tk.END)
        entry.config(fg=theme.TEXT_DARK)


def _restore_placeholder(entry, placeholder):
    """Restores the grey placeholder text if the field is left empty."""
    if not entry.get().strip():
        entry.delete(0, tk.END)
        entry.insert(0, placeholder)
        entry.config(fg=theme.TEXT_LIGHT)


class _LiveSearch(tk.Frame):
    """Professional search box with a live dropdown popover.

    On every keystroke it calls ``query(typed)`` (provided by the caller) which
    must return a list of dicts: ``{"key", "line1", "line2", "disabled"?}``.
    Selecting an item invokes ``on_select(item)``. Keyboard navigation
    (Up/Down/Enter/Escape) is supported; Enter on the box does NOT trigger the
    global issue shortcut.
    """

    def __init__(self, master, placeholder="Search…", accent=theme.COLOR_PRIMARY,
                 query=None, on_select=None, **kwargs):
        super().__init__(master, bg=theme.BG_CARD, **kwargs)
        self.placeholder = placeholder
        self.accent = accent
        self.query = query or (lambda t: [])
        self.on_select = on_select
        self._items = []
        self._active = -1
        self._popup = None

        # Rounded search field (canvas + content, matching app style)
        self._canvas = tk.Canvas(self, bg=theme.BG_CARD, highlightthickness=0, height=40)
        self._canvas.pack(fill="x")
        self._canvas.bind("<Configure>", self._redraw)
        self._content = tk.Frame(self._canvas, bg=theme.BG_PRIMARY)
        self._icon = tk.Label(self._content, text="\U0001F50D", font=(theme.FONT_FAMILY, 11),
                              bg=theme.BG_PRIMARY, fg=theme.TEXT_LIGHT)
        self._icon.pack(side="left", padx=(12, 6))
        self._entry = tk.Entry(self._content, font=(theme.FONT_FAMILY, 10),
                               bg=theme.BG_PRIMARY, fg=theme.TEXT_LIGHT, bd=0, relief="flat",
                               insertbackground=theme.TEXT_DARK, highlightthickness=0)
        self._entry.insert(0, placeholder)
        self._entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 12))
        self._win = self._canvas.create_window(0, 0, window=self._content, anchor="nw")
        self._redraw()

        self._entry.bind("<FocusIn>", self._on_focus_in)
        self._entry.bind("<FocusOut>", self._on_focus_out)
        self._entry.bind("<KeyRelease>", self._on_key)
        self._entry.bind("<Down>", self._on_down)
        self._entry.bind("<Up>", self._on_up)
        self._entry.bind("<Return>", self._on_enter)
        self._entry.bind("<Escape>", lambda e: self._close_popup())

    # ---- placeholder handling ----
    def _on_focus_in(self, e):
        if self._entry.get() == self.placeholder:
            self._entry.delete(0, tk.END)
            self._entry.config(fg=theme.TEXT_DARK)

    def _on_focus_out(self, e):
        if not self._entry.get().strip():
            self._entry.delete(0, tk.END)
            self._entry.insert(0, self.placeholder)
            self._entry.config(fg=theme.TEXT_LIGHT)
        self._close_popup()

    def get(self):
        val = self._entry.get().strip()
        return "" if val == self.placeholder else val

    def clear(self):
        self._entry.delete(0, tk.END)
        self._entry.insert(0, self.placeholder)
        self._entry.config(fg=theme.TEXT_LIGHT)
        self._close_popup()

    # ---- live search ----
    def _on_key(self, e):
        if e.keysym in ("Down", "Up", "Return", "Escape"):
            return
        self._refresh()

    def _refresh(self):
        typed = self.get()
        self._items = self.query(typed) if typed else []
        self._active = -1
        if self._items:
            self._open_popup()
        else:
            self._close_popup()

    def _open_popup(self):
        self._close_popup()
        self._popup = tk.Toplevel(self)
        self._popup.wm_overrideredirect(True)
        self._popup.configure(bg=theme.BG_CARD,
                              highlightbackground=theme.COLOR_BORDER, highlightthickness=1)
        x = self._entry.winfo_rootx()
        y = self._entry.winfo_rooty() + self._entry.winfo_height() + 2
        self._popup.geometry(f"+{x}+{y}")
        self._popup.bind("<FocusOut>", lambda e: self._close_popup())
        self._listbox = tk.Listbox(
            self._popup, font=(theme.FONT_FAMILY, 10), bg=theme.BG_CARD,
            fg=theme.TEXT_DARK, bd=0, highlightthickness=0,
            selectbackground=self.accent, selectforeground="white",
            activestyle="none", height=min(len(self._items), 8))
        self._listbox.pack(fill="both", expand=True, padx=2, pady=2)
        for i, it in enumerate(self._items):
            label = it["line1"]
            if it.get("line2"):
                label += f"   —   {it['line2']}"
            if it.get("disabled"):
                label += "   (out of stock)"
            self._listbox.insert(tk.END, label)
            if it.get("disabled"):
                self._listbox.itemconfig(i, fg=theme.COLOR_DANGER)
        self._listbox.bind("<ButtonRelease-1>", self._on_click)
        self._listbox.bind("<Motion>", self._on_motion)
        # Keep popup width aligned with the entry
        self._popup.update_idletasks()
        w = self._entry.winfo_width()
        self._popup.wm_geometry(f"{w}x{self._popup.winfo_height()}+{x}+{y}")

    def _close_popup(self):
        if self._popup is not None:
            try:
                self._popup.destroy()
            except Exception:
                pass
            self._popup = None
        self._items = []
        self._active = -1

    def _on_motion(self, e):
        idx = self._listbox.nearest(e.y)
        if idx != self._active:
            self._active = idx
            self._listbox.selection_clear(0, tk.END)
            self._listbox.selection_set(idx)

    def _on_down(self, e):
        if not self._items:
            self._refresh()
            return "break"
        if self._active < len(self._items) - 1:
            self._active += 1
            self._listbox.selection_clear(0, tk.END)
            self._listbox.selection_set(self._active)
            self._listbox.see(self._active)
        return "break"

    def _on_up(self, e):
        if self._active > 0:
            self._active -= 1
            self._listbox.selection_clear(0, tk.END)
            self._listbox.selection_set(self._active)
            self._listbox.see(self._active)
        return "break"

    def _on_enter(self, e):
        if self._popup is not None and self._active >= 0 and self._items:
            self._choose(self._active)
        return "break"

    def _on_click(self, e):
        idx = self._listbox.nearest(e.y)
        self._choose(idx)

    def _choose(self, idx):
        if 0 <= idx < len(self._items):
            item = self._items[idx]
            if item.get("disabled"):
                # Still show details but do not select for issuing
                if self.on_select:
                    self.on_select(item)
                self._close_popup()
                return
            if self.on_select:
                self.on_select(item)
            self._close_popup()

    def _redraw(self, event=None):
        c = self._canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 2 or h < 2:
            return
        c.create_arc(4, 2, 16, 14, start=90, extent=90, fill=theme.BG_PRIMARY, outline=theme.COLOR_BORDER, width=1)
        c.create_arc(w - 12, 2, w - 2, 12, start=0, extent=90, fill=theme.BG_PRIMARY, outline=theme.COLOR_BORDER, width=1)
        c.create_arc(w - 12, h - 12, w - 2, h - 2, start=270, extent=90, fill=theme.BG_PRIMARY, outline=theme.COLOR_BORDER, width=1)
        c.create_arc(4, h - 12, 16, h - 2, start=180, extent=90, fill=theme.BG_PRIMARY, outline=theme.COLOR_BORDER, width=1)
        c.create_rectangle(8, 2, w - 8, h - 2, fill=theme.BG_PRIMARY, outline=theme.BG_PRIMARY)
        c.create_rectangle(4, 7, w - 4, h - 7, fill=theme.BG_PRIMARY, outline=theme.BG_PRIMARY)
        c.create_line(4, 7, 4, h - 7, fill=theme.COLOR_BORDER, width=1)
        c.create_line(w - 4, 7, w - 4, h - 7, fill=theme.COLOR_BORDER, width=1)
        c.coords(self._win, 4, 3)
        self._content.configure(width=max(10, w - 10), height=max(4, h - 6))


class _DetailPanel(tk.Frame):
    """A professional, rounded detail card showing the selected student/book.

    Call ``.show({title, subtitle, fields:[(label,value),...], warn?})`` to
    populate, and ``.pack_forget()`` to hide.
    """

    def __init__(self, master, accent_bg, accent_border, accent_fg, icon="\u2713", **kwargs):
        super().__init__(master, bg=accent_bg, bd=1,
                         highlightbackground=accent_border, highlightthickness=1, **kwargs)
        self._accent_bg = accent_bg
        self._accent_fg = accent_fg
        self._icon = icon
        self._built = False

    def show(self, data):
        if not self._built:
            self._build()
        # Header row: icon + title + subtitle
        self._title.config(text=data.get("title", ""))
        self._subtitle.config(text=data.get("subtitle", ""))
        warn = data.get("warn", False)
        self._header.config(bg=theme.COLOR_DANGER if warn else self._accent_bg)
        self._icon_lbl.config(bg=theme.COLOR_DANGER if warn else self._accent_bg,
                              fg="white")
        self._title.config(bg=theme.COLOR_DANGER if warn else self._accent_bg,
                           fg="white")
        self._subtitle.config(bg=theme.COLOR_DANGER if warn else self._accent_bg,
                              fg="#FFFFFF" if warn else self._accent_fg)
        # Fields grid
        for w in self._grid.winfo_children():
            w.destroy()
        fields = data.get("fields", [])
        for i, (label, value) in enumerate(fields):
            r = i // 2
            c = i % 2
            lbl = tk.Label(self._grid, text=label, font=(theme.FONT_FAMILY, 8, "bold"),
                           fg=self._accent_fg, bg=self._accent_bg)
            lbl.grid(row=r * 2, column=c, sticky="w", padx=(0, 8), pady=(6, 0))
            val = tk.Label(self._grid, text=str(value), font=(theme.FONT_FAMILY, 10, "bold"),
                           fg=theme.TEXT_DARK, bg=self._accent_bg)
            val.grid(row=r * 2 + 1, column=c, sticky="w", padx=(0, 8), pady=(1, 0))
            if warn and label in ("Available",) and "OUT" in str(value):
                val.config(fg=theme.COLOR_DANGER)
        self.pack(fill="x", pady=(10, 0))

    def _build(self):
        self._header = tk.Frame(self, bg=self._accent_bg)
        self._header.pack(fill="x", padx=0, pady=0)
        self._icon_lbl = tk.Label(self._header, text=self._icon, font=(theme.FONT_FAMILY, 14, "bold"),
                                  bg=self._accent_bg, fg="white")
        self._icon_lbl.pack(side="left", padx=(12, 8), pady=8)
        text_frame = tk.Frame(self._header, bg=self._accent_bg)
        text_frame.pack(side="left", fill="x", expand=True, pady=6)
        self._title = tk.Label(text_frame, text="", font=(theme.FONT_FAMILY, 11, "bold"),
                               bg=self._accent_bg, fg="white")
        self._title.pack(anchor="w")
        self._subtitle = tk.Label(text_frame, text="", font=(theme.FONT_FAMILY, 9),
                                  bg=self._accent_bg, fg=self._accent_fg)
        self._subtitle.pack(anchor="w")
        self._grid = tk.Frame(self, bg=self._accent_bg)
        self._grid.pack(fill="x", padx=14, pady=(4, 12))
        self._grid.columnconfigure(0, weight=1)
        self._grid.columnconfigure(1, weight=1)
        self._built = True


def _set_readonly(entry, value):
    """Sets a read-only entry's text safely."""
    entry.config(state="normal")
    entry.delete(0, tk.END)
    entry.insert(0, value)
    entry.config(state="readonly")


def _simple_field(parent, label, var, col, width=30):
    """Creates a labelled read-only entry inside a grid column.

    Used by the simple Issue Book form to show auto-filled student/book
    details (name, roll, price, availability, etc.).
    """
    tk.Label(parent, text=label, font=(theme.FONT_FAMILY, 8, "bold"),
             fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).grid(
        row=0, column=col, sticky="w", padx=(0, 8))
    ent = tk.Entry(parent, textvariable=var, font=(theme.FONT_FAMILY, 10),
                   bd=1, relief="solid", state="readonly",
                   readonlybackground=theme.BG_CARD, width=width)
    ent.grid(row=1, column=col, sticky="ew", padx=(0, 8), pady=(2, 0), ipady=4)
    return ent


def _date_field(parent, label, var, col, app_parent, theme_mod):
    """Creates a labelled date entry with a calendar picker button."""
    tk.Label(parent, text=label, font=(theme.FONT_FAMILY, 8, "bold"),
             fg=theme_mod.TEXT_LIGHT, bg=theme_mod.BG_CARD).grid(
        row=0, column=col, sticky="w", padx=(0, 8) if col == 0 else 0)
    frame = tk.Frame(parent, bg=theme_mod.BG_CARD)
    padx = (0, 8) if col == 0 else 0
    frame.grid(row=1, column=col, sticky="ew", padx=padx, pady=(2, 0))
    ent = tk.Entry(frame, font=(theme_mod.FONT_FAMILY, 10), bd=1, relief="solid",
                   textvariable=var, state="readonly", readonlybackground=theme_mod.BG_CARD)
    ent.pack(side="left", fill="x", expand=True, ipady=5)
    tk.Button(frame, text="\U0001F4C5", bd=0,
              command=lambda: CalendarPicker(
                  app_parent, datetime.strptime(var.get(), "%Y-%m-%d"),
                  lambda d: var.set(d)),
              bg=theme_mod.COLOR_ACCENT, fg="white", padx=8).pack(side="right", padx=(4, 0))
    return ent


# ---------------------------------------------------------------------------
# RETURN CENTER VIEW (original implementation - DO NOT MODIFY)
# ---------------------------------------------------------------------------

def render_return_view(parent, db, on_return_complete):
    """Renders the return operations tab with a professional single-panel interface."""
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 10))
    tk.Label(title_frame, text="Return Center", font=(theme.FONT_FAMILY, 14, "bold"),
             fg=theme.TEXT_DARK, bg=theme.BG_PRIMARY).pack(side="left")
    tk.Label(title_frame, text="Process returns, track dues, and review student history",
             font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_PRIMARY).pack(
        side="left", padx=10, pady=(5, 0))

    # Scrollable content area
    canvas = tk.Canvas(parent, bg=theme.BG_PRIMARY, highlightthickness=0)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    content = tk.Frame(canvas, bg=theme.BG_PRIMARY)
    content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=content, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Two-column body: LEFT (Return + Student History), RIGHT (Due Books).
    # All sections stay visible at once — no page scrolling required.
    body = tk.Frame(content, bg=theme.BG_PRIMARY)
    body.pack(fill="both", expand=True, pady=(0, 14))
    body.columnconfigure(0, weight=1, uniform="op")
    body.columnconfigure(1, weight=1, uniform="op")
    body.rowconfigure(0, weight=1)

    left_col = tk.Frame(body, bg=theme.BG_PRIMARY)
    left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    right_col = tk.Frame(body, bg=theme.BG_PRIMARY)
    right_col.grid(row=0, column=1, sticky="nsew")

    # ============ RETURN CENTER (main panel, LEFT) ============
    return_card = Card(left_col)
    return_card.pack(fill="x", pady=(0, 14))

    _make_header_band(return_card, "\U0001F4E5", "Return Book")

    # Intro note
    tk.Label(return_card, text="Select an active transaction below and process its return. "
             "Overdue items are highlighted in red.",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="left", wraplength=440).pack(anchor="w", padx=24, pady=(2, 6))

    # Summary chips: total issued / overdue counts
    summary_frame = tk.Frame(return_card, bg=theme.BG_CARD)
    summary_frame.pack(fill="x", padx=24, pady=(0, 6))
    chip_issued = tk.Label(summary_frame, text="Issued: 0", font=(theme.FONT_FAMILY, 9, "bold"),
                           fg="white", bg=theme.COLOR_PRIMARY, padx=10, pady=4)
    chip_issued.pack(side="left", padx=(0, 6))
    chip_overdue = tk.Label(summary_frame, text="Overdue: 0", font=(theme.FONT_FAMILY, 9, "bold"),
                            fg="white", bg=theme.COLOR_DANGER, padx=10, pady=4)
    chip_overdue.pack(side="left")

    # Search bar
    r_filter_bar = tk.Frame(return_card, bg=theme.BG_CARD)
    r_filter_bar.pack(fill="x", padx=24, pady=5)
    tk.Label(r_filter_bar, text="Search by Roll / Name / Serial:",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).pack(side="left")
    ent_ret_search = tk.Entry(r_filter_bar, font=(theme.FONT_FAMILY, 9), bd=1, relief="solid")
    ent_ret_search.pack(side="left", fill="x", expand=True, padx=5, ipady=3)

    # Active issues table
    tbl_frame = tk.Frame(return_card, bg=theme.BG_CARD)
    tbl_frame.pack(fill="both", expand=True, padx=24, pady=5)
    cols = ("Tx ID", "Student Roll", "Student Name", "Book Title", "Book Serial", "Issue Date", "Due Date", "Status")
    tbl_active_issues = ttk.Treeview(tbl_frame, columns=cols, show="headings", height=8)
    for col in cols:
        tbl_active_issues.heading(col, text=col)
        tbl_active_issues.column(col, anchor="center")
    tbl_active_issues.column("Tx ID", width=45)
    tbl_active_issues.column("Student Roll", width=90)
    tbl_active_issues.column("Student Name", width=110)
    tbl_active_issues.column("Book Title", width=130)
    tbl_active_issues.column("Book Serial", width=90)
    tbl_active_issues.column("Issue Date", width=85)
    tbl_active_issues.column("Due Date", width=85)
    tbl_active_issues.column("Status", width=75)

    tbl_scroll = ttk.Scrollbar(tbl_frame, orient="vertical", command=tbl_active_issues.yview)
    tbl_active_issues.configure(yscrollcommand=tbl_scroll.set)
    tbl_scroll.pack(side="right", fill="y")
    tbl_active_issues.pack(side="left", fill="both", expand=True)

    def load_active_issues():
        search = ent_ret_search.get().strip()
        for item in tbl_active_issues.get_children():
            tbl_active_issues.delete(item)
        conn = db.get_connection()
        try:
            cursor = conn.cursor()
            query = """
                SELECT t.id, s.roll_number as sroll, s.name as sname, b.title as btitle,
                       t.book_serial, t.issue_date, t.due_date, t.status
                FROM transactions t
                JOIN students s ON t.student_id = s.student_id
                JOIN books b ON t.book_serial = b.serial_number
                WHERE t.status IN ('Issued', 'Overdue')
            """
            if search:
                query += " AND (s.roll_number LIKE ? OR s.name LIKE ? OR t.book_serial LIKE ? OR b.title LIKE ?)"
                cursor.execute(query, (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%"))
            else:
                cursor.execute(query)
            issued_count = 0
            overdue_count = 0
            for r in cursor.fetchall():
                tbl_active_issues.insert("", "end", values=(
                    r["id"], r["sroll"], r["sname"], r["btitle"], r["book_serial"],
                    r["issue_date"], r["due_date"], r["status"]
                ), tags=(("overdue",) if r["status"] == "Overdue" else ("active",)))
                issued_count += 1
                if r["status"] == "Overdue":
                    overdue_count += 1
        finally:
            conn.close()
        tbl_active_issues.tag_configure("overdue", foreground=theme.COLOR_DANGER)
        tbl_active_issues.tag_configure("active", foreground=theme.TEXT_DARK)
        chip_issued.config(text=f"Issued: {issued_count}")
        chip_overdue.config(text=f"Overdue: {overdue_count}")

    ent_ret_search.bind("<KeyRelease>", lambda e: load_active_issues())

    def handle_return_action():
        selected = tbl_active_issues.selection()
        if not selected:
            messagebox.showwarning("Selection Missing", "Please select an active transaction to return from the table.")
            return
        values = tbl_active_issues.item(selected[0], "values")
        tx_id = values[0]
        student_name = values[2]
        book_serial = values[4]
        book_title = values[3]
        due_date = values[6]
        today_str = datetime.now().strftime("%Y-%m-%d")
        if confirm_book_return(parent, student_name, book_title, book_serial, due_date, today_str):
            status, msg = db.return_book(tx_id, today_str)
            if status:
                messagebox.showinfo("Success", msg)
                load_active_issues()
                load_due_books()
                load_student_history()
                on_return_complete()
            else:
                messagebox.showerror("Error", msg)

    btn_commit_return = ModernButton(
        return_card, text="\u21A9\uFE0F Process Return of Selected Book",
        bg_color=theme.COLOR_SUCCESS, command=handle_return_action
    )
    btn_commit_return.pack(fill="x", padx=24, pady=(5, 14))

    # ============ DUE BOOKS (RIGHT) ============
    due_card = Card(right_col)
    due_card.pack(fill="x", pady=(0, 14))

    _make_header_band(due_card, "\u23F0", "Due Books")

    tk.Label(due_card, text="Books that are overdue or due soon, sorted by due date.",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD,
             justify="left", wraplength=440).pack(anchor="w", padx=24, pady=(2, 6))

    due_frame = tk.Frame(due_card, bg=theme.BG_CARD)
    due_frame.pack(fill="both", expand=True, padx=24, pady=5)
    due_cols = ("Student Name", "Book Title", "Due Date", "Days Left", "Status")
    tbl_due = ttk.Treeview(due_frame, columns=due_cols, show="headings", height=6)
    for col in due_cols:
        tbl_due.heading(col, text=col)
        tbl_due.column(col, anchor="center")
    tbl_due.column("Student Name", width=130)
    tbl_due.column("Book Title", width=160)
    tbl_due.column("Due Date", width=100)
    tbl_due.column("Days Left", width=80)
    tbl_due.column("Status", width=90)
    due_scroll = ttk.Scrollbar(due_frame, orient="vertical", command=tbl_due.yview)
    tbl_due.configure(yscrollcommand=due_scroll.set)
    due_scroll.pack(side="right", fill="y")
    tbl_due.pack(side="left", fill="both", expand=True)

    def load_due_books():
        for item in tbl_due.get_children():
            tbl_due.delete(item)
        conn = db.get_connection()
        try:
            rows = conn.execute("""
                SELECT s.name as sname, b.title as btitle, t.due_date, t.status
                FROM transactions t
                JOIN students s ON t.student_id = s.student_id
                JOIN books b ON t.book_serial = b.serial_number
                WHERE t.status IN ('Issued', 'Overdue')
                ORDER BY t.due_date ASC
                LIMIT 50
            """).fetchall()
            today = datetime.now().date()
            for r in rows:
                try:
                    due = datetime.strptime(r["due_date"], "%Y-%m-%d").date()
                    days_left = (due - today).days
                except (ValueError, TypeError):
                    days_left = 0
                days_text = f"{days_left}" if days_left >= 0 else f"{abs(days_left)} (late)"
                tag = "overdue" if r["status"] == "Overdue" or days_left < 0 else "active"
                tbl_due.insert("", "end", values=(
                    r["sname"], r["btitle"], r["due_date"], days_text, r["status"]
                ), tags=(tag,))
        finally:
            conn.close()
        tbl_due.tag_configure("overdue", foreground=theme.COLOR_DANGER)
        tbl_due.tag_configure("active", foreground=theme.TEXT_DARK)

    # ============ STUDENTS HISTORY (LEFT, below Return) ============
    hist_card = Card(left_col)
    hist_card.pack(fill="x", pady=(0, 14))

    _make_header_band(hist_card, "\U0001F4DA", "Students History")

    hist_filter = tk.Frame(hist_card, bg=theme.BG_CARD)
    hist_filter.pack(fill="x", padx=24, pady=5)
    tk.Label(hist_filter, text="Student Roll:",
             font=(theme.FONT_FAMILY, 9), fg=theme.TEXT_LIGHT, bg=theme.BG_CARD).pack(side="left")
    ent_hist_search = tk.Entry(hist_filter, font=(theme.FONT_FAMILY, 9), bd=1, relief="solid")
    ent_hist_search.pack(side="left", fill="x", expand=True, padx=5, ipady=3)

    hist_frame = tk.Frame(hist_card, bg=theme.BG_CARD)
    hist_frame.pack(fill="both", expand=True, padx=24, pady=5)
    hist_cols = ("Book Title", "Issue Date", "Due Date", "Return Date", "Status")
    tbl_history = ttk.Treeview(hist_frame, columns=hist_cols, show="headings", height=10)
    for col in hist_cols:
        tbl_history.heading(col, text=col)
        tbl_history.column(col, anchor="center")
    tbl_history.column("Book Title", width=160)
    tbl_history.column("Issue Date", width=100)
    tbl_history.column("Due Date", width=100)
    tbl_history.column("Return Date", width=100)
    tbl_history.column("Status", width=90)
    hist_scroll = ttk.Scrollbar(hist_frame, orient="vertical", command=tbl_history.yview)
    tbl_history.configure(yscrollcommand=hist_scroll.set)
    hist_scroll.pack(side="right", fill="y")
    tbl_history.pack(side="left", fill="both", expand=True)

    def load_student_history():
        roll = ent_hist_search.get().strip()
        for item in tbl_history.get_children():
            tbl_history.delete(item)
        if not roll:
            return
        conn = db.get_connection()
        try:
            rows = conn.execute("""
                SELECT b.title as btitle, t.issue_date, t.due_date, t.return_date, t.status
                FROM transactions t
                JOIN students s ON t.student_id = s.student_id
                JOIN books b ON t.book_serial = b.serial_number
                WHERE s.roll_number LIKE ?
                ORDER BY t.id DESC
                LIMIT 50
            """, (f"%{roll}%",)).fetchall()
            for r in rows:
                ret = r["return_date"] if r["return_date"] else "\u2014"
                tag = "overdue" if r["status"] == "Overdue" else "active"
                tbl_history.insert("", "end", values=(
                    r["btitle"], r["issue_date"], r["due_date"], ret, r["status"]
                ), tags=(tag,))
        finally:
            conn.close()
        tbl_history.tag_configure("overdue", foreground=theme.COLOR_DANGER)
        tbl_history.tag_configure("active", foreground=theme.TEXT_DARK)

    ent_hist_search.bind("<KeyRelease>", lambda e: load_student_history())

    # Initial loads
    load_active_issues()
    load_due_books()
    load_student_history()


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def render_operations_tab(parent, db, sub_key, on_issue_complete, on_return_complete):
    """
    Dispatches to the Issue Book form or the Return Center based on `sub_key`.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        sub_key: "issue" or "return"
        on_issue_complete: Callback when book is issued
        on_return_complete: Callback when book is returned
    """
    if sub_key == "issue":
        render_issue_view(parent, db, on_issue_complete)
    else:
        render_return_view(parent, db, on_return_complete)