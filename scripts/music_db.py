import sqlite3

connection = sqlite3.connect('music.db')
cursor = connection.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS artists (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        genre TEXT
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS albums (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        year INTEGER,
        artist_id INTEGER,
        FOREIGN KEY (artist_id) REFERENCES artists(id)
    )
""")

artists = [
    ('The Beatles', 'Rock'),
    ('Taylor Swift', 'Pop'),
    ('Miles Davis', 'Jazz'),
    ('Beyoncé', 'R&B'),
]

cursor.executemany("INSERT OR IGNORE INTO artists (name, genre) VALUES (?, ?)", artists)

albums = [
    ('Abbey Road', 1969, 1),
    ('1989', 2014, 2),
    ('Kind of Blue', 1959, 3),
    ('Lemonade', 2016, 4),
    ('Revolver', 1966, 1),
    ('Fearless', 2008, 2),
    ('Bitches Brew', 1970, 3),
]

cursor.executemany("INSERT OR IGNORE INTO albums (title, year, artist_id) VALUES (?, ?, ?)", albums)

connection.commit()

cursor.execute("SELECT * FROM albums")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, Title: {row[1]}, Year: {row[2]}, Artist ID: {row[3]}")

connection.close()

