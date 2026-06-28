from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import pymysql
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'bip_library_2026')

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'library_bip'),
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db():
    conn = pymysql.connect(**DB_CONFIG)
    return conn

def calc_fine(due_date_str, return_date_str=None):
    if isinstance(due_date_str, str):
        due = datetime.strptime(due_date_str, '%Y-%m-%d')
    else:
        due = datetime.combine(due_date_str, datetime.min.time())
    check = datetime.now()
    if return_date_str:
        if isinstance(return_date_str, str):
            check = datetime.strptime(return_date_str, '%Y-%m-%d')
        else:
            check = datetime.combine(return_date_str, datetime.min.time())
    overdue_limit = due + timedelta(days=30)
    if check > overdue_limit:
        days = (check - overdue_limit).days
        return days * 2
    return 0

def update_behavior(conn, student_id, delayed):
    cur = conn.cursor()
    cur.execute('SELECT behavior_score FROM students WHERE id=%s', (student_id,))
    row = cur.fetchone()
    if not row:
        return
    score = row['behavior_score']
    if delayed:
        score = max(0, score - 15)
    else:
        score = min(100, score + 5)
    if score >= 75:
        label = 'Good'
    elif score >= 45:
        label = 'Medium'
    else:
        label = 'Bad'
    cur.execute('UPDATE students SET behavior_score=%s, behavior_label=%s WHERE id=%s', (score, label, student_id))
    conn.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/staff/login', methods=['GET', 'POST'])
def staff_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM staff WHERE username=%s AND password=%s', (username, password))
        user = cur.fetchone()
        conn.close()
        if user:
            session['staff_id'] = user['id']
            session['staff_name'] = user['name']
            session['role'] = 'staff'
            return redirect(url_for('staff_dashboard'))
        flash('Invalid username or password')
    return render_template('staff_login.html')

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        roll = request.form['roll_number'].strip()
        phone = request.form['phone'].strip()
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM students WHERE roll_number=%s AND phone=%s', (roll, phone))
        user = cur.fetchone()
        conn.close()
        if user:
            session['student_id'] = user['id']
            session['student_name'] = user['name']
            session['student_roll'] = user['roll_number']
            session['role'] = 'student'
            return redirect(url_for('student_dashboard'))
        flash('Invalid Roll Number or Phone Number')
    return render_template('student_login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/staff/dashboard')
def staff_dashboard():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*) as c FROM books')
    total_books = cur.fetchone()['c']
    cur.execute('SELECT COUNT(*) as c FROM students')
    total_students = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM issued_books WHERE status='issued'")
    issued = cur.fetchone()['c']
    today = datetime.now().strftime('%Y-%m-%d')
    overdue_limit = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    cur.execute("SELECT COUNT(*) as c FROM issued_books WHERE status='issued' AND due_date < %s", (overdue_limit,))
    overdue = cur.fetchone()['c']
    cur.execute('''
        SELECT ib.id, b.title, b.book_code, s.name as student_name, s.roll_number,
               ib.issue_date, ib.due_date, ib.status
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.id
        JOIN students s ON ib.student_id = s.id
        ORDER BY ib.id DESC LIMIT 6
    ''')
    recent = cur.fetchall()
    conn.close()
    return render_template('staff_dashboard.html',
        total_books=total_books, total_students=total_students,
        issued=issued, overdue=overdue, recent=recent, today=today)

