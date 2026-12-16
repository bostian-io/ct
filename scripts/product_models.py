from sqlalchemy import create_engine, String, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from typing import Optional
from datetime import datetime

# ---- Engine: connect to SQLite database file ---
engine = create_engine(
    "sqlite:///product_catalog.db",
    echo=False # change to 'True' if you want to see the SQL printed that SQLAlchemy generates
)

# --- Base class: all models inherit ---
class Base(DeclarativeBase):
    pass

# --- Application models ---
class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(500))

    def __repr__(self) -> str:
        return f"Category(id={self.id}, name='{self.name}', description = '{self.description}')"

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    price: Mapped[float] = mapped_column(nullable=False)
    in_stock: Mapped[bool] = mapped_column(default=True)
    category_name: Mapped[str] = mapped_column(String(100), nullable=False)

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name='{self.name}', price={self.price}, in_stock={self.in_stock}, category_name='{self.category_name}')"

# --- create the tables from the models ---
Base.metadata.drop_all(engine) # drop and recreate the existing tables before inserting
Base.metadata.create_all(engine)
print("\nTables created successfully!")

# --- create a session ---
with Session(engine) as session:
    electronics = Category(name="electronics", description="Electronics department")
    kitchen = Category(name="kitchen", description="Kitchen and cookware department")
    books = Category(name="books", description="Books and magazines department")
    clothing = Category(name="clothing", description="Apparel and accessories department")

    bose_soundbar = Product(name="Bose Soundbar", price=49.99, in_stock=True, category_name="electronics")
    wireless_mouse = Product(name="Wireless Mouse", price=24.99, in_stock=True, category_name="electronics")
    blender = Product(name="Blender", price=39.99, in_stock=True, category_name="kitchen")
    chef_knife = Product(name="Chef Knife", price=29.99, in_stock=False, category_name="kitchen")
    python_cookbook = Product(name="Python Cookbook", price=34.99, in_stock=True, category_name="books")
    mystery_novel = Product(name="Mystery Novel", price=12.99, in_stock=True, category_name="books")
    rain_jacket = Product(name="Rain Jacket", price=59.99, in_stock=True, category_name="clothing")
    wool_socks = Product(name="Wool Socks", price=9.99, in_stock=False, category_name="clothing")

    categories = [electronics, kitchen, books, clothing]
    products = [bose_soundbar, wireless_mouse, blender, chef_knife, python_cookbook, mystery_novel, rain_jacket, wool_socks]

    session.add_all(categories + products)
    session.commit()

    print("\nCategories added:")
    for c in session.scalars(select(Category)):
        print(f"Name: {c.name}, Description: {c.description}")

    print("\nProducts added:")
    for p in session.scalars(select(Product)):
        print(f"Name: {p.name}, Category: {p.category_name}")

# --- query data ---
print("\n=== All categories ===")
all_categories = session.query(Category).all()
for category in all_categories:
    print(f"Name: {category.name}")

print("\n=== In-stock products ===")
avaiable = session.query(Product).filter_by(in_stock=True).all()
for product in avaiable:
    print(f"Name: {product.name}")

print("\n=== Products under $50 ===")
under_fifty = session.query(Product).filter(Product.price < 50).all()
for product in under_fifty:
    print(f"Name: {product.name}, Price ${product.price:.2f}")