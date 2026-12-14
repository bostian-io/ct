import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

conn.executescript("""
    CREATE TABLE members (
        id   INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        tier TEXT NOT NULL DEFAULT 'standard'  -- 'standard' or 'premium'
    );

    CREATE TABLE books (
        id     INTEGER PRIMARY KEY,
        title  TEXT NOT NULL,
        genre  TEXT NOT NULL,
        pages  INTEGER
    );

    CREATE TABLE checkouts (
        id          INTEGER PRIMARY KEY,
        member_id   INTEGER REFERENCES members(id),
        book_id     INTEGER REFERENCES books(id),
        checkout_date TEXT NOT NULL,       -- stored as 'YYYY-MM-DD' strings
        return_date   TEXT                 -- NULL if not returned
    );

    INSERT INTO members VALUES
      (1, 'Alice Chen',    'premium'),
      (2, 'Bob Martinez',  'standard'),
      (3, 'Carol Singh',   'premium'),
      (4, 'Dan Okafor',    'standard'),
      (5, 'Elena Petrov',  'premium');

    INSERT INTO books VALUES
      (1,  'The Hobbit',               'Fantasy',  310),
      (2,  'Dune',                     'Sci-Fi',   688),
      (3,  'Pride and Prejudice',      'Classic',  432),
      (4,  'Neuromancer',              'Sci-Fi',   271),
      (5,  'Good Omens',               'Fantasy',  413),
      (6,  'Nineteen Eighty-Four',     'Classic',  328),
      (7,  'The Left Hand of Darkness','Sci-Fi',   286),
      (8,  'Jane Eyre',                'Classic',  507),
      (9,  'American Gods',            'Fantasy',  635),
      (10, 'Foundation',               'Sci-Fi',   244);

    INSERT INTO checkouts VALUES
      (1,  1, 1,  '2024-01-05', '2024-01-19'),
      (2,  1, 2,  '2024-01-20', '2024-02-03'),
      (3,  1, 5,  '2024-02-10', '2024-02-24'),
      (4,  2, 3,  '2024-01-08', '2024-01-22'),
      (5,  2, 6,  '2024-02-01', NULL),
      (6,  3, 2,  '2024-01-15', '2024-01-29'),
      (7,  3, 4,  '2024-02-05', '2024-02-19'),
      (8,  3, 7,  '2024-03-01', NULL),
      (9,  4, 10, '2024-01-20', '2024-02-03'),
      (10, 5, 1,  '2024-02-01', '2024-02-15'),
      (11, 5, 9,  '2024-02-20', NULL),
      (12, 1, 8,  '2024-03-05', NULL);
""")
conn.commit()
print("Database setup complete.")

# ======================
# == database queries ==
# ======================

cursor.execute("""
    SELECT m.name, COUNT(c.id) as checkout_count
    FROM members m
    INNER JOIN checkouts c ON m.id = c.member_id
    GROUP BY m.id, m.name
    ORDER BY checkout_count DESC
""")

print("\nCheckouts per member (most active first):")
for row in cursor.fetchall():
    print(f"  {row['name']}: {row['checkout_count']}")

cursor.execute("""
    SELECT b.genre, COUNT(c.id) as checkout_count
    FROM books b
    INNER JOIN checkouts c ON b.id = c.book_id
    GROUP BY b.genre
    ORDER BY checkout_count DESC
""")

print("\nCheckouts per genre (most active first):")
for row in cursor.fetchall():
    print(f"  {row['genre']}: {row['checkout_count']}")

cursor.execute("""
    SELECT m.name, COUNT(c.id) as checkout_count
    FROM members m
    INNER JOIN checkouts c ON m.id = c.member_id
    GROUP BY m.id, m.name
    HAVING checkout_count > 2
    ORDER BY checkout_count DESC
""")

print("\nMembers with more than 2 checkouts:")
for row in cursor.fetchall():
    print(f"  {row['name']}: {row['checkout_count']}")

cursor.execute("""
    SELECT b.genre, AVG(b.pages) AS avg_pages
    FROM books b
    GROUP BY b.genre
    ORDER BY avg_pages DESC
""")

print("\nAverage book length by genre:")
for row in cursor.fetchall():
    print(f"  {row['genre']}: {row['avg_pages']:.1f} pages")


cursor.execute("""
    SELECT m.name, COUNT(c.id) as checkout_count
    FROM members m
    INNER JOIN checkouts c ON m.id = c.member_id
    GROUP BY m.id, m.name
    HAVING COUNT (c.id) > (SELECT AVG(cnt) FROM (SELECT COUNT(id) AS cnt FROM checkouts GROUP BY member_id) AS member_counts)
    ORDER BY checkout_count DESC
""")

print("\nMembers with above-average checkouts:")
for row in cursor.fetchall():
    print(f"  {row['name']}: {row['checkout_count']}")