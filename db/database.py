"""
Database layer for the Library Management System.

Handles all SQLite persistent storage, schema migrations, data queries,
and critical transactional consistency rules for the offline library.
"""

import sqlite3
from datetime import datetime


class LibraryDatabase:
    """
    Manages all SQLite operations for the library system.

    Responsibilities:
    - Database schema initialization and migrations
    - Transactional book issue/return operations
    - Student and book CRUD operations
    - Dashboard metrics and reporting queries
    - Overdue status management
    """

    def __init__(self, db_path="library_data.db"):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        """Creates a connection with strict foreign key constraints enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Constructs tables, indexes, and constraints if they do not exist."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()

            # Books Schema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS books (
                    serial_number TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    price REAL DEFAULT 0.0,
                    total_quantity INTEGER NOT NULL DEFAULT 1,
                    available_quantity INTEGER NOT NULL DEFAULT 1
                )
            ''')

            # Students Schema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    father_name TEXT NOT NULL DEFAULT '',
                    student_class TEXT NOT NULL DEFAULT '',
                    grade TEXT NOT NULL DEFAULT '',
                    roll_number TEXT NOT NULL
                )
            ''')

            # Migrate existing databases: add missing columns
            cursor.execute("PRAGMA table_info(students)")
            cols = [row["name"] for row in cursor.fetchall()]
            if "father_name" not in cols:
                cursor.execute("ALTER TABLE students ADD COLUMN father_name TEXT NOT NULL DEFAULT ''")
            if "grade" not in cols:
                cursor.execute("ALTER TABLE students ADD COLUMN grade TEXT NOT NULL DEFAULT ''")

            # Issue/Return Transactions Schema
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    book_serial TEXT NOT NULL,
                    issue_date TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    return_date TEXT,
                    status TEXT NOT NULL CHECK(status IN ('Issued', 'Returned', 'Overdue')),
                    FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE RESTRICT,
                    FOREIGN KEY(book_serial) REFERENCES books(serial_number) ON DELETE RESTRICT
                )
            ''')

            # Performance Indexes for search queries
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_books_title ON books(title);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_students_name ON students(name);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trans_status ON transactions(status);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trans_student_id ON transactions(student_id);")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trans_book_serial ON transactions(book_serial);")

            conn.commit()
        finally:
            conn.close()

    # --- TRANSACTIONAL LOGIC ---

    def issue_book(self, student_id, book_serial, issue_date, due_date):
        """
        Executes atomic check & issue operation.
        Verifies student exists, book exists, and available copies > 0.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            # 1. Verify Student
            cursor.execute("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
            if not cursor.fetchone():
                return False, f"Error: Student ID '{student_id}' does not exist!"

            # 2. Verify Book Availability
            cursor.execute("SELECT available_quantity, title FROM books WHERE serial_number = ?", (book_serial,))
            book_row = cursor.fetchone()
            if not book_row:
                return False, f"Error: Book Serial '{book_serial}' does not exist!"

            available_qty = book_row['available_quantity']
            if available_qty <= 0:
                return False, f"Error: No available copies of '{book_row['title']}' remaining!"

            # 3. Prevent duplicate active issue of same book by same student
            cursor.execute("""
                SELECT id FROM transactions
                WHERE student_id = ? AND book_serial = ? AND status IN ('Issued', 'Overdue')
            """, (student_id, book_serial))
            if cursor.fetchone():
                return False, f"Error: Student already has an active issue of this book!"

            # 4. Insert Transaction
            cursor.execute("""
                INSERT INTO transactions (student_id, book_serial, issue_date, due_date, status)
                VALUES (?, ?, ?, ?, 'Issued')
            """, (student_id, book_serial, issue_date, due_date))

            # 5. Decrement Available Book Count
            cursor.execute("""
                UPDATE books SET available_quantity = available_quantity - 1
                WHERE serial_number = ?
            """, (book_serial,))

            conn.commit()
            return True, "Book issued successfully!"
        except Exception as e:
            conn.rollback()
            return False, f"Transaction error: {str(e)}"
        finally:
            conn.close()

    def return_book(self, transaction_id, return_date):
        """
        Executes atomic return operation.
        Updates status to 'Returned' and increments available copies.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            # Get transaction data
            cursor.execute("SELECT book_serial, status FROM transactions WHERE id = ?", (transaction_id,))
            row = cursor.fetchone()
            if not row:
                return False, "Error: Transaction record not found."

            if row['status'] == 'Returned':
                return False, "Error: Book is already marked returned."

            book_serial = row['book_serial']

            # Update Transaction
            cursor.execute("""
                UPDATE transactions
                SET return_date = ?, status = 'Returned'
                WHERE id = ?
            """, (return_date, transaction_id))

            # Increment Book Count
            cursor.execute("""
                UPDATE books SET available_quantity = available_quantity + 1
                WHERE serial_number = ?
            """, (book_serial,))

            conn.commit()
            return True, "Book returned successfully!"
        except Exception as e:
            conn.rollback()
            return False, f"Transaction error: {str(e)}"
        finally:
            conn.close()

    def delete_all_history(self):
        """Permanently removes every transaction record and restores book
        availability so cleared active loans do not corrupt inventory."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions")
            cursor.execute("UPDATE books SET available_quantity = total_quantity")
            conn.commit()
            return True, "History has been deleted successfully."
        except Exception as e:
            conn.rollback()
            return False, f"Error deleting history: {str(e)}"
        finally:
            conn.close()

    def delete_transaction(self, transaction_id):
        """Deletes a single transaction record by its id.

        If the record was still active (Issued/Overdue) the corresponding
        book copy is returned to the shelf so inventory stays accurate.
        """
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT book_serial, status FROM transactions WHERE id = ?",
                (transaction_id,)
            )
            row = cursor.fetchone()
            if not row:
                return False, "Error: Transaction record not found."

            # Only restore stock for records that were still out on loan.
            if row['status'] in ('Issued', 'Overdue'):
                cursor.execute(
                    "UPDATE books SET available_quantity = available_quantity + 1 "
                    "WHERE serial_number = ?",
                    (row['book_serial'],)
                )

            cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
            conn.commit()
            return True, "Selected record deleted successfully."
        except Exception as e:
            conn.rollback()
            return False, f"Error deleting record: {str(e)}"
        finally:
            conn.close()

    def get_history_stats(self):
        """Aggregated counts used by the History page stat cards."""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            total = cursor.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
            issued = cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'Issued'").fetchone()[0]
            returned = cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'Returned'").fetchone()[0]
            overdue = cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'Overdue'").fetchone()[0]
            return {"total": total, "issued": issued, "returned": returned, "overdue": overdue}
        finally:
            conn.close()

    # --- BOOK MANAGEMENT OPERATIONS ---

    def add_book(self, serial, title, author, price, qty):
        conn = self.get_connection()
        try:
            conn.execute("""
                INSERT INTO books (serial_number, title, author, price, total_quantity, available_quantity)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (serial, title, author, price, qty, qty))
            conn.commit()
            return True, "Book added successfully!"
        except sqlite3.IntegrityError:
            return False, "Error: A book with this Serial Number already exists!"
        except Exception as e:
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    def update_book(self, serial, title, author, price, total_qty):
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            # Check current total and available qty to preserve delta issued status
            cursor.execute("SELECT total_quantity, available_quantity FROM books WHERE serial_number = ?", (serial,))
            row = cursor.fetchone()
            if not row:
                return False, "Error: Book not found!"

            issued_qty = row['total_quantity'] - row['available_quantity']
            new_available = total_qty - issued_qty

            if new_available < 0:
                return False, f"Error: Cannot reduce quantity to {total_qty}. {issued_qty} copies are currently issued out!"

            cursor.execute("""
                UPDATE books
                SET title = ?, author = ?, price = ?, total_quantity = ?, available_quantity = ?
                WHERE serial_number = ?
            """, (title, author, price, total_qty, new_available, serial))
            conn.commit()
            return True, "Book updated successfully!"
        except Exception as e:
            conn.rollback()
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    def delete_book(self, serial):
        conn = self.get_connection()
        try:
            conn.execute("DELETE FROM books WHERE serial_number = ?", (serial,))
            conn.commit()
            return True, "Book deleted successfully!"
        except sqlite3.IntegrityError:
            return False, "Cannot delete! This book is linked to historical borrow records."
        except Exception as e:
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    # --- STUDENT MANAGEMENT OPERATIONS ---

    def add_student(self, sid, name, father, cls, grade, roll):
        conn = self.get_connection()
        try:
            conn.execute("""
                INSERT INTO students (student_id, name, father_name, student_class, grade, roll_number)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (sid, name, father, cls, grade, roll))
            conn.commit()
            return True, "Student registered successfully!"
        except sqlite3.IntegrityError:
            return False, "Error: Student ID already registered!"
        except Exception as e:
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    def update_student(self, sid, name, father, cls, grade, roll):
        conn = self.get_connection()
        try:
            cursor.execute("""
                UPDATE students
                SET name = ?, father_name = ?, student_class = ?, grade = ?, roll_number = ?
                WHERE student_id = ?
            """, (name, father, cls, grade, roll, sid))
            conn.commit()
            return True, "Student updated successfully!"
        except Exception as e:
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    def delete_student(self, sid):
        conn = self.get_connection()
        try:
            conn.execute("DELETE FROM students WHERE student_id = ?", (sid,))
            conn.commit()
            return True, "Student deleted successfully!"
        except sqlite3.IntegrityError:
            return False, "Cannot delete! This student is linked to historical borrow records."
        except Exception as e:
            return False, f"Error: {str(e)}"
        finally:
            conn.close()

    def get_student_by_id(self, sid):
        """Returns the full student row (as sqlite3.Row) for the given PK, or None."""
        conn = self.get_connection()
        try:
            return conn.execute(
                "SELECT * FROM students WHERE student_id = ?", (sid,)
            ).fetchone()
        finally:
            conn.close()

    def get_student_active_count(self, student_id):
        """Returns (active_count, overdue_count) for the student's current loans.
        Used by the Issue form to warn the librarian about heavy/overdue borrowers."""
        conn = self.get_connection()
        try:
            row = conn.execute(
                "SELECT COUNT(*) AS c, "
                "SUM(CASE WHEN status = 'Overdue' THEN 1 ELSE 0 END) AS o "
                "FROM transactions WHERE student_id = ? AND status IN ('Issued', 'Overdue')",
                (student_id,)
            ).fetchone()
            return (row["c"] or 0, row["o"] or 0)
        finally:
            conn.close()

    def get_recent_students(self, limit=5):
        """Returns the most recently active students (by latest transaction),
        used to offer the librarian one-click 'recent' shortcuts."""
        conn = self.get_connection()
        try:
            rows = conn.execute(
                "SELECT s.student_id, s.name, s.roll_number, s.student_class "
                "FROM students s "
                "JOIN transactions t ON t.student_id = s.student_id "
                "GROUP BY s.student_id "
                "ORDER BY MAX(t.id) DESC LIMIT ?",
                (limit,)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    # --- DASHBOARD METRICS CALCULATOR ---

    def get_dashboard_metrics(self):
        """Calculates exact live metrics by scanning table records."""
        metrics = {
            "total_books": 0, "available_books": 0, "issued_books": 0, "overdue_books": 0,
            "total_students": 0, "recent_issues": [], "overdue_records": []
        }
        today_str = datetime.now().strftime("%Y-%m-%d")

        conn = self.get_connection()
        try:
            # Auto-update overdue statuses dynamically on load, reusing the
            # same connection instead of opening a second one.
            self.refresh_overdue_statuses(today_str, conn)

            cursor = conn.cursor()

            # Counts
            cursor.execute("SELECT SUM(total_quantity), SUM(available_quantity) FROM books")
            row = cursor.fetchone()
            metrics["total_books"] = row[0] if row[0] is not None else 0
            metrics["available_books"] = row[1] if row[1] is not None else 0
            metrics["issued_books"] = metrics["total_books"] - metrics["available_books"]

            cursor.execute("SELECT COUNT(*) FROM students")
            metrics["total_students"] = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'Overdue'")
            metrics["overdue_books"] = cursor.fetchone()[0]

            # Recent 10 Issued Records
            cursor.execute("""
                SELECT t.id, s.name as sname, b.title as btitle, t.issue_date, t.due_date, t.status
                FROM transactions t
                JOIN students s ON t.student_id = s.student_id
                JOIN books b ON t.book_serial = b.serial_number
                ORDER BY t.id DESC LIMIT 10
            """)
            metrics["recent_issues"] = [dict(row) for row in cursor.fetchall()]

            cursor.execute("""
                SELECT s.name as sname, b.title as btitle, t.due_date,
                       CAST(julianday(?) - julianday(t.due_date) AS INTEGER) as days_overdue
                FROM transactions t
                JOIN students s ON t.student_id = s.student_id
                JOIN books b ON t.book_serial = b.serial_number
                WHERE t.status = 'Overdue'
                ORDER BY t.due_date ASC LIMIT 5
            """, (today_str,))
            metrics["overdue_records"] = [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

        return metrics

    def refresh_overdue_statuses(self, today_str, conn=None):
        """Iterates database transactions and flags missed due dates dynamically.

        If ``conn`` is provided it is reused (and NOT closed here); otherwise a
        short-lived connection is opened and closed internally.
        """
        own = conn is None
        if own:
            conn = self.get_connection()
        try:
            conn.execute("""
                UPDATE transactions
                SET status = 'Overdue'
                WHERE status = 'Issued' AND date(due_date) < date(?)
            """, (today_str,))
            conn.commit()
        finally:
            if own:
                conn.close()
