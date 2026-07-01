=============================================================
  LIBRARY MANAGEMENT SYSTEM
  Bengal Institute of Polytechnic, Dubrajpur, Birbhum
  Department: Computer Science & Technology
  Batch: 2024-2027
  Guided by: Abhishek Chakraborty & Rahul Hazra
=============================================================

REQUIREMENTS
------------
- Python 3.10
- MySQL (already installed)
- pip install flask pymysql


SETUP STEPS (Do this once)
--------------------------

Step 1: Install required packages
    pip install flask pymysql

Step 2: Open app.py and set your MySQL password
    Find DB_CONFIG near the top:
        'password': '',   <-- put your MySQL password here

Step 3: Run the database setup script
    Open MySQL Workbench / terminal and run schema.sql:
        mysql -u root -p < schema.sql

    This will create the database and all tables automatically.

Step 4: Run the project
    python app.py

Step 5: Open browser
    http://127.0.0.1:5000


LOGIN CREDENTIALS
-----------------

STAFF LOGIN:
    Username: admin   Password: admin123

STUDENT LOGIN (Roll Number + Phone):
    Roll: D242521760   Phone: 6296888213  (SK KUTUBUDDIN)


BOOK CODES (for issue/return)
------------------------------
BK001 - Introduction to Algorithms
BK002 - Clean Code
BK003 - The Pragmatic Programmer
BK004 - Database System Concepts
BK005 - Computer Networks
BK006 - Operating System Concepts
BK007 - Atomic Habits
BK008 - The Alchemist
BK009 - Rich Dad Poor Dad
BK010 - Wings of Fire
BK011 - Python Crash Course
BK012 - Deep Learning
BK013 - The Psychology of Money
BK014 - Ikigai
BK015 - Zero to One


FEATURES
--------
- Staff login & Student login (Roll No + Phone)
- Book issue by roll number + book code
- Book return with auto fine calculation
- Fine: Rs 2 per day after 30 days
- Student behavior score (auto updates on return)
- Per-student book limit (default 3, editable)
- Student dashboard: due dates, renewal status, fine
- Overdue books shown in red
- MySQL database


PROJECT STRUCTURE
-----------------
library_project/
    app.py              - Main Flask application
    mysql_setup.py      - Run once to setup database
    README.txt          - This file
    templates/          - HTML pages
    static/
        css/            - Stylesheets
        js/             - JavaScript files
=============================================================