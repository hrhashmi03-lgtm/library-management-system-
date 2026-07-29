"""
Asset loading utilities for the Library Management System.

Handles image/logo loading with PIL support and fallbacks.
"""

import os
import tkinter as tk
from config.constants import app_asset_path

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


def load_header_logo(max_size):
    """
    Loads the school logo as a PhotoImage, resized to fit the header badge.

    Args:
        max_size: Maximum dimension for the logo

    Returns:
        PhotoImage or None if file not found or PIL unavailable
    """
    path = app_asset_path("school_logo.png")
    if not os.path.exists(path):
        return None
    try:
        if PIL_AVAILABLE:
            img = Image.open(path).convert("RGBA")
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        return tk.PhotoImage(file=path)
    except Exception:
        return None


def load_sidebar_logo(max_size):
    """
    Loads the school logo (with transparency) for the sidebar badge.

    Args:
        max_size: Maximum dimension for the logo

    Returns:
        PhotoImage or None if file not found or PIL unavailable
    """
    path = app_asset_path("school_logo.png")
    if not os.path.exists(path):
        return None
    try:
        if PIL_AVAILABLE:
            img = Image.open(path).convert("RGBA")
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        return tk.PhotoImage(file=path)
    except Exception:
        return None


def load_watermark_image(max_size, opacity=0.55):
    """
    Returns a large, low-opacity school logo PhotoImage used as a background
    watermark. Uses PIL for proper alpha blending when available, otherwise
    falls back to the raw PNG.

    Args:
        max_size: Maximum dimension for the logo
        opacity: Opacity factor (0.0 - 1.0) for the watermark

    Returns:
        PhotoImage or None if file not found or PIL unavailable
    """
    path = app_asset_path("school_logo_watermark.png")
    if not os.path.exists(path):
        return None
    try:
        if PIL_AVAILABLE:
            img = Image.open(path).convert("RGBA")
            w, h = img.size
            scale = min(max_size / w, max_size / h, 1.0)
            img = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
            img.putalpha(int(255 * opacity))
            return ImageTk.PhotoImage(img)
        return tk.PhotoImage(file=path)
    except Exception:
        return None


def load_school_logo(max_size, faded=False):
    """
    Loads pre-sized PNG logo assets using standard Tkinter only.

    Args:
        max_size: Maximum dimension for the logo
        faded: Whether to load the watermark (faded) version

    Returns:
        PhotoImage or None if file not found
    """
    filename = "school_logo_watermark.png" if faded else "school_logo.png"
    logo_path = app_asset_path(filename)
    if not os.path.exists(logo_path):
        return None
    try:
        return tk.PhotoImage(file=logo_path)
    except Exception:
        return None
