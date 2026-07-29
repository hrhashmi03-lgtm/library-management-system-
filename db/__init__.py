"""Database module for the Library Management System.

Handles SQLite operations, schema management, and transactional logic.
"""

from .database import LibraryDatabase

__all__ = ["LibraryDatabase"]
