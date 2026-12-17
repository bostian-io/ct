from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

engine = create_engine("sqlite:///contacts.db", echo=False)

class Base(DeclarativeBase):
    pass

# === model ===
class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20))
    favorite: Mapped[bool] = mapped_column(default=False)

    def __repr__(self) -> str:
        star = "★ " if self.favorite else ""
        return f"{star}{self.first_name} {self.last_name} <{self.email}>"

Base.metadata.drop_all(engine) # start fresh each time during development
Base.metadata.create_all(engine)

# === functions ===
# --- adding contacts ---
def add_contact(first_name, last_name, email, phone=None):
    with Session(engine) as session:
        contact = Contact(first_name=first_name, last_name=last_name, email=email, phone=phone)
        session.add(contact)
        session.commit()
        session.refresh(contact)
        print(f"Created contact: {contact.first_name} {contact.last_name}")

# --- querying contacts ---
def list_contacts():
    with Session(engine) as session:
        return session.query(Contact).order_by(Contact.last_name, Contact.first_name).all()

def find_contact(email):
    with Session(engine) as session:
        return session.query(Contact).filter_by(email=email).first()

# --- updating contacts ---
def update_phone(email, new_phone):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"Contact at email '{Contact.email}' not found.")
            return None

        contact.phone = new_phone
        session.commit()
        session.refresh(contact)
        return contact

def toggle_favorite(email):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"Contact at email '{email}' not found.")
            return None

        contact.favorite = not contact.favorite  # toggles True to False, False to True
        session.commit()
        session.refresh(contact)
        return contact

# --- deleting contacts
def delete_contact(email):
    with Session(engine) as session:
        contact = session.query(Contact).filter_by(email=email).first()
        if contact is None:
            print(f"Contact at email '{email}' not found.")
            return
        
        name = f"{contact.first_name} {contact.last_name}"  # capture full name before deleting
        session.delete(contact)
        session.commit()
        print(f"Deleted: {name}")    

# === application ===
print("===== Adding Contacts =====")
add_contact("Mark", "Richardson", "m.richardson@aol.com", "904-855-9004")
add_contact("Ava", "Chen", "ava.chen@example.com", "555-0101")
add_contact("Liam", "Patel", "liam.patel@example.com")
add_contact("Noah", "Adams", "noah.adams@example.com", "555-0102")
add_contact("Zoe", "Bennett", "zoe.bennett@example.com", "555-0103")

print("\n===== All Contacts =====")
for contact in list_contacts():
    print(contact)

print("\n===== Find Contact =====")
found = find_contact("ava.chen@example.com")
print(found)

print("\n===== Update Phone =====")
updated = update_phone("liam.patel@example.com", "555-9999")
if updated is not None:
    print(f"Updated {updated.first_name} {updated.last_name}'s phone number to {updated.phone}.")
else:
    print("Couldn't find a contact with that email address.")

print("\n===== Toggle Favorites =====")
print(toggle_favorite("ava.chen@example.com"))       # False -> True
print(toggle_favorite("m.richardson@aol.com"))       # False -> True

print("\n===== Delete One =====")
delete_contact("noah.adams@example.com")

print("\n===== All Contacts Again =====")
for contact in list_contacts():
    print(contact)