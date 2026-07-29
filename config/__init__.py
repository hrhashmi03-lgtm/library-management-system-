"""
Configuration module for the Library Management System.

Contains theme settings, colors, fonts, and application constants.
"""

from .theme import (
    FONT_FAMILY, SB_WIDTH, HEADER_HEIGHT, THEMES, DEFAULT_THEME,
    theme, set_theme, get_theme_name, hex_to_rgb,
)

from .constants import (
    app_asset_path, APP_TITLE, APP_VERSION, APP_TAGLINE,
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    DEFAULT_DB_PATH
)

__all__ = [
    # Theme
    "FONT_FAMILY", "SB_WIDTH", "HEADER_HEIGHT", "THEMES", "DEFAULT_THEME",
    "theme", "set_theme", "get_theme_name", "hex_to_rgb",
    # Constants
    "app_asset_path", "APP_TITLE", "APP_VERSION", "APP_TAGLINE",
    "WINDOW_WIDTH", "WINDOW_HEIGHT", "WINDOW_MIN_WIDTH", "WINDOW_MIN_HEIGHT",
    "DEFAULT_DB_PATH"
]