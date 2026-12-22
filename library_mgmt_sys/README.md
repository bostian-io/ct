# Library Management System

A database-backed command-line application for managing a small library: books, authors, members, and borrowings, built with SQLAlchemy 2.0.

## Entity-Relationship Diagram

```mermaid
erDiagram
    AUTHORS ||--o{ BOOK_AUTHORS : "writes"
    BOOKS   ||--o{ BOOK_AUTHORS : "written by"
    BOOKS   ||--o{ BORROWINGS : "checked out"
    MEMBERS ||--o{ BORROWINGS : "borrows"

    AUTHORS {
        int id PK
        string name
        text bio "optional"
    }
    BOOKS {
        int id PK
        string title
        string isbn UK
        int year_published "nullable"
        int available_copies "default 1"
    }
    MEMBERS {
        int id PK
        string name
        string email UK
        date membership_date "default today"
    }
    BORROWINGS {
        int id PK
        int book_id FK
        int member_id FK
        date checkout_date
        date return_date "NULL = not returned"
    }
    BOOK_AUTHORS {
        int book_id PK,FK
        int author_id PK,FK
    }
```

## Project Demonstration
[Video Demonstration of the SQLAlchemy Command Line Application project](https://cap.so/s/ym3d20h67z56sbh)

## How the tables connect:

- **books ↔ authors** — many-to-many through the `book_authors` association table (composite primary key). A book can have multiple authors; an author can write multiple books.
- **books ↔ borrowings** — one-to-many. Each borrowing row points at one book.
- **members ↔ borrowings** — one-to-many. Each borrowing row points at one member.
- **borrowings** holds `checkout_date` and `return_date`; a `NULL` `return_date` means the book is still out.

## Run

```bash
# create the virtual environment & install dependencies (first time only)
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# seed the database with sample data (run once)
.venv/bin/python seed.py

# start the app
.venv/bin/python main.py
```

## Files

| File | Purpose |
|---|---|
| `models.py` | SQLAlchemy 2.0 models and database setup |
| `crud.py` | Create/read/update/delete functions |
| `main.py` | CLI menu — entry point |
| `seed.py` | Loads `sample_data.json` into the database |
| `sample_data.json` | Sample authors, books, members, borrowings |
