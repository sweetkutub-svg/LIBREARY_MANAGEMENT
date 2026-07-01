-- Bengal Institute of Polytechnic
-- Library Management System
-- Department: Computer Science & Technology
-- Batch: 2024-2027

CREATE DATABASE IF NOT EXISTS library_bip;
USE library_bip;
DROP TABLE IF EXISTS issued_books;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS staff;
CREATE TABLE staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL
);
CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    roll_number VARCHAR(30) UNIQUE NOT NULL,
    phone VARCHAR(15) NOT NULL,
    department VARCHAR(100) NOT NULL,
    book_limit INT DEFAULT 3,
    behavior_score INT DEFAULT 100,
    behavior_label VARCHAR(20) DEFAULT 'Good'
);
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    genre VARCHAR(50) NOT NULL,
    isbn VARCHAR(30),
    book_code VARCHAR(20) UNIQUE NOT NULL,
    total_copies INT DEFAULT 1,
    available_copies INT DEFAULT 1
);
CREATE TABLE issued_books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    student_id INT NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE,
    status VARCHAR(20) DEFAULT 'issued',
    fine INT DEFAULT 0,
    FOREIGN KEY (book_id) REFERENCES books(id),
    FOREIGN KEY (student_id) REFERENCES students(id)
);
INSERT INTO staff (name, username, password) VALUES
('Abhishek Chakraborty', 'abhishek', 'admin123'),
('Rahul Hazra', 'rahul', 'admin123'),
('Sunita Roy', 'sunita', 'staff123');
INSERT INTO students (name, roll_number, phone, department, book_limit, behavior_score, behavior_label) VALUES
('Arnab Nandi', 'D242507008', '9800000001', 'Computer Science & Technology', 3, 100, 'Good'),
('Golam Simnani', 'D242507005', '9800000002', 'Computer Science & Technology', 3, 100, 'Good'),
('Arpan Das', 'D242507010', '9800000003', 'Computer Science & Technology', 3, 85, 'Good'),
('Sayan Dey', 'D242507004', '9800000004', 'Computer Science & Technology', 3, 60, 'Medium'),
('Chandan Dutta', 'D242507013', '9800000005', 'Computer Science & Technology', 3, 40, 'Bad'),
('Deepak Kr Shaw', 'D242507009', '9800000006', 'Computer Science & Technology', 3, 100, 'Good'),
('Augnik Biswas', 'D232405788', '9800000007', 'Computer Science & Technology', 3, 75, 'Medium'),
('Mukul Ghosh', 'D232405785', '9800000008', 'Computer Science & Technology', 2, 35, 'Bad');
INSERT INTO books (title, author, genre, isbn, book_code, total_copies, available_copies) VALUES
('Introduction to Algorithms', 'Thomas H. Cormen', 'Computer Science', '978-0262033848', 'BK001', 3, 3),
('Clean Code', 'Robert C. Martin', 'Computer Science', '978-0132350884', 'BK002', 2, 2),
('The Pragmatic Programmer', 'Andrew Hunt', 'Computer Science', '978-0135957059', 'BK003', 2, 2),
('Database System Concepts', 'Abraham Silberschatz', 'Computer Science', '978-0078022159', 'BK004', 4, 4),
('Computer Networks', 'Andrew Tanenbaum', 'Computer Science', '978-0132126953', 'BK005', 3, 3),
('Operating System Concepts', 'Abraham Silberschatz', 'Computer Science', '978-1118063330', 'BK006', 3, 3),
('Atomic Habits', 'James Clear', 'Self Help', '978-0735211292', 'BK007', 2, 2),
('The Alchemist', 'Paulo Coelho', 'Fiction', '978-0062315007', 'BK008', 3, 3),
('Rich Dad Poor Dad', 'Robert Kiyosaki', 'Finance', '978-1612680194', 'BK009', 2, 2),
('Wings of Fire', 'A.P.J. Abdul Kalam', 'Biography', '978-8173711466', 'BK010', 2, 2),
('Python Crash Course', 'Eric Matthes', 'Computer Science', '978-1593279288', 'BK011', 3, 3),
('Deep Learning', 'Ian Goodfellow', 'Computer Science', '978-0262035613', 'BK012', 2, 2),
('The Psychology of Money', 'Morgan Housel', 'Finance', '978-0857197689', 'BK013', 2, 2),
('Ikigai', 'Hector Garcia', 'Self Help', '978-0143130727', 'BK014', 2, 2),
('Zero to One', 'Peter Thiel', 'Business', '978-0804139021', 'BK015', 2, 2);