@app.route('/student/dashboard')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    cur.execute('SELECT * FROM students WHERE id=%s', (session['student_id'],))
    student = cur.fetchone()
    cur.execute('''
        SELECT b.title, b.author, b.book_code, ib.id, ib.issue_date, ib.due_date, ib.status, ib.fine
        FROM issued_books ib
        JOIN books b ON ib.book_id = b.id
        WHERE ib.student_id=%s
        ORDER BY ib.id DESC
    ''', (session['student_id'],))
    raw_books = cur.fetchall()
    conn.close()

    today = datetime.now()
    my_books = []
    total_due = 0
    for row in raw_books:
        due_str = str(row['due_date'])
        due = datetime.strptime(due_str, '%Y-%m-%d')
        overdue_limit = due + timedelta(days=30)
        is_overdue = today > overdue_limit and row['status'] == 'issued'
        fine = calc_fine(due_str) if row['status'] == 'issued' else (row['fine'] or 0)
        days_left = (due - today).days if row['status'] == 'issued' else None
        renewal_days = (overdue_limit - today).days if row['status'] == 'issued' and not is_overdue else None
        if row['status'] == 'issued':
            total_due += fine
        my_books.append({
            'title': row['title'],
            'author': row['author'],
            'book_code': row['book_code'],
            'id': row['id'],
            'issue_date': str(row['issue_date']),
            'due_date': due_str,
            'status': row['status'],
            'fine': fine,
            'is_overdue': is_overdue,
            'days_left': days_left,
            'renewal_days': renewal_days
        })

    cur2 = get_db().cursor()
    cur2.execute("SELECT COUNT(*) as c FROM issued_books WHERE student_id=%s AND status='issued'", (session['student_id'],))
    active_count = cur2.fetchone()['c']
    cur2.close()

    return render_template('student_dashboard.html',
        books=books, my_books=my_books,
        student=student, total_due=total_due,
        active_count=active_count)

# API - get book by code
@app.route('/api/book-by-code')
def book_by_code():
    if session.get('role') != 'staff':
        return jsonify({'error': 'unauthorized'}), 401
    code = request.args.get('code', '').strip().upper()
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books WHERE book_code=%s', (code,))
    book = cur.fetchone()
    conn.close()
    if book:
        return jsonify({
            'id': book['id'],
            'title': book['title'],
            'author': book['author'],
            'available': book['available_copies'],
            'genre': book['genre']
        })
    return jsonify({'error': 'Book not found'}), 404

@app.route('/staff/add-book', methods=['GET', 'POST'])
def add_book():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        genre = request.form['genre']
        isbn = request.form['isbn']
        book_code = request.form['book_code'].strip().upper()
        copies = int(request.form['copies'])
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT id FROM books WHERE book_code=%s', (book_code,))
        if cur.fetchone():
            flash('Book code already exists')
            conn.close()
            return render_template('add_book.html')
        cur.execute('INSERT INTO books (title, author, genre, isbn, book_code, total_copies, available_copies) VALUES (%s,%s,%s,%s,%s,%s,%s)',
                     (title, author, genre, isbn, book_code, copies, copies))
        conn.commit()
        conn.close()
        flash('Book added successfully')
        return redirect(url_for('manage_books'))
    return render_template('add_book.html')

@app.route('/staff/manage-books')
def manage_books():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books ORDER BY book_code')
    books = cur.fetchall()
    conn.close()
    return render_template('manage_books.html', books=books)

@app.route('/staff/delete-book/<int:book_id>')
def delete_book(book_id):
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM books WHERE id=%s', (book_id,))
    conn.commit()
    conn.close()
    flash('Book deleted')
    return redirect(url_for('manage_books'))

