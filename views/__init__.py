"""Views module for the Library Management System.

Contains tab-specific view rendering logic for each page of the application.
"""

from .dashboard import render_dashboard, add_dashboard_watermark
from .books import render_books_tab, load_books_data
from .students import render_students_tab, load_students_data
from .operations import render_operations_tab
from .history import render_history_tab
from .utilities import render_utilities_tab

__all__ = [
    "render_dashboard", "add_dashboard_watermark",
    "render_books_tab", "load_books_data",
    "render_students_tab", "load_students_data",
    "render_operations_tab",
    "render_history_tab",
    "render_utilities_tab"
]
