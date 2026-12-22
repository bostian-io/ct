import json
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import date
from models import init_db, engine, Book, Author, Member, Borrowing
from crud import add_author, add_book, add_member, checkout_book, return_book


def seed():
    """Load sample data from sample_data.json and insert it into the database."""
    init_db()

    with open("sample_data.json") as f:
        data = json.load(f)

    for author_data in data["authors"]:
        add_author(author_data["name"], author_data.get("bio")) # use .get for the optional column

    for book_data in data["books"]:
        book = add_book(book_data["title"], book_data["isbn"],
                        book_data.get("year_published"),
                        book_data.get("available_copies", 1))
    
        with Session(engine) as session:
            db_book = session.get(Book, book.id)
            for author_name in book_data["authors"]:
                author = session.scalars(
                    select(Author).where(Author.name == author_name)
                ).one()
                db_book.authors.append(author)
            session.commit()

    for member_data in data["members"]:
        add_member(member_data["name"], member_data["email"])

    for borrowing_data in data["borrowings"]:
        with Session(engine) as session:
            book = session.scalars(
                select(Book).where(Book.isbn == borrowing_data["book_isbn"])
            ).one()
            member = session.scalars(
                select(Member).where(Member.email == borrowing_data["member_email"])
            ).one()

        borrowing = checkout_book(book.id, member.id)

        if borrowing_data.get("return_date"): # for borrowings that have a return_date, call return_book() to mark them returned
            return_book(borrowing.id)

            with Session(engine) as session: # overwrite today's dates with the ones from the JSON
                record = session.get(Borrowing, borrowing.id)
                record.checkout_date = date.fromisoformat(borrowing_data["checkout_date"])
                if borrowing_data.get("return_date"):
                    record.return_date = date.fromisoformat(borrowing_data["return_date"])
                session.commit()

    print("Seed complete!")


if __name__ == "__main__":
    seed()