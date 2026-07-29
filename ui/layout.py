"""
Layout and structure for the Library Management System.

Handles header construction with gradient, sidebar navigation, and viewport setup.
"""

import tkinter as tk
from datetime import datetime
from tkinter import font as tkfont
from config.theme import theme, FONT_FAMILY, SB_WIDTH, hex_to_rgb
from config.constants import app_asset_path
from ui.widgets import SidebarButton

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


def load_logo(max_size, faded=False):
    """
    Loads pre-sized PNG logo assets using standard Tkinter or PIL.

    Args:
        max_size: Maximum dimension for the logo
        faded: Whether to load the watermark (faded) version

    Returns:
        PhotoImage or None if file not found
    """
    filename = "school_logo_watermark.png" if faded else "school_logo.png"
    logo_path = app_asset_path(filename)

    import os
    if not os.path.exists(logo_path):
        return None

    try:
        if PIL_AVAILABLE:
            from PIL import Image, ImageTk
            img = Image.open(logo_path).convert("RGBA")
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        return tk.PhotoImage(file=logo_path)
    except Exception:
        return None


def load_watermark_image(max_size):
    """
    Returns a large, low-opacity school logo PhotoImage used as background watermark.

    Args:
        max_size: Maximum dimension for the logo

    Returns:
        PhotoImage or None if file not found or PIL unavailable
    """
    logo_path = app_asset_path("school_logo_watermark.png")

    import os
    if not os.path.exists(logo_path):
        return None

    try:
        if PIL_AVAILABLE:
            from PIL import Image, ImageTk
            img = Image.open(logo_path).convert("RGBA")
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            img.putalpha(int(255 * 0.20))
            return ImageTk.PhotoImage(img)
        return tk.PhotoImage(file=logo_path)
    except Exception:
        return None


def text_width(text, font_spec):
    """
    Approximates rendered text width for placing decorative lines.

    Args:
        text: The text to measure
        font_spec: Font specification tuple

    Returns:
        Estimated width in pixels
    """
    try:
        return tkfont.Font(font=font_spec).measure(text)
    except Exception:
        return len(text) * 8


