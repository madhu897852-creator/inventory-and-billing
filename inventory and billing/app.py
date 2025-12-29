
from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database connection function
def get_db_connection():
    conn = sqlite3.connect('inventory.db')
    conn.row_factory = sqlite3.Row
    return conn

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Product page
@app.route("/products", methods=["GET", "POST"])
def products():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create table if not exists
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            quantity INTEGER
        )
    """)

    if request.method == "POST":
        name = request.form["name"]
        price = request.form["price"]
        quantity = request.form["quantity"]

        cursor.execute(
            "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
            (name, price, quantity)
        )
        conn.commit()
        conn.close()
        return redirect("/products")

    products = cursor.execute("SELECT * FROM products").fetchall()
    conn.close()

    return render_template("products.html", products=products)

# Supplier Management
@app.route("/suppliers", methods=["GET", "POST"])
def suppliers():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    """)

    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]

        cursor.execute(
            "INSERT INTO suppliers (name, phone, email) VALUES (?, ?, ?)",
            (name, phone, email)
        )
        conn.commit()
        conn.close()
        return redirect("/suppliers")

    suppliers = cursor.execute("SELECT * FROM suppliers").fetchall()
    conn.close()

    return render_template("suppliers.html", suppliers=suppliers)

# Stock Management
@app.route("/stock", methods=["GET", "POST"])
def stock():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create stock table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            supplier_id INTEGER,
            added_quantity INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    products = cursor.execute("SELECT * FROM products").fetchall()
    suppliers = cursor.execute("SELECT * FROM suppliers").fetchall()

    if request.method == "POST":
        product_id = request.form["product_id"]
        supplier_id = request.form["supplier_id"]
        quantity = int(request.form["quantity"])

        # Insert stock record
        cursor.execute(
            "INSERT INTO stock (product_id, supplier_id, added_quantity) VALUES (?, ?, ?)",
            (product_id, supplier_id, quantity)
        )

        # Update product quantity
        cursor.execute(
            "UPDATE products SET quantity = quantity + ? WHERE id = ?",
            (quantity, product_id)
        )

        conn.commit()
        conn.close()
        return redirect("/stock")

    stock_data = cursor.execute("""
        SELECT stock.id, products.name AS product, suppliers.name AS supplier,
               stock.added_quantity, stock.date
        FROM stock
        JOIN products ON stock.product_id = products.id
        JOIN suppliers ON stock.supplier_id = suppliers.id
        ORDER BY stock.date DESC
    """).fetchall()

    conn.close()
    return render_template(
        "stock.html",
        products=products,
        suppliers=suppliers,
        stock_data=stock_data
    )

# Billing & Invoice
@app.route("/billing", methods=["GET", "POST"])
def billing():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER,
            price REAL,
            tax REAL,
            total REAL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    products = cursor.execute("SELECT * FROM products").fetchall()

    if request.method == "POST":
        product_id = int(request.form["product_id"])
        quantity = int(request.form["quantity"])

        product = cursor.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()

        price = product["price"] * quantity
        tax = price * 0.18   # 18% GST
        total = price + tax

        # Save sale
        cursor.execute("""
            INSERT INTO sales (product_id, quantity, price, tax, total)
            VALUES (?, ?, ?, ?, ?)
        """, (product_id, quantity, price, tax, total))

        # Reduce stock
        cursor.execute("""
            UPDATE products SET quantity = quantity - ?
            WHERE id = ?
        """, (quantity, product_id))

        conn.commit()
        conn.close()
        return redirect("/billing")

    sales = cursor.execute("""
        SELECT sales.id, products.name, sales.quantity,
               sales.price, sales.tax, sales.total, sales.date
        FROM sales
        JOIN products ON sales.product_id = products.id
        ORDER BY sales.date DESC
    """).fetchall()

    conn.close()
    return render_template("billing.html", products=products, sales=sales)

# Sales Reports
@app.route("/reports")
def reports():
    conn = get_db_connection()
    cursor = conn.cursor()

    summary = cursor.execute("""
        SELECT 
            SUM(quantity) AS total_items,
            SUM(price) AS total_sales,
            SUM(tax) AS total_tax,
            SUM(total) AS grand_total
        FROM sales
    """).fetchone()

    sales = cursor.execute("""
        SELECT sales.id, products.name, sales.quantity,
               sales.price, sales.tax, sales.total, sales.date
        FROM sales
        JOIN products ON sales.product_id = products.id
        ORDER BY sales.date DESC
    """).fetchall()

    conn.close()
    return render_template("reports.html", summary=summary, sales=sales)
@app.route("/tax")
def tax():
    conn = get_db_connection()
    cursor = conn.cursor()

    taxes = cursor.execute("""
        SELECT id, tax, date FROM sales
        ORDER BY date DESC
    """).fetchall()

    conn.close()
    return render_template("tax.html", taxes=taxes)

if __name__ == "__main__":
    app.run(debug=True)

import sqlite3

def get_db():
    return sqlite3.connect("inventory.db")
conn = get_db()
cursor = conn.cursor()
conn.commit()