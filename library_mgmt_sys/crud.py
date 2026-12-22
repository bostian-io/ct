from models import engine, Book, Author, Member, Borrowing
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select
from datetime import date, timedelta


# ──────────────────────────────────────────
# CREATE
# ──────────────────────────────────────────

def add_book(title: str, isbn: str, year_published: int = None,
             available_copies: int = 1):
    """Add a new book to the database. Returns the created Book object."""
    with Session(engine) as session:
        book = Book(title=title, isbn=isbn, year_published=year_published, available_copies=available_copies)
        session.add(book)
        session.commit()
        session.refresh(book)
        print(f"Book added: {book.title}, Available copies: {book.available_copies}")
        return book

def add_author(name: str, bio: str = None):
    """Add a new author. Returns the created Author object."""
    with Session(engine) as session:
        author = Author(name=name, bio=bio)
        session.add(author)
        session.commit()
        session.refresh(author)
        print(f"Author added: {author.name}")
        return author

def add_member(name: str, email: str):
    """
    Register a new member with today's date as membership_date.
    Returns the created Member object.
    """
    with Session(engine) as session:
        member = Member(name=name, email=email)
        session.add(member)
        session.commit()
        session.refresh(member)
        print(f"Member added: {member.name}, Email: {member.email}")
        return member

def checkout_book(book_id: int, member_id: int):
    """
    Check out a book to a member.
    Decrements available_copies by 1 and sets checkout_date to today.
    Raises ValueError if available_copies == 0.
    Returns the created Borrowing object.
    """
    with Session(engine) as session:
           book = session.get(Book, book_id)
           if book is None:
               raise ValueError(f"Book {book_id} not found.")
   
           member = session.get(Member, member_id)
           if member is None:
               raise ValueError(f"Member {member_id} not found.")
   
           if book.available_copies == 0:
               raise ValueError(f"'{book.title}' is not available.")
   
           borrowing = Borrowing(
               book_id=book.id,
               member_id=member.id,
               checkout_date=date.today(),
           )
           book.available_copies -= 1
   
           session.add(borrowing)
           session.commit()
           session.refresh(borrowing)
           return borrowing

# ──────────────────────────────────────────
# READ
# ──────────────────────────────────────────

def list_books():
    """Return a list of all Book objects."""
    with Session(engine) as session:
        stmt = select(Book).order_by(Book.title)
        return session.scalars(stmt).all()
           
def search_books_by_title(title: str):
    """Return books whose title contains the given string (case-insensitive)."""
    with Session(engine) as session:
        stmt = select(Book).where(Book.title.icontains(title, autoescape=True))
        return session.scalars(stmt).all()
        
def find_books_by_author(author_name: str):
    """Return all books associated with an author whose name contains author_name."""
    with Session(engine) as session:
        stmt = select(Book).join(Book.authors).where(Author.name.icontains(author_name, autoescape=True))
        return session.scalars(stmt).all()

def find_member_by_name(member_name: str):
    """Return all members whose name contains member_name."""
    with Session(engine) as session:
        stmt = select(Member).where(Member.name.icontains(member_name, autoescape=True))
        return session.scalars(stmt).all()

def list_member_borrowings(member_id: int):
    """Return all active (unreturned) Borrowing objects for the given member."""
    with Session(engine) as session:
        stmt = select(Borrowing).options(selectinload(Borrowing.book)).where(Borrowing.member_id == member_id,Borrowing.return_date.is_(None))
        return session.scalars(stmt).all()

def list_overdue_books(days: int = 14):
    """
    Return Borrowing objects where return_date is NULL and
    checkout_date is more than `days` days ago.
    """
    cutoff = date.today() - timedelta(days=days)
    with Session(engine) as session:
        stmt = select(Borrowing).options(selectinload(Borrowing.book)).where(Borrowing.return_date.is_(None),Borrowing.checkout_date < cutoff)
        return session.scalars(stmt).all()

# ──────────────────────────────────────────
# UPDATE
# ──────────────────────────────────────────

def return_book(borrowing_id: int):
    """
    Mark a borrowing as returned.
    Sets return_date to today and increments book.available_copies by 1.
    Raises ValueError if the borrowing is not found or already returned.
    """
    with Session(engine) as session:
        borrowing = session.get(Borrowing, borrowing_id)
        if borrowing is None:
            raise ValueError(f"Borrowing {borrowing_id} not found.")
        if borrowing.return_date is not None:
            raise ValueError(f"Borrowing {borrowing_id} was already returned on {borrowing.return_date}")

        borrowing.return_date = date.today()
        borrowing.book.available_copies += 1
        session.commit()
        session.refresh(borrowing)
        return borrowing

def update_member_email(member_id: int, new_email: str):
    """Update the email address for a member. Returns the updated Member object."""
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            raise ValueError(f"Member {member_id} not found.")

        member.email = new_email
        session.commit()
        session.refresh(member)
        return member

# ──────────────────────────────────────────
# DELETE
# ──────────────────────────────────────────

def delete_book(book_id: int):
    """
    Delete a book from the database.
    Raises ValueError if the book has any active (unreturned) borrowings.
    """
    with Session(engine) as session:
        book = session.get(Book, book_id)
        if book is None:
            raise ValueError(f"Book {book_id} not found.")
        if any(b.return_date is None for b in book.borrowings):
            raise ValueError(f"Book {book_id} has active unreturned borrowings. Cannot be deleted until returned.")

        for b in book.borrowings:
            session.delete(b)
        session.delete(book)
        session.commit()        

def delete_member(member_id: int):
    """
    Delete a member from the database.
    Raises ValueError if the member has any active (unreturned) borrowings.
    """
    with Session(engine) as session:
        member = session.get(Member, member_id)
        if member is None:
            raise ValueError(f"Member {member_id} not found.")

        if any(b.return_date is None for b in member.borrowings):
            raise ValueError(f"Member {member_id} has active borrowings; cannot delete.")

        for b in member.borrowings:
            session.delete(b)
        session.delete(member)
        session.commit()
