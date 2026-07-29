"""
Reusable UI widgets for the Library Management System.

Contains all custom widget components used throughout the application:
- ModernButton: Flat design button with hover effects
- Card: Stylized panel wrapper
- MetricCard: Dashboard metric display card
- DashboardStatCard: Modern animated stat card
- SoftPanel: Rounded panel with shadow
- FormField: Combined label + entry field
- SearchBox: Modern search input with icon
- SidebarButton: Navigation button for sidebar
"""

import tkinter as tk
from config.theme import theme


class ModernButton(tk.Button):
    """Clean custom button implementing flat state change design styling."""

    def __init__(self, master, text, bg_color=theme.COLOR_PRIMARY, fg_color="white", command=None, **kwargs):
        super().__init__(
            master, text=text, bg=bg_color, fg=fg_color, relief="flat", bd=0,
            activebackground=theme.COLOR_ACCENT, activeforeground="white",
            font=(theme.FONT_FAMILY, 10, "bold"), cursor="hand2", padx=15, pady=8, command=command, **kwargs
        )
        self.bind("<Enter>", lambda e: self.configure(bg=self.lighten_color(bg_color)))
        self.bind("<Leave>", lambda e: self.configure(bg=bg_color))

    def lighten_color(self, hex_color):
        """Provides dynamic hover interaction lighting effect."""
        if hex_color in (theme.COLOR_PRIMARY, theme.COLOR_ACCENT):
            return theme.BTN_HOVER
        if hex_color == theme.COLOR_DANGER:
            return theme.BTN_HOVER_DANGER
        if hex_color == theme.TEXT_LIGHT:
            return theme.BTN_HOVER_MUTED
        return hex_color


class Card(tk.Frame):
    """Stylized panel card wrapper with custom modern borders."""

    def __init__(self, master, padding=15, **kwargs):
        super().__init__(master, bg=theme.BG_CARD, bd=1, highlightbackground=theme.COLOR_BORDER, highlightthickness=1, **kwargs)
        self.pack_propagate(True)


class MetricCard(Card):
    """Highly polished dashboard metric container display card."""

    def __init__(self, master, label, value, color_tag, **kwargs):
        super().__init__(master, **kwargs)

        card_bg = theme.SOFT_BACKGROUNDS.get(color_tag, theme.BG_CARD)
        self.configure(bg=card_bg, highlightbackground=theme.CARD_BORDER)

        self.canvas_indicator = tk.Canvas(self, width=8, height=60, bg=color_tag, bd=0, highlightthickness=0)
        self.canvas_indicator.pack(side="left", fill="y", padx=(0, 10))

        self.info_frame = tk.Frame(self, bg=card_bg)
        self.info_frame.pack(side="left", fill="both", expand=True, pady=8)

        self.lbl_value = tk.Label(self.info_frame, text=value, font=(theme.FONT_FAMILY, 20, "bold"), fg=color_tag, bg=card_bg)
        self.lbl_value.pack(anchor="w")

        self.lbl_tag = tk.Label(self.info_frame, text=label, font=(theme.FONT_FAMILY, 10, "bold"), fg=theme.TEXT_DARK, bg=card_bg)
        self.lbl_tag.pack(anchor="w", pady=(2, 0))

    def update_val(self, val):
        self.lbl_value.config(text=str(val))


