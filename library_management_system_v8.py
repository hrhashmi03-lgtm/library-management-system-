"""
Muslim Model School Library Management System - Main Application

Production-grade offline library management system with modern UI, built with Python, Tkinter, and SQLite.

Modularized architecture:
- config/: Theme and constants
- db/: Database layer
- ui/: Widgets, styles, dialogs, layout
- views/: Tab-specific views
- utils/: CSV import, assets, CLI
"""

import tkinter as tk
import sys

from config.constants import (
    APP_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
)
from config.theme import set_theme
from db.database import LibraryDatabase
from ui.styles import apply_theme_styles
from ui.layout import build_header, update_header_clock, build_main_container, build_sidebar
from ui.dialogs import (
    show_book_form_dialog, show_student_form_dialog, show_about_dialog
)
from views.dashboard import render_dashboard
from views.books import render_books_tab
from views.students import render_students_tab
from views.operations import render_operations_tab
from views.history import render_history_tab
from views.utilities import render_utilities_tab
from views.settings import render_settings_tab
from utils.cli import run_headless_cli


class LibraryApp(tk.Tk):
    """
    Main application orchestrator for the Library Management System.

    Responsibilities:
    - Window setup and initialization
    - Database instantiation
    - Tab navigation and switching
    - Sidebar state management
    - Theme switching (light / dark / blue)
    - Delegation to view modules
    """

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        self.db = LibraryDatabase()

        self.active_tab = None
        self.nav_buttons = {}
        self.tab_to_nav = {
            "dashboard": "dashboard",
            "books": "books",
            "students": "students",
            "operations": "issue",
            "history": "history",
            "settings": "settings",
        }
        self._pending_nav_key = None

        # Apply theme and build UI
        apply_theme_styles(self)
        self._build_ui()
        self._switch_tab("dashboard")

    def _build_ui(self):
        """Constructs the complete UI layout: header, sidebar, viewport."""
        # Build header with gradient and live clock
        top_bar, header_canvas, header_state = build_header(self)
        self.header_canvas = header_canvas
        self.header_state = header_state

        # Start the live clock update
        update_header_clock(self, header_state)

        # Main container (sidebar + viewport)
        main_container, viewport = build_main_container(self)
        self.main_container = main_container
        self.viewport = viewport

        # Sidebar with navigation + theme switcher
        nav_callbacks = {
            "dashboard": lambda: self._navigate("dashboard", "dashboard"),
            "books": lambda: self._navigate("books", "books"),
            "students": lambda: self._navigate("students", "students"),
            "issue": lambda: self._navigate("issue", "operations"),
            "return": lambda: self._navigate("return", "operations"),
            "history": lambda: self._navigate("history", "history"),
            "settings": lambda: self._navigate("settings", "settings"),
            "exit": lambda: self.destroy(),
        }
        theme_callbacks = {
            "light": lambda: self._apply_theme("light"),
            "dark": lambda: self._apply_theme("dark"),
            "blue": lambda: self._apply_theme("blue"),
        }

        side_nav, nav_buttons = build_sidebar(main_container, nav_callbacks, theme_callbacks)
        self.side_nav = side_nav
        self.nav_buttons = nav_buttons

    def _set_active_nav(self, nav_key):
        """Marks the matching sidebar button active and the rest inactive."""
        for key, btn in self.nav_buttons.items():
            btn.set_active(key == nav_key)

    def _navigate(self, nav_key, tab_key=None, action=None):
        """Sidebar button dispatcher: switches tabs or exits."""
        if action == "exit":
            self.destroy()
            return
        self._pending_nav_key = nav_key
        self._switch_tab(tab_key)

    def _switch_tab(self, tab_key):
        """Clears view frame and mounts active tab container."""
        from datetime import datetime

        # Keep overdue statuses accurate across every tab
        self.db.refresh_overdue_statuses(datetime.now().strftime("%Y-%m-%d"))

        # Highlight the active sidebar item
        nav_key = self._pending_nav_key if self._pending_nav_key else self.tab_to_nav.get(tab_key)
        self._pending_nav_key = None
        self._set_active_nav(nav_key)

        # Tear down active viewport
        for widget in self.viewport.winfo_children():
            widget.destroy()

        # Reset to the default light surface
        self.viewport.configure(bg=theme_bg())

        self.active_tab = tab_key

        # Render chosen module
        if tab_key == "dashboard":
            render_dashboard(
                self.viewport, self.db,
                lambda edit_data=None: show_book_form_dialog(
                    self, self.db,
                    lambda: render_books_tab(self.viewport, self.db, self._show_book_form),
                    edit_data
                ),
                lambda edit_data=None: show_student_form_dialog(
                    self, self.db,
                    lambda: render_students_tab(self.viewport, self.db, self._show_student_form),
                    edit_data
                ),
                lambda nav_key, tab_key: self._navigate(nav_key, tab_key)
            )
        elif tab_key == "books":
            render_books_tab(self.viewport, self.db, self._show_book_form)
        elif tab_key == "students":
            render_students_tab(self.viewport, self.db, self._show_student_form)
        elif tab_key == "operations":
            sub_key = nav_key if nav_key in ("issue", "return") else "return"
            render_operations_tab(
                self.viewport, self.db, sub_key,
                lambda: render_operations_tab(self.viewport, self.db, "issue", lambda: None, lambda: None),
                lambda: render_operations_tab(self.viewport, self.db, "return", lambda: None, lambda: None)
            )
        elif tab_key == "history":
            render_history_tab(self.viewport, self.db)
        elif tab_key == "utilities":
            render_utilities_tab(
                self.viewport, self.db,
                lambda: render_books_tab(self.viewport, self.db, self._show_book_form),
                lambda: self._switch_tab("dashboard")
            )
        elif tab_key == "settings":
            render_settings_tab(
                self.viewport, self.db,
                lambda name: self._apply_theme(name),
                lambda: None,
                lambda: self._switch_tab("dashboard")
            )

    def _apply_theme(self, name):
        """Switches the active theme and rebuilds the entire UI to reflect it.

        Widgets capture their colours at construction time, so a full rebuild
        of the header, sidebar, and active tab is required for the change to
        take effect everywhere.
        """
        set_theme(name)
        apply_theme_styles(self)

        # Rebuild header
        for widget in self.winfo_children():
            if isinstance(widget, tk.Frame) and widget is not self.main_container:
                widget.destroy()
        top_bar, header_canvas, header_state = build_header(self)
        self.header_canvas = header_canvas
        self.header_state = header_state
        update_header_clock(self, header_state)

        # Rebuild sidebar (keeps the same main_container/viewport)
        self.side_nav.destroy()
        nav_callbacks = {
            "dashboard": lambda: self._navigate("dashboard", "dashboard"),
            "books": lambda: self._navigate("books", "books"),
            "students": lambda: self._navigate("students", "students"),
            "issue": lambda: self._navigate("issue", "operations"),
            "return": lambda: self._navigate("return", "operations"),
            "history": lambda: self._navigate("history", "history"),
            "settings": lambda: self._navigate("settings", "settings"),
            "exit": lambda: self.destroy(),
        }
        theme_callbacks = {
            "light": lambda: self._apply_theme("light"),
            "dark": lambda: self._apply_theme("dark"),
            "blue": lambda: self._apply_theme("blue"),
        }
        side_nav, nav_buttons = build_sidebar(self.main_container, nav_callbacks, theme_callbacks)
        self.side_nav = side_nav
        self.nav_buttons = nav_buttons

        # Re-render the active tab so its colours update too
        if self.active_tab:
            self._switch_tab(self.active_tab)

    def _show_book_form(self, edit_data=None):
        """Show book form dialog and reload books tab."""
        show_book_form_dialog(
            self, self.db,
            lambda: render_books_tab(self.viewport, self.db, self._show_book_form),
            edit_data
        )

    def _show_student_form(self, edit_data=None):
        """Show student form dialog and reload students tab."""
        show_student_form_dialog(
            self, self.db,
            lambda: render_students_tab(self.viewport, self.db, self._show_student_form),
            edit_data
        )


def theme_bg():
    """Returns the current theme's primary background colour."""
    from config.theme import theme
    return theme.BG_PRIMARY


def main():
    """
    Application entry point with DPI awareness and fallback handling.
    """
    # Initialize database
    database_manager = LibraryDatabase()

    # Workaround for high DPI Windows settings on laptop devices
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass  # Non-Windows target fallback safely handled

    # Fire application loop or run the CLI fallback if headless
    try:
        app = LibraryApp()
        app.mainloop()
    except tk.TclError as tcl_error:
        # Gracefully handle headless executions, remote containers, or build pipelines
        err_str = str(tcl_error).lower()
        if "display" in err_str or "environment variable" in err_str or "cannot connect to x server" in err_str or "x11" in err_str:
            run_headless_cli(database_manager, sys.argv)
        else:
            raise tcl_error


if __name__ == "__main__":
    main()