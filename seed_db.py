import sqlite3, random
from datetime import date, timedelta

random.seed(42)
con = sqlite3.connect("mis.db")
con.executescript("""
DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS regions;

CREATE TABLE regions   (region_id INTEGER PRIMARY KEY, region_name TEXT NOT NULL, manager TEXT);
CREATE TABLE products  (product_id INTEGER PRIMARY KEY, product_name TEXT NOT NULL,
                        category TEXT NOT NULL, unit_price REAL NOT NULL);
CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT NOT NULL,
                        segment TEXT, region_id INTEGER REFERENCES regions(region_id));
CREATE TABLE orders    (order_id INTEGER PRIMARY KEY, order_date TEXT NOT NULL,
                        customer_id INTEGER REFERENCES customers(customer_id),
                        product_id  INTEGER REFERENCES products(product_id),
                        quantity INTEGER NOT NULL, discount_pct REAL DEFAULT 0,
                        revenue REAL NOT NULL);
CREATE INDEX idx_orders_date ON orders(order_date);
""")

regions = [(1,"North","Anil"),(2,"South","Priya"),(3,"East","Rahul"),(4,"West","Sneha")]
products = [(1,"Laptop","Electronics",55000),(2,"Phone","Electronics",22000),
            (3,"Office Chair","Furniture",7500),(4,"Desk","Furniture",12000),
            (5,"Notebook Pack","Stationery",300),(6,"Printer","Electronics",9000)]
con.executemany("INSERT INTO regions VALUES (?,?,?)", regions)
con.executemany("INSERT INTO products VALUES (?,?,?,?)", products)

customers = [(i, f"Customer {i}", random.choice(["SMB","Enterprise","Retail"]),
              random.randint(1,4)) for i in range(1,101)]
con.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers)

start = date(2025, 1, 1)
rows = []
for oid in range(1, 3001):
    p = random.choice(products)
    qty = random.randint(1, 10)
    disc = random.choice([0, 0, 5, 10])
    rev = round(p[3] * qty * (1 - disc/100), 2)
    d = start + timedelta(days=random.randint(0, 540))
    rows.append((oid, d.isoformat(), random.randint(1,100), p[0], qty, disc, rev))
con.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", rows)
con.commit(); con.close()
print("mis.db created")