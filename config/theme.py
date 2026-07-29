"""
Theme configuration for the Library Management System.

Defines three selectable palettes (light, dark, blue) and a runtime theme
manager so the whole UI can be re-skinned on demand. The active palette is
exposed through the module-level ``theme`` singleton; code should read colours
as ``theme.BG_PRIMARY`` rather than importing static constants.

The application always starts in the default ``light`` theme. Theme changes
only happen when the user manually switches via the sidebar control.
"""

# =====================================================================
# TYPOGRAPHY & CORE (non theme-dependent) STYLING
# =====================================================================
FONT_FAMILY = "Segoe UI"
SB_WIDTH = 240             # Sidebar width in pixels
HEADER_HEIGHT = 100        # Initial header height in pixels


# =====================================================================
# THEME PALETTES
# =====================================================================
# Each palette carries every colour key used across the application, including
# a few that were previously hard-coded inline (shadows, hover surfaces, brand
# blue, title greys, etc.) so the whole UI can be re-skinned consistently.
THEMES = {
    "light": {
        "BG_PRIMARY": "#F8FAFC",
        "BG_CARD": "#FFFFFF",
        "TEXT_DARK": "#0F172A",
        "TEXT_LIGHT": "#64748B",
        "COLOR_PRIMARY": "#0F766E",
        "COLOR_ACCENT": "#0D9488",
        "COLOR_BORDER": "#E2E8F0",
        "COLOR_DANGER": "#EF4444",
        "COLOR_WARN": "#F59E0B",
        "COLOR_SUCCESS": "#10B981",

        "SB_BG": "#0F172A",
        "SB_HOVER": "#1E3A8A",
        "SB_ACTIVE": "#2563EB",
        "SB_TEXT": "#FFFFFF",
        "SB_SECONDARY": "#CBD5E1",
        "SB_INDICATOR": "#60A5FA",
        "SB_EXIT_ICON": "#F87171",

        "HEADER_TOP": "#0B2E6B",
        "HEADER_BOT": "#2563EB",
        "ACCENT_DIVIDER": "#14B8A6",
        "HEADER_SUBTITLE": "#DBEAFE",

        "BRAND_BLUE": "#1D4ED8",
        "TITLE_BLUE": "#0B3D91",
        "TITLE_GRAY": "#374151",

        "BTN_HOVER": "#14B8A6",
        "BTN_HOVER_DANGER": "#F87171",
        "BTN_HOVER_MUTED": "#94A3B8",

        "SHADOW": "#E2E8F0",
        "HOVER_SURFACE": "#F1F5F9",
        "CARD_BORDER": "#D7E3F3",

        "SOFT_BACKGROUNDS": {
            "#0F766E": "#EAF2FF",
            "#10B981": "#ECFDF3",
            "#0D9488": "#FFF7E8",
            "#F59E0B": "#FFF7E8",
            "#EF4444": "#FEF2F2",
        },

        "STUDENT_DETAILS_BG": "#EFF6FF",
        "STUDENT_DETAILS_BORDER": "#93C5FD",
        "STUDENT_DETAILS_COLOR": "#2563EB",

        "BOOK_DETAILS_BG": "#ECFDF5",
        "BOOK_DETAILS_BORDER": "#99F6E4",
        "BOOK_DETAILS_COLOR": "#0F766E",

        "TABLE_HEADER_BG": "#0B3D91",
        "TABLE_ODD_ROW_BG": "#F1F5F9",
        "TABLE_EVEN_ROW_BG": "#FFFFFF",
    },

    "dark": {
        "BG_PRIMARY": "#0F172A",
        "BG_CARD": "#1E293B",
        "TEXT_DARK": "#E2E8F0",
        "TEXT_LIGHT": "#94A3B8",
        "COLOR_PRIMARY": "#14B8A6",
        "COLOR_ACCENT": "#2DD4BF",
        "COLOR_BORDER": "#334155",
        "COLOR_DANGER": "#F87171",
        "COLOR_WARN": "#FBBF24",
        "COLOR_SUCCESS": "#34D399",

        "SB_BG": "#020617",
        "SB_HOVER": "#1E293B",
        "SB_ACTIVE": "#0EA5E9",
        "SB_TEXT": "#F1F5F9",
        "SB_SECONDARY": "#94A3B8",
        "SB_INDICATOR": "#38BDF8",
        "SB_EXIT_ICON": "#F87171",

        "HEADER_TOP": "#0F172A",
        "HEADER_BOT": "#1E3A8A",
        "ACCENT_DIVIDER": "#14B8A6",
        "HEADER_SUBTITLE": "#BFDBFE",

        "BRAND_BLUE": "#60A5FA",
        "TITLE_BLUE": "#38BDF8",
        "TITLE_GRAY": "#CBD5E1",

        "BTN_HOVER": "#2DD4BF",
        "BTN_HOVER_DANGER": "#FCA5A5",
        "BTN_HOVER_MUTED": "#64748B",

        "SHADOW": "#000000",
        "HOVER_SURFACE": "#334155",
        "CARD_BORDER": "#475569",

        "SOFT_BACKGROUNDS": {
            "#14B8A6": "#134E4A",
            "#34D399": "#064E3B",
            "#2DD4BF": "#1E3A5F",
            "#FBBF24": "#78350F",
            "#F87171": "#7F1D1D",
        },

        "STUDENT_DETAILS_BG": "#1E3A5F",
        "STUDENT_DETAILS_BORDER": "#3B82F6",
        "STUDENT_DETAILS_COLOR": "#60A5FA",

        "BOOK_DETAILS_BG": "#064E3B",
        "BOOK_DETAILS_BORDER": "#10B981",
        "BOOK_DETAILS_COLOR": "#14B8A6",

        "TABLE_HEADER_BG": "#1E3A8A",
        "TABLE_ODD_ROW_BG": "#1E293B",
        "TABLE_EVEN_ROW_BG": "#1E293B",
    },

    "blue": {
        "BG_PRIMARY": "#EFF6FF",
        "BG_CARD": "#FFFFFF",
        "TEXT_DARK": "#0F172A",
        "TEXT_LIGHT": "#475569",
        "COLOR_PRIMARY": "#2563EB",
        "COLOR_ACCENT": "#3B82F6",
        "COLOR_BORDER": "#BFDBFE",
        "COLOR_DANGER": "#EF4444",
        "COLOR_WARN": "#F59E0B",
        "COLOR_SUCCESS": "#10B981",

        "SB_BG": "#1E3A8A",
        "SB_HOVER": "#2563EB",
        "SB_ACTIVE": "#3B82F6",
        "SB_TEXT": "#FFFFFF",
        "SB_SECONDARY": "#BFDBFE",
        "SB_INDICATOR": "#93C5FD",
        "SB_EXIT_ICON": "#FCA5A5",

        "HEADER_TOP": "#1E3A8A",
        "HEADER_BOT": "#3B82F6",
        "ACCENT_DIVIDER": "#60A5FA",
        "HEADER_SUBTITLE": "#DBEAFE",

        "BRAND_BLUE": "#1D4ED8",
        "TITLE_BLUE": "#1E3A8A",
        "TITLE_GRAY": "#334155",

        "BTN_HOVER": "#60A5FA",
        "BTN_HOVER_DANGER": "#F87171",
        "BTN_HOVER_MUTED": "#94A3B8",

        "SHADOW": "#BFDBFE",
        "HOVER_SURFACE": "#DBEAFE",
        "CARD_BORDER": "#93C5FD",

        "SOFT_BACKGROUNDS": {
            "#2563EB": "#DBEAFE",
            "#10B981": "#D1FAE5",
            "#3B82F6": "#EFF6FF",
            "#F59E0B": "#FEF3C7",
            "#EF4444": "#FEE2E2",
        },

        "STUDENT_DETAILS_BG": "#DBEAFE",
        "STUDENT_DETAILS_BORDER": "#60A5FA",
        "STUDENT_DETAILS_COLOR": "#2563EB",

        "BOOK_DETAILS_BG": "#EFF6FF",
        "BOOK_DETAILS_BORDER": "#93C5FD",
        "BOOK_DETAILS_COLOR": "#2563EB",

        "TABLE_HEADER_BG": "#1E3A8A",
        "TABLE_ODD_ROW_BG": "#DBEAFE",
        "TABLE_EVEN_ROW_BG": "#FFFFFF",
    },
}

