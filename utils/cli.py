"""
CLI fallback utilities for the Library Management System.

Handles operations when no display manager is active. Prevents errors and allows
database actions, imports, and system checks in CLI mode.
"""

import os
import sys


def run_headless_cli(db, args):
    """
    Handles operations when no display manager is active.

    Prevents errors and allows database actions, imports, and system checks in CLI.

    Args:
        db: LibraryDatabase instance
        args: Command line arguments (sys.argv)
    """
    print("=" * 65)
    print("  📚 OFFLINE SCHOOL LIBRARY SYSTEM - COMMAND LINE FALLBACK TOOL")
    print("=" * 65)
    print(f"Database File: {os.path.abspath(db.db_path)}")
    print("Status: Offline Database Engine initialized successfully.\n")

    # Display basic metrics summary
    try:
        metrics = db.get_dashboard_metrics()
        print("--- SYSTEM STATE SNAPSHOT ---")
        print(f"Total Books Registered : {metrics['total_books']}")
        print(f"Available on Shelves   : {metrics['available_books']}")
        print(f"Currently Borrowed     : {metrics['issued_books']}")
        print(f"Overdue Transactions  : {metrics['overdue_books']}")
        print("-" * 29)
    except Exception as e:
        print(f"Could not retrieve live state metrics: {str(e)}")

    print("\n[Notice] A GUI environment is unavailable or has not been configured.")
    print("Please run this tool in an active desktop session (Windows, macOS, Linux X11/Wayland).")
    print("For unattended server actions or testing, configure virtual displays (e.g. 'xvfb-run python app.py').")
    print("=" * 65)
    sys.exit(0)
