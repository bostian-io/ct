import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

conn.executescript("""
    CREATE TABLE departments (
        id       INTEGER PRIMARY KEY,
        name     TEXT NOT NULL,
        location TEXT NOT NULL
    );

    CREATE TABLE employees (
        id            INTEGER PRIMARY KEY,
        name          TEXT NOT NULL,
        role          TEXT NOT NULL,
        salary        INTEGER NOT NULL,
        department_id INTEGER REFERENCES departments(id)
    );

    CREATE TABLE projects (
        id          INTEGER PRIMARY KEY,
        title       TEXT NOT NULL,
        employee_id INTEGER REFERENCES employees(id)  -- the project lead
    );

    INSERT INTO departments VALUES
      (1, 'Engineering', 'San Francisco'),
      (2, 'Marketing',   'New York'),
      (3, 'Finance',     'Chicago'),
      (4, 'HR',          'Austin');

    INSERT INTO employees VALUES
      (1,  'Priya Nair',      'Engineering Manager', 165000, 1),
      (2,  'Marcus Webb',     'Senior Engineer',     140000, 1),
      (3,  'Yuki Sato',       'Software Engineer',   115000, 1),
      (4,  'Omar Haddad',     'DevOps Engineer',     125000, 1),
      (5,  'Sofia Rossi',     'Marketing Director',  130000, 2),
      (6,  'Liam O''Brien',   'Content Strategist',   85000, 2),
      (7,  'Nadia Kowalski',  'Financial Analyst',    95000, 3),
      (8,  'Tomás Silva',     'Controller',          120000, 3),
      (9,  'Amara Mensah',    'HR Generalist',        78000, 4);

    INSERT INTO projects VALUES
      (1, 'Platform Migration',      1),
      (2, 'API Redesign',            2),
      (3, 'Brand Refresh',           5),
      (4, 'Budget Automation',       8),
      (5, 'Infrastructure Hardening', 4);
""")
conn.commit()
print("Database setup complete.")

# ======================
# == database queries ==
# ======================

cursor.execute("""
    SELECT e.name, e.role, d.name AS department
    FROM employees e
    INNER JOIN departments d ON d.id = e.department_id
""")

print("\nAll employees with role and depatment name:")
print("-" * 50)
for row in cursor.fetchall():
    print(f"Name: {row['name']}, Role: {row['role']}, Department: {row['department']}")

cursor.execute("""
    SELECT d.name
    FROM departments d
    LEFT JOIN employees e ON d.id = e.department_id
    GROUP BY d.name
""")

print("\nAll departments:")
print("-" * 50)
for row in cursor.fetchall():
    print(f"Department: {row['name']}")

cursor.execute("""
    SELECT e.name, p.title
    FROM employees e
    LEFT JOIN projects p ON e.id = p.employee_id
    GROUP BY e.name 
""")

print("\nProject Leads:")
print("-" * 50)
for row in cursor.fetchall():
    print(f"Employee: {row['name']}, Project Lead: {row['title']}")

cursor.execute("""
    SELECT e.name, p.title
    FROM employees e
    LEFT JOIN projects p ON e.id = p.employee_id
    WHERE p.id IS NULL
""")

print("\nEmployees who are not project leads:")
print("-" * 50)
for row in cursor.fetchall():
    print(f"Employee: {row['name']}, Project Lead: {row['title']}")

cursor.execute("""
    SELECT p.title, e.name AS employee, d.name AS department
    FROM projects p
    LEFT JOIN employees e ON p.employee_id = e.id
    LEFT JOIN departments d ON e.department_id = d.id
    GROUP BY p.title
""")

print("\nProjects, projects leads, and their departments:")
print("-" * 50)
for row in cursor.fetchall():
    print(f"Project: {row['title']}, Project Lead: {row['employee']}, Department: {row['department']}")