class DashboardStatCard(tk.Frame):
    """Modern dashboard statistic card: a white rounded surface with a soft
    shadow, a large accent icon on the left, a big bold number and a gray
    title. Values are supplied live from the SQLite metrics dict."""

    def __init__(self, master, icon, title, value, accent, **kwargs):
        super().__init__(master, bg=theme.BG_PRIMARY, height=120, **kwargs)
        self.accent = accent
        self._fill = theme.BG_PRIMARY
        self._anim_token = 0

        self.canvas = tk.Canvas(self, bg=theme.BG_PRIMARY, highlightthickness=0)
        self.canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.canvas.bind("<Configure>", self._redraw)

        # Horizontal layout: large accent icon on the LEFT, heading pushed up
        # and to the right of the icon, and the big number just below the
        # heading (also right of the icon) so the watermark never hides them.
        self.icon_lbl = tk.Label(self, text=icon, font=(theme.FONT_FAMILY, 26), bg=theme.BG_PRIMARY, fg=accent)
        self.icon_lbl.place(relx=0.12, rely=0.5, anchor="center")

        self.title_lbl = tk.Label(self, text=title, font=(theme.FONT_FAMILY, 9, "bold"), bg=theme.BG_PRIMARY, fg=theme.TITLE_GRAY)
        self.title_lbl.place(relx=0.32, y=4, anchor="nw")

        self.num_lbl = tk.Label(self, text=str(value), font=(theme.FONT_FAMILY, 22, "bold"), bg=theme.BG_PRIMARY, fg=accent)
        self.num_lbl.place(relx=0.32, y=44, anchor="nw")

        self._fade_in()

    def update_val(self, val):
        self.num_lbl.config(text=str(val))

    def _fade_in(self, step=0, steps=10):
        """Lightweight fade-in: interpolates the card surface from the page
        background to white so the cards appear smoothly on load."""
        t = step / float(steps)
        start = self._hex_to_rgb(theme.BG_PRIMARY)
        end = self._hex_to_rgb(theme.BG_PRIMARY)
        r = int(start[0] + (end[0] - start[0]) * t)
        g = int(start[1] + (end[1] - start[1]) * t)
        b = int(start[2] + (end[2] - start[2]) * t)
        self._fill = "#%02X%02X%02X" % (r, g, b)
        self._redraw()
        if step < steps:
            self.after(15, self._fade_in, step + 1)

    def _redraw(self, event=None):
        self.canvas.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 2 or h < 2:
            return
        # Soft shadow (offset rounded rectangle, light gray)
        self._round_rect(4, 6, w - 4, h - 2, 16, theme.SHADOW)
        # White card surface on top
        self._round_rect(4, 2, w - 4, h - 6, 16, self._fill)
        # Keep overlay labels blended with the current surface colour
        for lbl in (self.icon_lbl, self.num_lbl, self.title_lbl):
            lbl.config(bg=self._fill)

    def _round_rect(self, x1, y1, x2, y2, r, fill):
        self.canvas.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)

    @staticmethod
    def _hex_to_rgb(h):
        return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))


class QuickActionCard(tk.Frame):
    """Premium quick-action card for the dashboard: a white rounded surface
    with a soft shadow, a circular colored icon badge on the left, a bold
    title + muted subtitle in the middle, and a chevron on the right. Hovering
    lifts the card (subtle background tint + accent border glow)."""

    def __init__(self, master, icon, title, subtitle, accent, command=None, **kwargs):
        super().__init__(master, bg=theme.BG_CARD, height=50, **kwargs)
        self.accent = accent
        self.command = command
        self._hover = False

        self.canvas = tk.Canvas(self, bg=theme.BG_CARD, highlightthickness=0)
        self.canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.canvas.bind("<Configure>", self._redraw)

        # Circular icon badge (left)
        self.badge = tk.Label(self, text=icon, font=(theme.FONT_FAMILY, 16), bg=accent, fg="white")
        self.badge.place(relx=0.0, x=12, rely=0.5, anchor="w")
        self.badge.bind("<Configure>", self._draw_badge)

        # Title (bold) only — subtitle removed for a cleaner compact look
        self.title_lbl = tk.Label(self, text=title, font=(theme.FONT_FAMILY, 11, "bold"), bg=theme.BG_CARD, fg=theme.TEXT_DARK)
        self.title_lbl.place(x=52, rely=0.5, anchor="w")

        # Chevron (right)
        self.chevron = tk.Label(self, text="›", font=(theme.FONT_FAMILY, 22, "bold"), bg=theme.BG_CARD, fg=accent)
        self.chevron.place(relx=1.0, x=-16, rely=0.5, anchor="e")

        for w in (self, self.canvas, self.badge, self.title_lbl, self.chevron):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            if command:
                w.bind("<Button-1>", lambda e: command())

    def _draw_badge(self, event=None):
        """Clip the icon label into a circular badge using a canvas overlay."""
        size = 40
        self.badge.place(width=size, height=size)
        self.badge.config(wraplength=size)

    def _on_enter(self, event=None):
        self._hover = True
        self._redraw()

    def _on_leave(self, event=None):
        self._hover = False
        self._redraw()

    def _redraw(self, event=None):
        self.canvas.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 2 or h < 2:
            return
        # Soft shadow
        self._round_rect(4, 4, w - 4, h - 2, 14, theme.SHADOW)
        # Card surface (tinted on hover)
        surface = theme.HOVER_SURFACE if self._hover else theme.BG_CARD
        self._round_rect(4, 2, w - 4, h - 4, 14, surface)
        # Accent border glow on hover
        if self._hover:
            self._round_rect_outline(4, 2, w - 4, h - 4, 14, self.accent)
        for lbl in (self.title_lbl, self.chevron):
            lbl.config(bg=surface)
        self.badge.config(bg=self.accent)

    def _round_rect(self, x1, y1, x2, y2, r, fill):
        self.canvas.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)

    def _round_rect_outline(self, x1, y1, x2, y2, r, outline):
        self.canvas.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, outline=outline, width=2)
        self.canvas.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, outline=outline, width=2)
        self.canvas.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, outline=outline, width=2)
        self.canvas.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, outline=outline, width=2)
        self.canvas.create_line(x1 + r, y1, x2 - r, y1, fill=outline, width=2)
        self.canvas.create_line(x1 + r, y2, x2 - r, y2, fill=outline, width=2)
        self.canvas.create_line(x1, y1 + r, x1, y2 - r, fill=outline, width=2)
        self.canvas.create_line(x2, y1 + r, x2, y2 - r, fill=outline, width=2)


