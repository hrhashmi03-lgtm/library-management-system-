"""
Tkinter style configuration for the Library Management System.

Sets up ttk.Style for Treeview, Scrollbar, and Notebook widgets.
"""

from tkinter import ttk
from config.theme import theme


def apply_theme_styles(root):
    """
    Configures ttk.Style for modern look and feel throughout the application.

    Args:
        root: The root Tk window
    """
    root.configure(bg=theme.BG_PRIMARY)

    style = ttk.Style()
    style.theme_use("clam")

    # Modern table views: comfortable rows, clean selection.
    style.configure("Treeview",
        background=theme.BG_CARD, foreground=theme.TEXT_DARK,
        rowheight=34, fieldbackground=theme.BG_CARD,
        font=(theme.FONT_FAMILY, 10), borderwidth=0, relief="flat"
    )
    style.map("Treeview",
        background=[("selected", theme.COLOR_PRIMARY)],
        foreground=[("selected", "white")]
    )

    # Dark-blue header with white bold centred text and extra height.
    style.configure("Treeview.Heading",
        background=theme.TABLE_HEADER_BG, foreground="white",
        font=(theme.FONT_FAMILY, 10, "bold"), borderwidth=0,
        relief="flat", padding=[6, 6]
    )
    style.map("Treeview.Heading", background=[("active", theme.TABLE_HEADER_BG)])

    # Lightweight modern scrollbars.
    style.configure("Vertical.TScrollbar",
        background=theme.COLOR_BORDER, troughcolor=theme.BG_PRIMARY,
        borderwidth=0, relief="flat", arrowsize=10
    )
    style.map("Vertical.TScrollbar", background=[("active", theme.TEXT_LIGHT)])

    style.configure("Horizontal.TScrollbar",
        background=theme.COLOR_BORDER, troughcolor=theme.BG_PRIMARY,
        borderwidth=0, relief="flat", arrowsize=10
    )
    style.map("Horizontal.TScrollbar", background=[("active", theme.TEXT_LIGHT)])

    style.configure("TNotebook", background=theme.BG_PRIMARY, borderwidth=0)
    style.configure("TNotebook.Tab", background=theme.COLOR_BORDER, font=(theme.FONT_FAMILY, 9), padding=[12, 4])
    style.map("TNotebook.Tab", background=[("selected", theme.COLOR_PRIMARY)], foreground=[("selected", "white")])


def style_table_rows(tree):
    """
    Applies alternating row colours to a Treeview for readability.

    Args:
        tree: ttk.Treeview widget to style
    """
    tree.tag_configure("odd", background=theme.TABLE_ODD_ROW_BG)
    tree.tag_configure("even", background=theme.TABLE_EVEN_ROW_BG)