@app.route('/staff/issue-book', methods=['GET', 'POST'])
def issue_book():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    found_student = None
    found_book = None

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'search_student':
            roll = request.form.get('roll_number', '').strip()
            cur.execute('SELECT * FROM students WHERE roll_number=%s', (roll,))
            found_student = cur.fetchone()
            if not found_student:
                flash('No student found with this roll number')
            conn.close()
            return render_template('issue_book.html', found_student=found_student, found_book=None)

        if action == 'search_book':
            roll = request.form.get('roll_number', '').strip()
            code = request.form.get('book_code', '').strip().upper()
            cur.execute('SELECT * FROM students WHERE roll_number=%s', (roll,))
            found_student = cur.fetchone()
            cur.execute('SELECT * FROM books WHERE book_code=%s', (code,))
            found_book = cur.fetchone()
            if not found_book:
                flash('No book found with this code')
            conn.close()
            return render_template('issue_book.html', found_student=found_student, found_book=found_book)

        if action == 'issue':
            book_id = request.form['book_id']
            student_id = request.form['student_id']

            # check book limit
            cur.execute('SELECT * FROM students WHERE id=%s', (student_id,))
            student = cur.fetchone()
            cur.execute("SELECT COUNT(*) as c FROM issued_books WHERE student_id=%s AND status='issued'", (student_id,))
            active = cur.fetchone()['c']

            if active >= student['book_limit']:
                flash(f'Student has reached book limit ({student["book_limit"]} books). Increase limit first if needed.')
                conn.close()
                return redirect(url_for('issue_book'))

            cur.execute('SELECT * FROM books WHERE id=%s', (book_id,))
            book = cur.fetchone()
            if book and book['available_copies'] > 0:
                issue_date = datetime.now().strftime('%Y-%m-%d')
                due_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
                cur.execute('INSERT INTO issued_books (book_id, student_id, issue_date, due_date, status, fine) VALUES (%s,%s,%s,%s,%s,%s)',
                             (book_id, student_id, issue_date, due_date, 'issued', 0))
                cur.execute('UPDATE books SET available_copies = available_copies - 1 WHERE id=%s', (book_id,))
                conn.commit()
                flash('Book issued successfully')
            else:
                flash('Book not available')
            conn.close()
            return redirect(url_for('issue_book'))

    conn.close()
    return render_template('issue_book.html', found_student=found_student, found_book=found_book)

@app.route('/staff/return-book', methods=['GET', 'POST'])
def return_book():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    found_student = None
    student_books = []

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'search':
            roll = request.form.get('roll_number', '').strip()
            cur.execute('SELECT * FROM students WHERE roll_number=%s', (roll,))
            found_student = cur.fetchone()
            if found_student:
                cur.execute('''
                    SELECT ib.id, b.title, b.book_code, ib.issue_date, ib.due_date
                    FROM issued_books ib
                    JOIN books b ON ib.book_id = b.id
                    WHERE ib.student_id=%s AND ib.status='issued'
                ''', (found_student['id'],))
                raw = cur.fetchall()
                today = datetime.now()
                for row in raw:
                    due_str = str(row['due_date'])
                    due = datetime.strptime(due_str, '%Y-%m-%d')
                    overdue_start = due + timedelta(days=30)
                    fine = 0
                    is_overdue = False
                    if today > overdue_start:
                        days = (today - overdue_start).days
                        fine = days * 2
                        is_overdue = True
                    student_books.append({
                        'id': row['id'],
                        'title': row['title'],
                        'book_code': row['book_code'],
                        'issue_date': str(row['issue_date']),
                        'due_date': due_str,
                        'fine': fine,
                        'is_overdue': is_overdue
                    })
            else:
                flash('No student found with this roll number')
            conn.close()
            return render_template('return_book.html', found_student=found_student, student_books=student_books)

        if action == 'return':
            issue_id = request.form['issue_id']
            return_date = datetime.now().strftime('%Y-%m-%d')
            cur.execute('SELECT * FROM issued_books WHERE id=%s', (issue_id,))
            record = cur.fetchone()
            if record:
                due_str = str(record['due_date'])
                fine = calc_fine(due_str, return_date)
                delayed = fine > 0
                cur.execute("UPDATE issued_books SET status='returned', return_date=%s, fine=%s WHERE id=%s",
                             (return_date, fine, issue_id))
                cur.execute('UPDATE books SET available_copies = available_copies + 1 WHERE id=%s', (record['book_id'],))
                conn.commit()
                update_behavior(conn, record['student_id'], delayed)
                if fine > 0:
                    flash(f'Book returned. Fine collected: Rs. {fine}')
                else:
                    flash('Book returned successfully. No fine.')
            else:
                flash('Record not found')
            conn.close()
            return redirect(url_for('return_book'))

    conn.close()
    return render_template('return_book.html', found_student=found_student, student_books=student_books)

