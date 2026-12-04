import sqlite3

connection = sqlite3.connect('school.db')
cursor = connection.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        grade INTEGER NOT NULL,
        gpa REAL
    )
""")

def add_student(name, grade, gpa):
    cursor.execute("INSERT INTO students (name, grade, gpa) VALUES (?, ?, ?)", (name, grade, gpa))
    connection.commit()

def get_all_students():
    cursor.execute("SELECT * FROM students")
    return cursor.fetchall()

def get_student_by_id(student_id):
    cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
    return cursor.fetchone()

def update_student_gpa(student_id, new_gpa):
    cursor.execute("UPDATE students SET gpa = ? WHERE id = ?", (new_gpa, student_id))
    connection.commit()

def delete_student(student_id):
    cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
    connection.commit()

students = [
    ('Alice Johnson', 10, 3.8),
    ('Bob Smith', 11, 3.5),
    ('Charlie Brown', 12, 3.9),
    ('Diana Prince', 10, 4.0),
    ('Edward Elric', 11, 3.7),
]

for name, grade, gpa in students:
    add_student(name, grade, gpa)

for row in get_all_students():
    print(row)

update_student_gpa(1, 2.5)
delete_student(2)

for row in get_all_students():
    print(row)