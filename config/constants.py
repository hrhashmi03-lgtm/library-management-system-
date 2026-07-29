"""
Application-level constants for the Library Management System.

Contains asset path resolution and other global metadata.
"""

import os
import sys


def app_asset_path(filename):
    """
    Finds an image asset file beside the source file or inside a packaged EXE.

    Args:
        filename: Name of the asset file (e.g., 'school_logo.png')

    Returns:
        str: Full path to the asset file
    """
    # When packaged as a frozen EXE, assets live beside the executable
    # (sys._MEIPASS). Otherwise, this file lives in the project's `config/`
    # subfolder, so the assets (school_logo.png, etc.) are one level up
    # in the project root.
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base_path, filename)


# =====================================================================
# APPLICATION METADATA
# =====================================================================
APP_TITLE = "School Library Management System (Production Version)"
APP_VERSION = "8.0"
APP_TAGLINE = "Modern Education with Moral Education"

# =====================================================================
# WINDOW DEFAULTS
# =====================================================================
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 680
WINDOW_MIN_WIDTH = 1000
WINDOW_MIN_HEIGHT = 620

# =====================================================================
# DATABASE DEFAULTS
# =====================================================================
DEFAULT_DB_PATH = "library_data.db"
