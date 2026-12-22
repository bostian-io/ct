from models import init_db
import crud


def handle_add_book():
    """Prompt for book details and add to the database."""
    title = input("Title: ").strip()
    isbn = input("ISBN: ").strip()
    year_input = input("Year published (blank for none): ").strip()
    year = int(year_input) if year_input else None
    copies_input = input("Available copies (default 1): ").strip()
    copies = int(copies_input) if copies_input else 1
    crud.add_book(title, isbn, year, copies)


def handle_add_member():
    """Prompt for member details and register in the database."""
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    crud.add_member(name, email)


def handle_search_books():
    """Prompt for a search term and display matching books."""
    title = input("Enter title search: ").strip()
    books = crud.search_books_by_title(title)
    for b in books:
        print(f"- {b.title} ({b.year_published}) — ISBN {b.isbn}")
    if not books:
        print("No books found.")


def handle_checkout():
    """Prompt for book ID and member ID, then check out the book."""
    books = crud.list_books()
    print("Available books:")
    for b in books:
        print(f"{b.id}. {b.title} — {b.available_copies} available")
    book_id = int(input("Book ID: "))
    member_id = int(input("Member ID: "))
    try:
        borrowing = crud.checkout_book(book_id, member_id)
        print(f"Checked out (borrowing id {borrowing.id}).")
    except ValueError as e:
        print(f"Error: {e}")


def handle_return():
    """Prompt for a borrowing ID and return the book."""
    borrowing_id = int(input("Borrowing ID: "))
    try:
        borrowing = crud.return_book(borrowing_id)
        print(f"Book returned. Return date: {borrowing.return_date}")
    except ValueError as e:
        print(f"Error: {e}")


def handle_member_borrowings():
    """Display all active borrowings for a member."""
    member_id = int(input("Member ID: "))
    borrowings = crud.list_member_borrowings(member_id)
    if not borrowings:
        print("No active borrowings.")
    for b in borrowings:
        print(f"- {b.book.title} — checked out {b.checkout_date}")


def handle_overdue():
    """Display all overdue borrowings."""
    borrowings = crud.list_overdue_books()
    if not borrowings:
        print("No overdue books.")
    for b in borrowings:
        print(f"- {b.book.title} — checked out {b.checkout_date} (member {b.member_id})")


def handle_find_member():
    """Display all members and their borrowings for members matching name search."""
    member_name = str(input("Member name: "))
    found_members = crud.find_member_by_name(member_name)
    if not found_members:
        print(f"\nMember by name of {member_name} not found.")
    for f in found_members:
        print(f"\nMember details -- Name: {f.name}, ID: {f.id}, e-mail: {f.email}")
        borrowings = crud.list_member_borrowings(f.id)
        if not borrowings:
            print(f"Member borrowings -- Name: {f.name} - No active borrowings.")
        for b in borrowings:
            print(f"Member borrowings -- Name: {f.name}, Title: {b.book.title}, Checked Out: {b.checkout_date}")


def main():
    init_db()

    while True:
        print("\n📚 Library Management System")
        print("1. Add a book")
        print("2. Add a member")
        print("3. Search books")
        print("4. Check out a book")
        print("5. Return a book")
        print("6. View member's borrowings")
        print("7. View overdue books")
        print("8. Search member by name")
        print("9. Exit")

        choice = input("\nChoose an option (1-9): ").strip()

        if choice == "1":
            handle_add_book()
        elif choice == "2":
            handle_add_member()
        elif choice == "3":
            handle_search_books()
        elif choice == "4":
            handle_checkout()
        elif choice == "5":
            handle_return()
        elif choice == "6":
            handle_member_borrowings()
        elif choice == "7":
            handle_overdue()
        elif choice == "8":
            handle_find_member()
        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1-9.")


if __name__ == "__main__":
    main()