class SoftPanel(tk.Frame):
    """Reusable white rounded panel with a soft shadow, used for the
    dashboard content cards. Children should be packed into ``self.content``."""

    def __init__(self, master, **kwargs):
        super().__init__(master, bg=theme.BG_PRIMARY, **kwargs)
        self._canvas = tk.Canvas(self, bg=theme.BG_PRIMARY, highlightthickness=0)
        self._canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._canvas.bind("<Configure>", self._redraw)
        self.content = tk.Frame(self, bg=theme.BG_PRIMARY)
        self.content.pack(fill="both", expand=True, padx=4, pady=4)

    def _redraw(self, event=None):
        c = self._canvas
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 2 or h < 2:
            return
        self._round_rect(4, 6, w - 4, h - 2, 14, theme.SHADOW)  # soft shadow
        self._round_rect(4, 2, w - 4, h - 6, 14, theme.BG_PRIMARY)  # transparent surface

    def _round_rect(self, x1, y1, x2, y2, r, fill):
        self._canvas.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, fill=fill, outline=fill)
        self._canvas.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, fill=fill, outline=fill)
        self._canvas.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, fill=fill, outline=fill)
        self._canvas.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, fill=fill, outline=fill)
        self._canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
        self._canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)


class FormField:
    """Combines high-contrast styling with layout mapping for streamlined form inputs."""

    def __init__(self, master, label_text, is_password=False, default_val=""):
        self.frame = tk.Frame(master, bg=theme.BG_CARD)
        self.frame.pack(fill="x", pady=6)

        self.label = tk.Label(self.frame, text=label_text, font=(theme.FONT_FAMILY, 9, "bold"), fg=theme.TEXT_DARK, bg=theme.BG_CARD)
        self.label.pack(anchor="w", pady=(0, 2))

        self.entry = tk.Entry(
            self.frame, font=(theme.FONT_FAMILY, 10), bg=theme.BG_PRIMARY, fg=theme.TEXT_DARK,
            bd=1, relief="solid", highlightthickness=0, insertbackground=theme.TEXT_DARK
        )
        self.entry.pack(fill="x", ipady=6)
        if default_val:
            self.entry.insert(0, default_val)
        if is_password:
            self.entry.config(show="*")

    def get(self):
        return self.entry.get().strip()

    def set(self, val):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(val))

    def clear(self):
        self.entry.delete(0, tk.END)


class SearchBox(tk.Frame):
    """Modern rounded search field with a magnifier icon and placeholder text.

    Behaves like an Entry: call ``.get()`` to read the (stripped) query and pass
    ``on_search`` to be notified on every keystroke. Purely a UI component.
    """

    def __init__(self, master, placeholder="Search...", on_search=None, bg=theme.BG_PRIMARY):
        super().__init__(master, bg=bg)
        self.placeholder = placeholder
        self.on_search = on_search

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, height=36)
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", self._redraw)

        self.content = tk.Frame(self.canvas, bg=theme.BG_CARD)
        self.icon = tk.Label(self.content, text="🔍", font=(theme.FONT_FAMILY, 11),
                             bg=theme.BG_CARD, fg=theme.TEXT_LIGHT)
        self.icon.pack(side="left", padx=(12, 6))
        self.entry = tk.Entry(self.content, font=(theme.FONT_FAMILY, 10), bg=theme.BG_CARD,
                              fg=theme.TEXT_LIGHT, bd=0, relief="flat",
                              insertbackground=theme.TEXT_DARK, highlightthickness=0)
        self.entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 12))
        self.entry.insert(0, placeholder)
        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)
        if on_search:
            self.entry.bind("<KeyRelease>", lambda e: on_search())

        self._win = self.canvas.create_window(0, 0, window=self.content, anchor="nw")
        self._redraw()

    def _on_focus_in(self, e):
        if self.entry.get() == self.placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=theme.TEXT_DARK)

    def _on_focus_out(self, e):
        if not self.entry.get().strip():
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg=theme.TEXT_LIGHT)

    def get(self):
        val = self.entry.get().strip()
        return "" if val == self.placeholder else val

    def _redraw(self, event=None):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 2 or h < 2:
            return
        self._round_rect(3, 2, w - 3, h - 2, 12, theme.BG_CARD, theme.COLOR_BORDER)
        self.canvas.coords(self._win, 4, 3)
        self.content.configure(width=max(10, w - 10), height=max(4, h - 6))

    def _round_rect(self, x1, y1, x2, y2, r, fill, outline):
        c = self.canvas
        c.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, fill=fill, outline=outline)
        c.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, fill=fill, outline=outline)
        c.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, fill=fill, outline=outline)
        c.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, fill=fill, outline=outline)
        c.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=outline)
        c.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=outline)


