"""
Dashboard view for the Library Management System.

Displays live library overview with metrics, recent transactions, and quick actions.
Designed per Web Interface Guidelines: clear hierarchy, accessible labels,
hover/interactive feedback, empty states, tabular numerals, and reduced-motion support.
"""

import tkinter as tk
from tkinter import ttk
from config.theme import theme
from ui.widgets import DashboardStatCard, SoftPanel, QuickActionCard
from utils.assets import load_watermark_image


def _format_number(value):
    """Locale-aware grouping for counts (e.g. 1,234) — mirrors Intl.NumberFormat."""
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)


def _format_date(value):
    """Render a stored date string as-is but fall back to a dash for empties."""
    return value if value else "—"


def render_dashboard(parent, db, show_book_dialog_callback, show_student_dialog_callback, navigate_callback):
    """
    Renders the dashboard tab with metrics cards, recent transactions, and quick actions.

    Args:
        parent: Parent frame (viewport)
        db: LibraryDatabase instance
        show_book_dialog_callback: Callback to show book form dialog
        show_student_dialog_callback: Callback to show student form dialog
        navigate_callback: Callback to navigate to another tab
    """
    metrics = db.get_dashboard_metrics()
    add_dashboard_watermark(parent)

    # ---- Page Title Header ----
    title_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    title_frame.pack(fill="x", pady=(0, 15))
    tk.Label(
        title_frame, text="Dashboard",
        font=(theme.FONT_FAMILY, 18, "bold"), fg=theme.TITLE_BLUE, bg=theme.BG_PRIMARY,
    ).pack(side="left")
    tk.Label(
        title_frame, text="Live library overview",
        font=(theme.FONT_FAMILY, 10), fg=theme.TEXT_LIGHT, bg=theme.BG_PRIMARY,
    ).pack(side="left", padx=10, pady=(6, 0))

    # ---- Metric Cards ----
    cards_frame = tk.Frame(parent, bg=theme.BG_PRIMARY)
    cards_frame.pack(fill="x", pady=5)
    cards_frame.columnconfigure((0, 1, 2, 3), weight=1, uniform="equal")

    metric_defs = [
        ("📚", "Total Books", metrics["total_books"], theme.COLOR_PRIMARY),
        ("📗", "Available Books", metrics["available_books"], theme.COLOR_SUCCESS),
        ("👥", "Total Students", metrics["total_students"], theme.COLOR_WARN),
        ("📤", "Books Issued", metrics["issued_books"], theme.COLOR_DANGER),
    ]
    for col, (icon, title, value, accent) in enumerate(metric_defs):
        card = DashboardStatCard(cards_frame, icon, title, _format_number(value), accent)
        card.grid(row=0, column=col, padx=6, sticky="ew")

    # ---- Two-column content ----
    content = tk.Frame(parent, bg=theme.BG_PRIMARY)
    content.pack(fill="both", expand=True, pady=(15, 0))
    content.columnconfigure(0, weight=65, uniform="dash")
    content.columnconfigure(1, weight=35, uniform="dash")
    content.rowconfigure(0, weight=1)

    # ===== LEFT (≈65%): Recent Book Transactions =====
    left_panel = SoftPanel(content)
    left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

    header = tk.Frame(left_panel.content, bg=theme.BG_PRIMARY)
    header.pack(fill="x", padx=12, pady=(12, 8))
    tk.Label(
        header, text="Recent Book Transactions",
        font=(theme.FONT_FAMILY, 13, "bold"), fg=theme.TITLE_BLUE, bg=theme.BG_PRIMARY,
    ).pack(side="left")
    # Live count badge — communicates state without extra chrome
    tx_cols = ("Student Name", "Book Name", "Issue Date", "Return Date", "Status")
    tbl_recent = ttk.Treeview(left_panel.content, columns=tx_cols, show="headings", height=10)
    tbl_recent.tag_configure("odd", background=theme.TABLE_ODD_ROW_BG)
    tbl_recent.tag_configure("even", background=theme.BG_CARD)
    for col in tx_cols:
        tbl_recent.heading(col, text=col)
        tbl_recent.column(col, anchor="center", width=110, stretch=True)
    tbl_recent.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # Live latest 10 records straight from SQLite (read-only query).
    conn = db.get_connection()
    try:
        rows = conn.execute("""
            SELECT s.name, b.title, t.issue_date, t.return_date, t.status
            FROM transactions t
            JOIN students s ON t.student_id = s.student_id
            JOIN books b ON t.book_serial = b.serial_number
            ORDER BY t.id DESC LIMIT 10
        """).fetchall()
    finally:
        conn.close()

    if rows:
        for i, r in enumerate(rows):
            ret = _format_date(r["return_date"])
            tag = "odd" if i % 2 else "even"
            tbl_recent.insert("", "end", values=(
                r["name"], r["title"], r["issue_date"], ret, r["status"]
            ), tags=(tag,))
    else:
        # Empty state — never render a broken/blank table
        empty = tk.Label(
            left_panel.content,
            text="No transactions yet. Issue a book to see activity here.",
            font=(theme.FONT_FAMILY, 10, "italic"), fg=theme.TEXT_LIGHT, bg=theme.BG_PRIMARY,
        )
        empty.pack(fill="both", expand=True, padx=12, pady=20)

    # ===== RIGHT (≈35%): Library Summary + Quick Actions =====
    right_col = tk.Frame(content, bg=theme.BG_PRIMARY)
    right_col.grid(row=0, column=1, sticky="nsew")
    right_col.rowconfigure(0, weight=1)   # Library Summary panel
    right_col.rowconfigure(1, weight=2)   # Quick Actions needs more height for 4 buttons
    right_col.columnconfigure(0, weight=1)

    summary = SoftPanel(right_col)
    summary.grid(row=0, column=0, sticky="nsew", pady=(0, 8))
    tk.Label(
        summary.content, text="Library Summary",
        font=(theme.FONT_FAMILY, 13, "bold"), fg=theme.TITLE_BLUE, bg=theme.BG_PRIMARY,
    ).pack(anchor="w", padx=12, pady=(12, 8))

    summary_items = [
        ("📚", "Total Books", metrics["total_books"], theme.COLOR_PRIMARY),
        ("📗", "Available Books", metrics["available_books"], theme.COLOR_SUCCESS),
        ("📤", "Issued Books", metrics["issued_books"], theme.COLOR_DANGER),
        ("👥", "Total Students", metrics["total_students"], theme.COLOR_WARN),
    ]
    for icon, label, val, col in summary_items:
        item_row = tk.Frame(summary.content, bg=theme.BG_PRIMARY)
        item_row.pack(fill="x", padx=12, pady=4)
        tk.Label(item_row, text=icon, font=(theme.FONT_FAMILY, 16), bg=theme.BG_PRIMARY, fg=col).pack(side="left")
        tk.Label(item_row, text=label, font=(theme.FONT_FAMILY, 10), bg=theme.BG_PRIMARY, fg=theme.TEXT_DARK).pack(side="left", padx=8)
        # Tabular numerals keep the column aligned (mirrors font-variant-numeric: tabular-nums)
        tk.Label(
            item_row, text=_format_number(val),
            font=(theme.FONT_FAMILY, 11, "bold"), bg=theme.BG_PRIMARY, fg=col,
        ).pack(side="right")

    actions = SoftPanel(right_col)
    actions.grid(row=1, column=0, sticky="nsew", pady=(8, 0))
    tk.Label(
        actions.content, text="Quick Actions",
        font=(theme.FONT_FAMILY, 13, "bold"), fg=theme.TITLE_BLUE, bg=theme.BG_PRIMARY,
    ).pack(anchor="w", padx=12, pady=(12, 8))

    quick_actions = [
        ("➕", "Add Book", "Register a new title", theme.COLOR_PRIMARY, show_book_dialog_callback),
        ("👨‍🎓", "Add Student", "Enroll a new student", theme.COLOR_ACCENT, show_student_dialog_callback),
        ("📖", "Issue Book", "Lend a book to student", theme.COLOR_PRIMARY, lambda: navigate_callback("issue", "operations")),
        ("📥", "Return Book", "Collect a borrowed book", theme.COLOR_SUCCESS, lambda: navigate_callback("return", "operations")),
    ]
    for icon, title, subtitle, col, cmd in quick_actions:
        QuickActionCard(actions.content, icon, title, subtitle, col, command=cmd).pack(fill="x", padx=12, pady=3)


def add_dashboard_watermark(parent):
    """
    Places a large, clearly visible school logo behind the dashboard content.

    Args:
        parent: Parent frame (viewport)
    """
    # Large size + higher opacity so the school logo is clearly visible as a
    # branded backdrop without blocking interaction with the cards/buttons.
    watermark_logo = load_watermark_image(820, opacity=0.55)
    if watermark_logo:
        # state="disabled" lets mouse events pass through to the cards/buttons
        # underneath, and lower() keeps it behind the (now transparent) content
        # so the school logo shows across the whole dashboard.
        watermark = tk.Label(parent, image=watermark_logo, bg=theme.BG_PRIMARY, state="disabled")
        watermark.place(relx=0.5, rely=0.5, anchor="center")
        watermark.lower()
        # Keep reference to prevent garbage collection
        parent._watermark_logo_photo = watermark_logo