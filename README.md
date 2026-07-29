# 📚 Muslim Model School Library Management System

[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/hrhashmi03-lgtm/library-management-system-.svg?style=social)](https://github.com/hrhashmi03-lgtm/library-management-system-)
[![GitHub forks](https://img.shields.io/github/forks/hrhashmi03-lgtm/library-management-system-.svg?style=social)](https://github.com/hrhashmi03-lgtm/library-management-system-)

**Production-Grade Offline Library Management System**  
*Version 8.0 | Modern Education with Moral Education*

A professional desktop application for managing school library operations with an intuitive GUI, built with Python, Tkinter, and SQLite.

---

## 🎯 Overview

The Muslim Model School Library Management System is a comprehensive offline library management solution designed for educational institutions. It provides a modern, user-friendly interface for managing books, students, book issuance/returns, and complete transaction history—all with three professional UI themes.

**Key Highlights:**
- ✨ Modern, responsive desktop UI with three selectable themes (Light, Dark, Blue)
- 📖 Complete book inventory management with serial tracking
- 👨‍🎓 Student directory with detailed profiles (name, class, roll number, guardian info)
- 📤 Book issue/return operations with date tracking and overdue management
- 📊 Live dashboard with metrics and quick statistics
- 📋 Complete transaction history with advanced filtering
- 💾 CSV bulk import for books and students
- 🗄️ Database backup and restore capabilities
- 🖥️ CLI fallback for headless environments
- ⚡ Fully offline—no internet required

---

## ✨ Features

### Dashboard
- Real-time library metrics (total books, available copies, issued books, overdue items)
- Recent transaction log
- Quick-access action buttons for common operations
- Live library overview with visual statistics

### Books Management
- Add, edit, and delete books
- Search by serial number, title, or author
- Track total quantity and available copies
- Monitor book pricing and inventory levels

### Student Directory
- Maintain complete student records (name, class, roll number, father's name, grade)
- Search students by name, ID, or roll number
- Add/edit/delete student information
- View borrowing history per student

### Book Operations
- **Issue Books**: Select student, choose book, set issue and due dates with calendar picker
- **Return Books**: Process returns, track overdue status, manage fines tracking
- Prevent duplicate active issues of the same book to a student
- Atomic transactions with rollback on errors

### Transaction History
- View all book issuance and return records
- Filter by status (Issued, Returned, Overdue)
- Delete individual or all history records
- Aggregate statistics (total, active, returned, overdue counts)

### Utilities
- **CSV Import**: Bulk import books from Excel/CSV files
- **Database Backup**: Create timestamped backups of library data
- **Database Restore**: Restore from previous backups

### Settings
- Switch between three UI themes (Light, Dark, Blue)
- Theme persistence across sessions
- About information and version details

---

## 🛠️ Technologies Used

- **Language**: Python 3.x
- **GUI Framework**: Tkinter (built-in)
- **Database**: SQLite 3 with foreign key constraints
- **Image Processing**: Pillow (optional, with fallbacks)
- **Distribution**: PyInstaller (for exe packaging)

**No external dependencies** for core functionality. Optional Pillow for enhanced image rendering.

---

## 📦 Installation

### Prerequisites
- Python 3.7 or higher
- Windows, macOS, or Linux with a desktop environment

### Setup from Source

1. **Clone or download the repository:**
   ```bash
   git clone https://github.com/yourusername/Muslim_Model_School_Library.git
   cd Muslim_Model_School_Library
   ```

2. **Install optional dependencies (recommended for better image rendering):**
   ```bash
   pip install pillow
   ```

3. **Run the application:**
   ```bash
   python library_management_system_v8.py
   ```

### Run as Standalone Executable (Windows)
A pre-built `.exe` file is available in [Releases](https://github.com/yourusername/Muslim_Model_School_Library/releases). Simply download and run—no installation needed.

---

## 📂 Project Structure

```
Muslim_Model_School_Library_v8_Fixed/
│
├── library_management_system_v8.py  # Main application entry point
├── library_data.db                  # SQLite database (auto-created)
│
├── config/                          # Configuration & theming
│   ├── constants.py                 # App metadata & window defaults
│   ├── theme.py                     # Three theme palettes (light/dark/blue)
│   └── __init__.py
│
├── db/                              # Database layer
│   ├── database.py                  # LibraryDatabase class, all SQL operations
│   └── __init__.py
│
├── ui/                              # User interface components
│   ├── layout.py                    # Header, sidebar, viewport construction
│   ├── styles.py                    # Tkinter ttk.Style configuration
│   ├── widgets.py                   # Custom UI components (buttons, cards, fields)
│   ├── dialogs.py                   # Modal dialogs (forms, pickers, confirmations)
│   └── __init__.py
│
├── views/                           # Tab-specific view modules
│   ├── dashboard.py                 # Dashboard with metrics & quick actions
│   ├── books.py                     # Books registry and CRUD
│   ├── students.py                  # Student directory and CRUD
│   ├── operations.py                # Book issue/return center with calendar
│   ├── history.py                   # Transaction log & filtering
│   ├── utilities.py                 # CSV import, backup, restore
│   ├── settings.py                  # Theme switcher & app settings
│   └── __init__.py
│
├── utils/                           # Utility modules
│   ├── cli.py                       # Headless CLI fallback
│   ├── csv_import.py                # CSV bulk import for books & students
│   ├── assets.py                    # Image loading & asset management
│   └── __init__.py
│
└── assets/
    ├── school_logo.png              # Application logo
    └── school_logo_watermark.png    # Faded watermark for backgrounds
```

---

## 🚀 Usage

### Starting the Application
```bash
python library_management_system_v8.py
```

### Adding Books
1. Navigate to **Books** tab
2. Click **+ Add New Book**
3. Fill in: Serial Number, Title, Author, Price, Quantity
4. Click **Save**

### Adding Students
1. Navigate to **Students** tab
2. Click **+ Add New Student**
3. Fill in: Student ID, Name, Father's Name, Class, Roll Number, Grade
4. Click **Save**

### Issuing a Book
1. Navigate to **Operations** → **Issue Book**
2. Select Student ID and Book Serial Number
3. Set Issue Date (today) and Due Date (using calendar picker)
4. Click **Issue Book**

### Returning a Book
1. Navigate to **Operations** → **Return Center**
2. Find the transaction in the active issues list
3. Click **Return Book** and confirm

### Bulk CSV Import
1. Navigate to **Utilities**
2. Click **Select CSV File & Import Books**
3. Select a CSV with columns: Serial, Title, Author, Price, Quantity
4. Review results and confirm

### Switching Themes
1. Navigate to **Settings**
2. Select desired theme: Light, Dark, or Blue
3. Theme applies immediately and persists

---

## 🗄️ Database Schema

### `books` Table
```sql
CREATE TABLE books (
    serial_number TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    price REAL DEFAULT 0.0,
    total_quantity INTEGER NOT NULL DEFAULT 1,
    available_quantity INTEGER NOT NULL DEFAULT 1
)
```

### `students` Table
```sql
CREATE TABLE students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    father_name TEXT NOT NULL DEFAULT '',
    student_class TEXT NOT NULL DEFAULT '',
    grade TEXT NOT NULL DEFAULT '',
    roll_number TEXT NOT NULL
)
```

### `transactions` Table
```sql
CREATE TABLE transactions (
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
```

---

## 📸 Screenshots

> **Note:** Screenshots will be added here. Placeholder sections:
> - Dashboard with metrics and recent transactions
> - Books registry with search functionality
> - Student directory view
> - Book issue/return operations interface
> - Settings panel with theme selection

---

## 🔒 Security & Data Integrity

- **ACID Transactions**: All book issue/return operations are atomic with rollback on errors
- **Foreign Key Constraints**: Enforced referential integrity (cannot delete books/students with active transactions)
- **Overdue Tracking**: Automatic status updates for overdue transactions
- **Data Validation**: Input sanitization for all forms
- **Offline Architecture**: No network dependencies—data remains on local machine

---

## 🚗 Roadmap

### Future Enhancements
- [ ] Multi-user login with role-based access control
- [ ] Fine/penalty management system
- [ ] Email notifications for overdue books
- [ ] Advanced reporting (monthly stats, circulation trends)
- [ ] Mobile app for student access
- [ ] Cloud sync option with conflict resolution
- [ ] Barcode/QR code scanning integration
- [ ] Advanced search with filters (publication date, category, etc.)
- [ ] Reservation system for high-demand books
- [ ] Integration with school management system

---

## 💡 Troubleshooting

### Application won't start
- Ensure Python 3.7+ is installed
- Verify all modules are present (`config/`, `db/`, `ui/`, `views/`, `utils/`)
- Check that `school_logo.png` exists in the project root

### No GUI appears (headless/server environment)
- The application falls back to CLI mode when no display manager is available
- Use `xvfb-run` on Linux servers for virtual display support

### CSV import fails
- Verify CSV file has headers: `Serial`, `Title`, `Author`, `Price`, `Quantity`
- Check for UTF-8 encoding (not ANSI or other encodings)
- Ensure no duplicate serial numbers across import

### Database errors
- Delete `library_data.db` to start fresh (all data will be lost)
- A new empty database will be created on next run

---

## 📝 License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) file for details.

**Copyright © 2026 Habib Rehman** — All rights reserved under MIT License terms.

---

## 👨‍💻 Development

### Architecture Principles
- **Modular Design**: Each feature in its own module with clear interfaces
- **Separation of Concerns**: Database, UI, and business logic are independent
- **DRY Principle**: Reusable widgets and utilities avoid code duplication
- **Responsive Design**: UI adapts gracefully to different window sizes

### Contributing
Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit changes with clear messages
4. Push to your fork
5. Open a Pull Request

### Running in Development
```bash
# Install optional dev dependencies
pip install pillow

# Run with Python
python library_management_system_v8.py
```

---

## 📞 Support

For issues, feature requests, or questions:
- Open an [Issue](https://github.com/yourusername/Muslim_Model_School_Library/issues)
- Start a [Discussion](https://github.com/yourusername/Muslim_Model_School_Library/discussions)
- Contact the development team

---

**Made with ❤️ for Muslim Model School**

*Modern Education with Moral Education*
