import sqlite3

import pandas as pd

# --- Set up the SQLite database ---
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE sales (
        product TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        quarter TEXT NOT NULL
    )
""")

sales_data = [
    ("Widget A", "Electronics", 29.99, 150, "2025-Q1"),
    ("Widget B", "Electronics", 49.99, 89, "2025-Q1"),
    ("Gadget X", "Accessories", 15.99, 300, "2025-Q1"),
    ("Widget A", "Electronics", 29.99, 200, "2025-Q2"),
    ("Gadget Y", "Accessories", 22.99, 175, "2025-Q2"),
    ("Widget C", "Electronics", 79.99, 50, "2025-Q2"),
    ("Gadget X", "Accessories", 15.99, 280, "2025-Q2"),
    ("Widget B", "Electronics", 49.99, 120, "2025-Q3"),
]

cursor.executemany(
    "INSERT INTO sales VALUES (?, ?, ?, ?, ?)", sales_data
)
conn.commit()

# --- Set up the same data as a pandas DataFrame ---
df = pd.DataFrame(
    sales_data,
    columns=["product", "category", "unit_price", "quantity", "quarter"],
)

print("Data loaded in both SQL and pandas!\n")

# === question 1 === 
# --- SQL ---
print("=== SQL: total revenue per product ===")
cursor.execute("""
    SELECT product, SUM(unit_price * quantity) AS total_revenue
    FROM sales
    GROUP BY product
    ORDER BY total_revenue DESC
    """)
for row in cursor.fetchall():
    print(f"Product - {row[0]}: Total Revenue - ${row[1]:.2f}")

# --- pandas ----
print("\n=== pandas: total revenue per product ===")
total_revenue = (
    df.assign(revenue=df["unit_price"] * df["quantity"])
    .groupby("product")["revenue"]
    .sum()
    .sort_values(ascending=False)
)
for product, revenue in total_revenue.items():
    print(f"Product - {product}: Total Revenue - ${revenue:.2f}")

# === question 2 ===
# --- SQL ---
print("\n=== SQL: quarter with highest total quantity sold ===")
cursor.execute(
    """
    SELECT quarter, SUM(quantity) AS total_quantity
    FROM sales
    GROUP BY quarter
    ORDER BY total_quantity DESC
    """)
for row in cursor.fetchall():
    print(f"Quarter: {row[0]}, Quantity: {row[1]} units")

# --- pandas ---
print("\n=== pandas: quarter with most revenue ===")
qty_by_qtr = (df.groupby("quarter")["quantity"]).sum().sort_values(ascending=False)
for quarter, quantity in qty_by_qtr.items():
    print(f"Quarter: {quarter}, Quantity: {quantity} units")

# === question 3 ===
# --- SQL ---
print("\n=== SQL: average unit price per category ===")
cursor.execute(
    """
    SELECT category, AVG(unit_price) AS category_avg_price
    FROM sales
    GROUP BY category
    ORDER BY category_avg_price DESC
    """)
for row in cursor.fetchall():
    print(f"Category: {row[0]}, Average unit price: ${row[1]:.2f}")

# --- pandas ---
print("\n=== pandas: average unit price per category ===")
avg_category_price = (df.groupby("category")["unit_price"]).mean().sort_values(ascending=False)
for category, unit_price in avg_category_price.items():
    print(f"Category: {category}, Average unit price: ${unit_price:.2f}")

# === question 4 ===
# --- SQL ---
print("\n=== SQL: products with total quantities over 200 across all quarters ===")
cursor.execute(
    """
    SELECT product, SUM(quantity) AS total_quantity
    FROM sales
    GROUP BY product
    HAVING total_quantity > 200
    ORDER BY total_quantity DESC
    """)
for row in cursor.fetchall():
    print(f"Product: {row[0]}, Total Quantity: {row[1]} units")

# --- pandas ---
print("\n=== pandas: products with total quantities over 200 across all quarters ===")
over_200 = (
    df.groupby("product")["quantity"]
    .sum()
    .loc[lambda s: s > 200]
    .sort_values(ascending=False)
)
for product, quantity in over_200.items():
    print(f"Product: {product}, Total Quantity: {quantity} units")

# === pd.read_sql ===
print("\n=== SQL to PD: products with total quantities over 300 across all quarters ===")
query = """
    SELECT product, SUM(quantity) AS total_quantity
    FROM sales
    GROUP BY product
    HAVING total_quantity > 300
    ORDER BY total_quantity DESC
"""
results_df = pd.read_sql(query, conn)
print(results_df.to_string(index=False))