DEFAULT_THEME = "light"


class _ThemeManager:
    """Runtime theme manager exposing the active palette as attributes.

    Example:
        from config.theme import theme
        root.configure(bg=theme.BG_PRIMARY)
    """

    def __init__(self, name=DEFAULT_THEME):
        self._name = name
        self._palette = THEMES[name]

    def __getattr__(self, item):
        # Only called for attributes not found normally (e.g. _name, _palette).
        # First try the active palette, then fall back to module-level
        # constants such as FONT_FAMILY, SB_WIDTH, HEADER_HEIGHT.
        if item in self._palette:
            return self._palette[item]
        try:
            return globals()[item]
        except KeyError:
            raise AttributeError(item)

    def set_theme(self, name):
        """Switch the active palette. Unknown names fall back to default."""
        if name not in THEMES:
            name = DEFAULT_THEME
        self._name = name
        self._palette = THEMES[name]

    def get_name(self):
        """Return the name of the currently active theme."""
        return self._name


# Module-level singleton used throughout the application.
theme = _ThemeManager()


def set_theme(name):
    """Convenience wrapper to switch the global theme."""
    theme.set_theme(name)


def get_theme_name():
    """Convenience wrapper returning the active theme name."""
    return theme.get_name()


def hex_to_rgb(h):
    """Convert a ``#RRGGBB`` string into an ``(r, g, b)`` tuple."""
    return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
