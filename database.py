import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "amazon_clone.db"


PRODUCTS = [
    (
        "Echo Dot Smart Speaker",
        "Compact smart speaker with crisp sound and voice control.",
        49.99,
        "Electronics",
        "https://images.unsplash.com/photo-1543512214-318c7553f230?auto=format&fit=crop&w=800&q=80",
        42,
    ),
    (
        "Wireless Noise-Canceling Headphones",
        "Comfortable over-ear headphones with long battery life.",
        129.99,
        "Electronics",
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80",
        25,
    ),
    (
        "Everyday Cotton T-Shirt",
        "Soft cotton crewneck tee available in classic colors.",
        18.50,
        "Fashion",
        "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80",
        80,
    ),
    (
        "Stainless Steel Water Bottle",
        "Insulated bottle that keeps drinks cold for 24 hours.",
        24.95,
        "Home",
        "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=800&q=80",
        60,
    ),
    (
        "Ergonomic Office Chair",
        "Adjustable support chair for comfortable workdays.",
        219.00,
        "Office",
        "https://images.unsplash.com/photo-1580480055273-228ff5388ef8?auto=format&fit=crop&w=800&q=80",
        15,
    ),
    (
        "Hardcover Mystery Novel",
        "A fast-paced mystery for weekend reading.",
        14.99,
        "Books",
        "https://images.unsplash.com/photo-1544947950-fa07a98d237f?auto=format&fit=crop&w=800&q=80",
        100,
    ),
]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL NOT NULL,
                category TEXT NOT NULL,
                image_url TEXT NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                address TEXT NOT NULL,
                total REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            conn.executemany(
                """
                INSERT INTO products
                    (name, description, price, category, image_url, stock)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                PRODUCTS,
            )


def list_products(query="", category=""):
    sql = "SELECT * FROM products WHERE 1 = 1"
    params = []

    if query:
        sql += " AND (LOWER(name) LIKE ? OR LOWER(description) LIKE ?)"
        like_query = f"%{query.lower()}%"
        params.extend([like_query, like_query])

    if category:
        sql += " AND category = ?"
        params.append(category)

    sql += " ORDER BY id DESC"

    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def list_categories():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM products ORDER BY category"
        ).fetchall()
        return [row["category"] for row in rows]


def get_product(product_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()


def create_order(customer_name, email, address, items, total):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO orders (customer_name, email, address, total)
            VALUES (?, ?, ?, ?)
            """,
            (customer_name, email, address, total),
        )
        order_id = cursor.lastrowid

        conn.executemany(
            """
            INSERT INTO order_items (order_id, product_id, quantity, unit_price)
            VALUES (?, ?, ?, ?)
            """,
            [
                (order_id, item["product"]["id"], item["quantity"], item["product"]["price"])
                for item in items
            ],
        )

        return order_id
