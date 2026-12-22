from sqlalchemy import create_engine, String, Integer, ForeignKey, Table, Column, Date
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session
from datetime import date

engine = create_engine("sqlite:///library.db", echo=False)


class Base(DeclarativeBase):
    pass


book_authors = Table(
    "book_authors",
    Base.metadata,
    Column("book_id",   Integer, ForeignKey("books.id"),   primary_key=True),
    Column("author_id", Integer, ForeignKey("authors.id"), primary_key=True),
)


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    bio: Mapped[str | None] = mapped_column(String, nullable=True)

    books: Mapped[list["Book"]] = relationship(
        secondary=book_authors,
        back_populates="authors",
    )

    def __repr__(self) -> str:
        return f"Author(id={self.id}, name='{self.name}')"


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    membership_date: Mapped[date] = mapped_column(Date, default=date.today)

    borrowings: Mapped[list["Borrowing"]] = relationship(back_populates="member")

    def __repr__(self) -> str:
        return f"Member(id={self.id}, name='{self.name}', email='{self.email}')"


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    isbn: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    year_published: Mapped[int | None] = mapped_column(Integer, nullable=True)
    available_copies: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    authors: Mapped[list[Author]] = relationship(
        secondary=book_authors,
        back_populates="books",
    )
    borrowings: Mapped[list["Borrowing"]] = relationship(back_populates="book")

    def __repr__(self) -> str:
        return f"Book(id={self.id}, title='{self.title}', isbn='{self.isbn}')"


class Borrowing(Base):  # set up as an assocation object because the relationship requires additional data in the same association table
    __tablename__ = "borrowings"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=False)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    checkout_date: Mapped[date] = mapped_column(Date, nullable=False)
    return_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    book: Mapped[Book] = relationship(back_populates="borrowings")
    member: Mapped[Member] = relationship(back_populates="borrowings")

    def __repr__(self) -> str:
        return (
            f"Borrowing(id={self.id}, book_id={self.book_id}, "
            f"member_id={self.member_id}, checkout_date={self.checkout_date}, "
            f"return_date={self.return_date})"
        )


def init_db():
    """Create all tables in the database. Call once before using any other functions."""
    Base.metadata.create_all(engine)