def build_header(parent):
    """
    Constructs the application header with gradient, logo, title, and live clock.

    Args:
        parent: Parent widget (usually the root window)

    Returns:
        tuple: (header_frame, header_canvas, internal state dict for clock updates)
    """
    top_bar = tk.Frame(parent, bg=theme.HEADER_TOP, height=100)
    top_bar.pack(side="top", fill="x")
    top_bar.pack_propagate(False)

    header_canvas = tk.Canvas(top_bar, bg=theme.HEADER_TOP, highlightthickness=0)
    header_canvas.pack(fill="both", expand=True)

    # Logo and time/date IDs for updating
    state = {
        "logo_photo": load_logo(76),
        "time_id": None,
        "date_id": None,
        "last_size": (0, 0),
    }

    def draw_header(event=None):
        """Redraws the header when resized."""
        canvas = header_canvas
        canvas.delete("all")

        w = canvas.winfo_width()
        h = canvas.winfo_height()
        if w < 2 or h < 2:
            parent.after(50, draw_header)
            return

        # Keep the header ~14% of the application height (minimum 90px).
        target_h = max(90, int(parent.winfo_height() * 0.14))
        if top_bar.winfo_height() != target_h:
            top_bar.configure(height=target_h)
            h = target_h
            canvas.configure(height=target_h)

        # --- Vertical blue gradient: dark blue -> royal blue ---
        top_color = hex_to_rgb(theme.HEADER_TOP)
        bot_color = hex_to_rgb(theme.HEADER_BOT)
        steps = max(h, 1)
        for i in range(steps):
            t = i / float(steps)
            r = int(top_color[0] + (bot_color[0] - top_color[0]) * t)
            g = int(top_color[1] + (bot_color[1] - top_color[1]) * t)
            b = int(top_color[2] + (bot_color[2] - top_color[2]) * t)
            canvas.create_line(0, i, w, i, fill="#%02X%02X%02X" % (r, g, b), width=1)

        # --- LEFT: circular logo badge with padding ---
        logo_d = min(int(h * 0.62), 96)
        # Position so the badge is fully visible: center = radius + left padding
        logo_x = logo_d // 2 + 12
        logo_y = h // 2
        canvas.create_oval(
            logo_x - logo_d // 2, logo_y - logo_d // 2,
            logo_x + logo_d // 2, logo_y + logo_d // 2,
            fill="white", outline="#FFFFFF", width=0
        )
        if state["logo_photo"]:
            canvas.create_image(logo_x, logo_y, image=state["logo_photo"])

        # --- CENTER: title + subtitle with flanking decorative lines ---
        cx = w // 2
        canvas.create_text(cx, int(h * 0.36), text="Muslim Model School Library",
                           font=(FONT_FAMILY, 34, "bold"), fill="white", anchor="center")

        sub_text = "Modern Education with Moral Education"
        sub_font = (FONT_FAMILY, 15)
        sub_y = int(h * 0.70)
        sub_w = text_width(sub_text, sub_font)
        gap = 14
        line_len = max(30, min(120, int(w * 0.10)))
        canvas.create_line(cx - sub_w // 2 - gap - line_len, sub_y,
                           cx - sub_w // 2 - gap, sub_y, fill="#FFFFFF", width=1)
        canvas.create_line(cx + sub_w // 2 + gap, sub_y,
                           cx + sub_w // 2 + gap + line_len, sub_y, fill="#FFFFFF", width=1)
        canvas.create_text(cx, sub_y, text=sub_text, font=sub_font,
                           fill=theme.HEADER_SUBTITLE, anchor="center")

        # --- RIGHT: date + live time, vertically stacked, right aligned ---
        rx = w - 24
        now = datetime.now()
        state["date_id"] = canvas.create_text(
            rx, int(h * 0.36), text="\U0001F4C5  " + now.strftime("%A, %d %b %Y"),
            font=(FONT_FAMILY, 13, "bold"), fill="white", anchor="e")
        state["time_id"] = canvas.create_text(
            rx, int(h * 0.64), text="\U0001F552  " + now.strftime("%I:%M:%S %p"),
            font=(FONT_FAMILY, 13, "bold"), fill="white", anchor="e")

    header_canvas.bind("<Configure>", draw_header)
    draw_header()

    # Subtle accent divider
    tk.Frame(parent, bg=theme.ACCENT_DIVIDER, height=3).pack(side="top", fill="x")

    return top_bar, header_canvas, state


def update_header_clock(parent, state):
    """
    Refreshes the live date/time text drawn on the header canvas.

    Args:
        parent: Root window
        state: Header state dict from build_header()
    """
    now = datetime.now()
    canvas = parent.header_canvas
    if state["time_id"] is not None:
        try:
            canvas.itemconfig(state["time_id"],
                            text="\U0001F552  " + now.strftime("%I:%M:%S %p"))
            canvas.itemconfig(state["date_id"],
                            text="\U0001F4C5  " + now.strftime("%A, %d %b %Y"))
        except tk.TclError:
            pass
    parent.after(1000, update_header_clock, parent, state)


def build_sidebar(parent, nav_callbacks, theme_callbacks=None):
    """
    Constructs the dark sidebar with navigation buttons and branding.

    Args:
        parent: Parent widget (main_container)
        nav_callbacks: Dict mapping nav_key to callback functions
        theme_callbacks: Optional dict mapping theme name to callback functions

    Returns:
        tuple: (sidebar_frame, nav_buttons_dict)
    """
    side_nav = tk.Frame(parent, bg=theme.SB_BG, width=SB_WIDTH)
    side_nav.pack(side="left", fill="y")
    side_nav.pack_propagate(False)

    # --- Branding / logo area ---
    logo_area = tk.Frame(side_nav, bg=theme.SB_BG)
    logo_area.pack(fill="x", pady=(24, 8), padx=10)

    sidebar_logo = load_logo(60)
    if sidebar_logo:
        tk.Label(logo_area, image=sidebar_logo, bg=theme.SB_BG).pack(pady=(0, 10))
        # Keep reference to prevent garbage collection
        logo_area._logo_photo = sidebar_logo

    tk.Label(logo_area, text="LIBRARY", font=(FONT_FAMILY, 17, "bold"),
             fg="white", bg=theme.SB_BG).pack()
    tk.Label(logo_area, text="Management System", font=(FONT_FAMILY, 10),
             fg=theme.SB_SECONDARY, bg=theme.SB_BG).pack(pady=(2, 0))

    # --- Navigation section ---
    nav_section = tk.Frame(side_nav, bg=theme.SB_BG)
    nav_section.pack(fill="x", padx=12, pady=(14, 0))

    nav_buttons = {}
    nav_defs = [
        ("dashboard", "🏠", "Dashboard"),
        ("books", "📚", "Books"),
        ("students", "👨‍🎓", "Students"),
        ("issue", "📖", "Issue Book"),
        ("return", "📥", "Return Book"),
        ("history", "🕒", "History"),
        ("settings", "⚙️", "Settings"),
    ]

    for key, icon, label in nav_defs:
        callback = nav_callbacks.get(key)
        if callback:
            btn = SidebarButton(nav_section, icon, label, key, callback)
            btn.pack(fill="x", pady=4)
            nav_buttons[key] = btn

    # --- Bottom Exit button (pinned) ---
    bottom_area = tk.Frame(side_nav, bg=theme.SB_BG)
    bottom_area.pack(side="bottom", fill="x", padx=12, pady=14)
    exit_callback = nav_callbacks.get("exit")
    if exit_callback:
        exit_btn = SidebarButton(
            bottom_area, "🚪", "Exit", "exit", exit_callback, is_exit=True
        )
        exit_btn.pack(fill="x", pady=4)
        nav_buttons["exit"] = exit_btn

    return side_nav, nav_buttons


def build_main_container(parent):
    """
    Constructs the main layout container (sidebar + viewport).

    Args:
        parent: Parent widget (root window)

    Returns:
        tuple: (main_container_frame, viewport_frame)
    """
    main_container = tk.Frame(parent, bg=theme.BG_PRIMARY)
    main_container.pack(side="bottom", fill="both", expand=True)

    viewport = tk.Frame(main_container, bg=theme.BG_PRIMARY)
    viewport.pack(side="right", fill="both", expand=True, padx=15, pady=15)

    return main_container, viewport