"""Create a synthetic retail database (SQLite) for the analysis."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
DB = Path(__file__).resolve().parent.parent / "data" / "retail.db"

REGIONS = ["North", "South", "East", "West"]
SEGMENTS = ["Consumer", "Corporate", "Small Business"]
CATEGORIES = {
    "Electronics": [("Laptop", 900, .70), ("Headphones", 120, .60), ("Smartphone", 650, .72), ("Monitor", 280, .68)],
    "Furniture": [("Office Chair", 220, .55), ("Desk", 340, .50), ("Bookshelf", 150, .52)],
    "Office Supplies": [("Notebook", 6, .75), ("Pen Pack", 9, .78), ("Printer Paper", 25, .70), ("Stapler", 14, .74)],
    "Clothing": [("T-Shirt", 18, .65), ("Jacket", 95, .58), ("Sneakers", 70, .60)],
}

def main():
    DB.parent.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.executescript("""
    CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, name TEXT, segment TEXT, region TEXT, signup_date TEXT);
    CREATE TABLE products (product_id INTEGER PRIMARY KEY, product_name TEXT, category TEXT, unit_price REAL, unit_cost REAL);
    CREATE TABLE orders (order_id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers, order_date TEXT, discount REAL);
    CREATE TABLE order_items (item_id INTEGER PRIMARY KEY, order_id INTEGER REFERENCES orders,
                              product_id INTEGER REFERENCES products, quantity INTEGER);
    """)

    for i in range(1, 501):
        cur.execute("INSERT INTO customers VALUES (?,?,?,?,?)",
                    (i, f"Customer {i}", random.choices(SEGMENTS, [.55, .25, .20])[0],
                     random.choice(REGIONS), str(date(2022, 1, 1) + timedelta(days=random.randint(0, 700)))))

    pid, products = 1, []
    for cat, items in CATEGORIES.items():
        for name, price, margin in items:
            cur.execute("INSERT INTO products VALUES (?,?,?,?,?)", (pid, name, cat, price, round(price * (1 - margin), 2)))
            products.append(pid); pid += 1

    start, end = date(2023, 1, 1), date(2024, 12, 31)
    days = (end - start).days
    item_id = 0
    for oid in range(1, 12001):
        d = start + timedelta(days=random.randint(0, days))
        # built-in seasonality: a summer slump (Jun/Jul) so the trend chart has a story
        if d.month in (6, 7) and random.random() < .35:
            continue
        discount = random.choices([0, .05, .10, .20, .30], [.45, .2, .15, .12, .08])[0]
        cur.execute("INSERT INTO orders VALUES (?,?,?,?)", (oid, random.randint(1, 500), str(d), discount))
        for _ in range(random.randint(1, 4)):
            item_id += 1
            cur.execute("INSERT INTO order_items VALUES (?,?,?,?)",
                        (item_id, oid, random.choice(products), random.randint(1, 5)))
    con.commit()
    n = cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    print(f"Created {DB} with {n} orders")
    con.close()

if __name__ == "__main__":
    main()
