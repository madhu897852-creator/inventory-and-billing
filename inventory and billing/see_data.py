import sqlite3

conn = sqlite3.connect("inventory.db")
cursor = conn.cursor()

# PRODUCTS
cursor.executemany(
    "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
    [
        ("Laptop", 55000, 20),
        ("Mouse", 500, 100),
        ("Keyboard", 1200, 50),
        ("Monitor", 15000, 25)
    ]
)

# SUPPLIERS
cursor.executemany(
    "INSERT INTO suppliers (name, phone, email) VALUES (?, ?, ?)",
    [
        ("Tech Distributors", "9876543210", "tech@suppliers.com"),
        ("Office World", "9123456780", "office@world.com")
    ]
)

# STOCK
cursor.executemany(
    "INSERT INTO stock (product_id, supplier_id, added_quantity) VALUES (?, ?, ?)",
    [
        (1, 1, 10),
        (2, 1, 30),
        (3, 2, 20)
    ]
)

# SALES
cursor.executemany(
    "INSERT INTO sales (product_id, quantity, price, tax, total) VALUES (?, ?, ?, ?, ?)",
    [
        (1, 2, 110000, 19800, 129800),
        (2, 5, 2500, 450, 2950)
    ]
)

conn.commit()
conn.close()

print("✅ Demo data inserted successfully!")