@app.route('/staff/students')
def view_students():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM students ORDER BY name')
    students = cur.fetchall()
    conn.close()
    return render_template('view_students.html', students=students)

@app.route('/staff/add-student', methods=['GET', 'POST'])
def add_student():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll_number']
        phone = request.form['phone']
        dept = request.form['department']
        limit = int(request.form.get('book_limit', 3))
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT id FROM students WHERE roll_number=%s OR phone=%s', (roll, phone))
        if cur.fetchone():
            flash('Roll Number or Phone already exists')
            conn.close()
            return render_template('add_student.html')
        cur.execute('INSERT INTO students (name, roll_number, phone, department, book_limit, behavior_score, behavior_label) VALUES (%s,%s,%s,%s,%s,%s,%s)',
                     (name, roll, phone, dept, limit, 100, 'Good'))
        conn.commit()
        conn.close()
        flash('Student added successfully')
        return redirect(url_for('view_students'))
    return render_template('add_student.html')

@app.route('/staff/delete-student/<int:student_id>')
def delete_student(student_id):
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM issued_books WHERE student_id=%s', (student_id,))
    cur.execute('DELETE FROM students WHERE id=%s', (student_id,))
    conn.commit()
    conn.close()
    flash('Student removed')
    return redirect(url_for('view_students'))

# update student book limit
@app.route('/staff/update-limit/<int:student_id>', methods=['POST'])
def update_limit(student_id):
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    new_limit = int(request.form.get('book_limit', 3))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('UPDATE students SET book_limit=%s WHERE id=%s', (new_limit, student_id))
    conn.commit()
    conn.close()
    flash('Book limit updated')
    return redirect(url_for('view_students'))

@app.route('/staff/add-staff', methods=['GET', 'POST'])
def add_staff():
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name']
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor()
        cur.execute('SELECT id FROM staff WHERE username=%s', (username,))
        if cur.fetchone():
            flash('Username already exists')
            conn.close()
            return redirect(url_for('add_staff'))
        cur.execute('INSERT INTO staff (name, username, password) VALUES (%s,%s,%s)', (name, username, password))
        conn.commit()
        conn.close()
        flash('Staff member added')
        return redirect(url_for('add_staff'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM staff')
    staff_list = cur.fetchall()
    conn.close()
    return render_template('add_staff.html', staff_list=staff_list)

@app.route('/staff/delete-staff/<int:staff_id>')
def delete_staff(staff_id):
    if session.get('role') != 'staff':
        return redirect(url_for('index'))
    if staff_id == session.get('staff_id'):
        flash('You cannot delete your own account')
        return redirect(url_for('add_staff'))
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM staff WHERE id=%s', (staff_id,))
    conn.commit()
    conn.close()
    flash('Staff member removed')
    return redirect(url_for('add_staff'))

@app.route('/student/all-books')
def all_books():
    if session.get('role') != 'student':
        return redirect(url_for('index'))
    query = request.args.get('q', '')
    conn = get_db()
    cur = conn.cursor()
    if query:
        cur.execute("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s", (f'%{query}%', f'%{query}%'))
    else:
        cur.execute('SELECT * FROM books ORDER BY title')
    books = cur.fetchall()
    conn.close()
    return render_template('all_books.html', books=books, query=query)

@app.route('/student/search')
def search_books():
    if session.get('role') != 'student':
        return redirect(url_for('index'))
    query = request.args.get('q', '')
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s", (f'%{query}%', f'%{query}%'))
    books = cur.fetchall()
    cur.execute('SELECT * FROM students WHERE id=%s', (session['student_id'],))
    student = cur.fetchone()
    conn.close()
    return render_template('student_dashboard.html', books=books, query=query, my_books=[], student=student, total_due=0, active_count=0)

if __name__ == '__main__':
    import webbrowser
    import threading
    import os
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        def open_browser():
            webbrowser.open('http://127.0.0.1:5000')
        threading.Timer(1.5, open_browser).start()
    app.run(debug=True)