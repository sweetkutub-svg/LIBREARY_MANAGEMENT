# Library Management System
**Bengal Institute of Polytechnic, Dubrajpur, Birbhum**
Department of Computer Science & Technology | 2023-2026

---

## How to Run

### Step 1 — Install Python & Flask
Make sure Python 3.x is installed. Then open a terminal/command prompt inside the `library_project` folder and run:

```
pip install flask
```

### Step 2 — Start the App
```
python app.py
```

### Step 3 — Open in Browser
Go to: **http://127.0.0.1:5000**

The database is created automatically on first run.

---

## Login Credentials

### Staff Login
| Name | Username | Password |
|------|----------|----------|
| Suresh Kumar Mondal | suresh | staff123 |
| Rina Chatterjee | rina | staff456 |
| Amit Das | amit | staff789 |

### Student Login
| Name | Roll Number / Username | Password |
|------|------------------------|----------|
| Rahul Sharma | 2023CST001 | student123 |
| Priya Singh | 2023CST002 | student123 |
| Amit Verma | 2023CST003 | student123 |
| Neha Gupta | 2023CST004 | student123 |
| Vikram Patel | 2023CST005 | student123 |
| Sneha Joshi | 2023EE001 | student123 |
| Ravi Kumar | 2023ME001 | student123 |
| Anjali Roy | 2023CE001 | student123 |

---

## Features

### Staff Features
- Login with username and password
- Dashboard with stats (total books, members, issued, overdue)
- Add new books
- Delete books
- View all books with search and filter
- Issue book to student
- Mark book as returned
- View all students

### Student Features
- Login with roll number and password
- Dashboard with issued books
- Browse all library books
- Search books by title or author
- Filter books by genre
- View borrow history

---

## File Structure
```
library_project/
├── app.py              <- Flask application (main backend)
├── schema.sql          <- Database tables + dummy data
├── database.db         <- SQLite database (auto-created)
├── README.md
├── templates/
│   ├── index.html          <- Home / Login page
│   ├── staff_login.html
│   ├── student_login.html
│   ├── staff_dashboard.html
│   ├── student_dashboard.html
│   ├── add_book.html
│   ├── manage_books.html
│   ├── issue_book.html
│   ├── return_book.html
│   ├── view_students.html
│   └── my_books.html
└── static/
    ├── css/
    │   ├── style.css       <- Main styles
    │   ├── login.css       <- Login page styles
    │   └── dashboard.css   <- Dashboard extra styles
    └── js/
        ├── main.js         <- Common JS
        ├── staff.js        <- Staff page scripts
        └── student.js      <- Student page scripts
```

---

## Tech Stack
- **Frontend:** HTML5, Plain CSS, Vanilla JavaScript
- **Backend:** Python Flask
- **Database:** SQLite (sqlite3)
- **Icons:** Font Awesome 6 (CDN)
- **Fonts:** Google Fonts (Merriweather + Open Sans)

---

## Notes
- No internet required after first load (fonts/icons cached)
- Works on Windows, Mac, Linux
- Delete `database.db` to reset all data and start fresh
