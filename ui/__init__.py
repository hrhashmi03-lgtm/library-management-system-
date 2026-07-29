"""UI module for the Library Management System.

Contains reusable widgets, dialogs, styling, and layout components.
"""

from .widgets import (
    ModernButton, Card, MetricCard, DashboardStatCard, SoftPanel,
    FormField, SearchBox, SidebarButton
)
from .styles import apply_theme_styles, style_table_rows
from .dialogs import (
    show_book_form_dialog, show_student_form_dialog, show_about_dialog,
    show_due_date_picker, confirm_delete_all_history, confirm_delete_record,
    confirm_book_return, confirm_restore_database
)
from .layout import (
    build_header, update_header_clock, build_main_container, build_sidebar,
    load_logo, load_watermark_image, text_width
)

__all__ = [
    # Widgets
    "ModernButton", "Card", "MetricCard", "DashboardStatCard", "SoftPanel",
    "FormField", "SearchBox", "SidebarButton",
    # Styles
    "apply_theme_styles", "style_table_rows",
    # Dialogs
    "show_book_form_dialog", "show_student_form_dialog", "show_about_dialog",
    "show_due_date_picker", "confirm_delete_all_history", "confirm_delete_record",
    "confirm_book_return", "confirm_restore_database",
    # Layout
    "build_header", "update_header_clock", "build_main_container", "build_sidebar",
    "load_logo", "load_watermark_image", "text_width"
]