class SidebarButton(tk.Frame):
    """Modern rounded navigation button for the dark sidebar.

    Renders a rounded-rectangle background on a canvas (so corners blend with
    the navy sidebar), with an icon + label overlaid. Supports hover and active
    states plus a small left indicator bar on the active item, with a smooth
    colour transition on hover.
    """

    def __init__(self, master, icon, text, nav_key, on_click, is_exit=False):
        super().__init__(master, bg=theme.SB_BG, height=44, cursor="hand2")
        self.nav_key = nav_key
        self.on_click = on_click
        self.is_exit = is_exit
        self.active = False
        self.hover = False
        self._current_rgb = self._hex_to_rgb(theme.SB_BG)
        self._anim_token = 0

        self.canvas = tk.Canvas(self, bg=theme.SB_BG, highlightthickness=0)
        self.canvas.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.icon_lbl = tk.Label(self, text=icon, font=(theme.FONT_FAMILY, 15), bg=theme.SB_BG, fg=theme.SB_TEXT)
        self.icon_lbl.place(x=22, y=22, anchor="w")
        self.text_lbl = tk.Label(self, text=text, font=(theme.FONT_FAMILY, 11, "bold"), bg=theme.SB_BG, fg=theme.SB_TEXT)
        self.text_lbl.place(x=56, y=22, anchor="w")

        self.canvas.bind("<Configure>", self._redraw)
        for w in (self, self.canvas, self.icon_lbl, self.text_lbl):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<Button-1>", lambda e: self.on_click())

    # ---- colour helpers ----
    @staticmethod
    def _hex_to_rgb(h):
        return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))

    @staticmethod
    def _rgb_to_hex(c):
        return "#%02X%02X%02X" % c

    def _apply_color(self, hex_color):
        icon_fg = theme.SB_EXIT_ICON if self.is_exit else theme.SB_TEXT
        self.icon_lbl.config(bg=hex_color, fg=icon_fg)
        self.text_lbl.config(bg=hex_color, fg=theme.SB_TEXT)
        self._redraw()

    def _animate_to(self, target_hex, steps=8, delay=12):
        self._anim_token += 1
        token = self._anim_token
        start = self._current_rgb
        end = self._hex_to_rgb(target_hex)

        def step(i):
            if self._anim_token != token:
                return
            t = i / float(steps)
            r = int(start[0] + (end[0] - start[0]) * t)
            g = int(start[1] + (end[1] - start[1]) * t)
            b = int(start[2] + (end[2] - start[2]) * t)
            self._current_rgb = (r, g, b)
            self._apply_color(self._rgb_to_hex((r, g, b)))
            if i < steps:
                self.after(delay, step, i + 1)
        step(0)

    def _on_enter(self, event=None):
        if self.active:
            return
        self.hover = True
        self._animate_to(theme.SB_HOVER)

    def _on_leave(self, event=None):
        if self.active:
            return
        self.hover = False
        self._animate_to(theme.SB_BG)

    def set_active(self, active):
        self.active = active
        self._anim_token += 1  # cancel any running animation
        if active:
            self._current_rgb = self._hex_to_rgb(theme.SB_ACTIVE)
            self._apply_color(theme.SB_ACTIVE)
        else:
            self._current_rgb = self._hex_to_rgb(theme.SB_BG)
            self._apply_color(theme.SB_BG)

    def _redraw(self, event=None):
        self.canvas.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 2 or h < 2:
            return
        color = self._rgb_to_hex(self._current_rgb)
        self._round_rect(6, 4, w - 6, h - 4, 9, color)
        if self.active:
            self.canvas.create_rectangle(0, 10, 4, h - 10, fill=theme.SB_INDICATOR, outline="")

    def _round_rect(self, x1, y1, x2, y2, r, fill):
        self.canvas.create_arc(x1, y1, x1 + 2*r, y1 + 2*r, start=90, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y1, x2, y1 + 2*r, start=0, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x2 - 2*r, y2 - 2*r, x2, y2, start=270, extent=90, fill=fill, outline=fill)
        self.canvas.create_arc(x1, y2 - 2*r, x1 + 2*r, y2, start=180, extent=90, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
        self.canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)