"""
CSV import utilities for the Library Management System.

Handles bulk import of books and students from Excel/CSV spreadsheet files.
"""

import os
import csv


def import_books_from_csv(filepath, db):
    """
    Imports raw book entries from a CSV file into SQLite.

    Handles potential data alignment anomalies and formats values safely.

    Args:
        filepath: Path to the CSV file
        db: LibraryDatabase instance

    Returns:
        tuple: (success: bool, message: str, imported_count: int, skipped_count: int)
    """
    imported_count = 0
    skipped_count = 0
    errors = []

    if not os.path.exists(filepath):
        return False, "Selected File does not exist.", 0, 0

    try:
        with open(filepath, mode='r', encoding='utf-8-sig', errors='replace') as f:
            reader = csv.DictReader(f)

            # Robust empty file fallback protection
            fieldnames = reader.fieldnames or []

            # Field Mapping Normalization (lowercasing and trimming whitespaces)
            headers = [h.strip().lower() for h in fieldnames]

            # Map canonical expected keys to parsed indexes
            serial_key = next((h for h in fieldnames if 'serial' in h.lower() or 'id' in h.lower() or 'code' in h.lower()), None)
            title_key = next((h for h in fieldnames if 'title' in h.lower() or 'name' in h.lower() or 'book' in h.lower()), None)
            author_key = next((h for h in fieldnames if 'author' in h.lower() or 'writer' in h.lower()), None)
            price_key = next((h for h in fieldnames if 'price' in h.lower() or 'cost' in h.lower()), None)
            qty_key = next((h for h in fieldnames if 'qty' in h.lower() or 'quantity' in h.lower() or 'count' in h.lower()), None)

            if not serial_key or not title_key:
                return False, "Invalid Format! CSV must contain at least 'Serial' and 'Title' header columns.", 0, 0

            for row in reader:
                try:
                    serial = row[serial_key].strip() if row.get(serial_key) else ""
                    title = row[title_key].strip() if row.get(title_key) else ""

                    if not serial or not title:
                        skipped_count += 1
                        continue  # Skip empty critical identifiers

                    author = row[author_key].strip() if (author_key and row.get(author_key)) else "Unknown Author"

                    # Safe Number Formats
                    try:
                        price = float(row[price_key].strip()) if (price_key and row.get(price_key)) else 0.0
                    except ValueError:
                        price = 0.0

                    try:
                        qty = int(row[qty_key].strip()) if (qty_key and row.get(qty_key)) else 1
                        if qty <= 0:
                            qty = 1
                    except ValueError:
                        qty = 1

                    status, msg = db.add_book(serial, title, author, price, qty)
                    if status:
                        imported_count += 1
                    else:
                        skipped_count += 1
                        errors.append(f"Serial {serial}: {msg}")
                except Exception as ex:
                    skipped_count += 1
                    errors.append(str(ex))

            err_msg = ""
            if errors:
                err_msg = "\nSome items were skipped due to duplication errors."
            return True, f"Import process finished.{err_msg}", imported_count, skipped_count
    except Exception as e:
        return False, f"Error processing file: {str(e)}", 0, 0


def import_students_from_csv(filepath, db):
    """
    Imports student records from a CSV file into SQLite in one click.

    Expected columns (header names are matched flexibly, case/spacing
    insensitive):
        • Student Name / Name
        • Father Name / Father
        • Class
        • Roll Number / Roll
    Optional columns:
        • Student ID / ID   (if absent, an ID is auto-generated)
        • Grade             (if absent, left blank)

    Args:
        filepath: Path to the CSV file
        db: LibraryDatabase instance

    Returns:
        tuple: (success: bool, message: str, imported_count: int, skipped_count: int)
    """
    imported_count = 0
    skipped_count = 0
    errors = []

    if not os.path.exists(filepath):
        return False, "Selected File does not exist.", 0, 0

    try:
        with open(filepath, mode='r', encoding='utf-8-sig', errors='replace') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []

            # Flexible header matching (lowercased + trimmed)
            name_key = next((h for h in fieldnames if 'student name' in h.lower() or h.lower().strip() == 'name'), None)
            father_key = next((h for h in fieldnames if 'father' in h.lower()), None)
            class_key = next((h for h in fieldnames if h.lower().strip() == 'class' or 'class' in h.lower() or 'grade' in h.lower()), None)
            roll_key = next((h for h in fieldnames if 'roll' in h.lower()), None)
            id_key = next((h for h in fieldnames if 'student id' in h.lower() or h.lower().strip() == 'id'), None)
            grade_key = next((h for h in fieldnames if h.lower().strip() == 'grade'), None)

            if not name_key or not roll_key:
                return False, "Invalid Format! CSV must contain at least 'Student Name' and 'Roll Number' header columns.", 0, 0

            seen_ids = set()
            for row in reader:
                try:
                    name = row[name_key].strip() if row.get(name_key) else ""
                    roll = row[roll_key].strip() if row.get(roll_key) else ""

                    if not name or not roll:
                        skipped_count += 1
                        continue  # Skip rows missing critical identifiers

                    father = row[father_key].strip() if (father_key and row.get(father_key)) else ""
                    student_class = row[class_key].strip() if (class_key and row.get(class_key)) else ""
                    grade = row[grade_key].strip() if (grade_key and row.get(grade_key)) else ""

                    # Use provided ID or auto-generate a unique one
                    if id_key and row.get(id_key):
                        sid = row[id_key].strip()
                    else:
                        sid = f"STU-{student_class}-{roll}" if student_class else f"STU-{roll}"

                    # Ensure uniqueness within this import batch
                    base_sid = sid
                    counter = 1
                    while sid in seen_ids:
                        sid = f"{base_sid}-{counter}"
                        counter += 1
                    seen_ids.add(sid)

                    status, msg = db.add_student(sid, name, father, student_class, grade, roll)
                    if status:
                        imported_count += 1
                    else:
                        skipped_count += 1
                        errors.append(f"{name} (Roll {roll}): {msg}")
                except Exception as ex:
                    skipped_count += 1
                    errors.append(str(ex))

            err_msg = ""
            if errors:
                err_msg = "\nSome records were skipped (e.g. duplicate ID/roll)."
            return True, f"Import process finished.{err_msg}", imported_count, skipped_count
    except Exception as e:
        return False, f"Error processing file: {str(e)}", 0, 0