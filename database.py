"""
Canteen Rush AI - Database Layer
SQLite persistence with users, menu, and orders tables.
"""

import sqlite3
import random
from datetime import datetime

DB_FILE = "canteen.db"


def get_connection():
    """Get database connection with row factory."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database tables and seed data."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table (Security Layer)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            roll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            pin TEXT NOT NULL
        )
    """)
    
    # Create menu table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL UNIQUE,
            price INTEGER NOT NULL,
            avg_prep_time INTEGER NOT NULL,
            image_url TEXT,
            is_available INTEGER DEFAULT 1
        )
    """)
    
    # Create orders table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_id TEXT NOT NULL,
            student_name TEXT NOT NULL,
            student_id TEXT NOT NULL,
            item_name TEXT NOT NULL,
            status TEXT DEFAULT 'Received',
            order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            predicted_pickup_time TEXT
        )
    """)
    
    # Seed menu data if empty
    cursor.execute("SELECT COUNT(*) FROM menu")
    if cursor.fetchone()[0] == 0:
        menu_items = [
            ("Burger", 80, 8, "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=300"),
            ("Pasta", 120, 12, "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=300"),
            ("Coffee", 40, 3, "https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=300"),
            ("Sandwich", 60, 5, "https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=300"),
            ("Dosa", 70, 7, "https://images.unsplash.com/photo-1668236543090-82eb5eace9b0?w=300"),
        ]
        cursor.executemany(
            "INSERT INTO menu (item_name, price, avg_prep_time, image_url) VALUES (?, ?, ?, ?)",
            menu_items
        )
    
    conn.commit()
    conn.close()


def register_user(roll_no: str, name: str, pin: str) -> bool:
    """Register a new user. Returns True if successful, False if roll_no exists."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (roll_no, name, pin) VALUES (?, ?, ?)",
            (roll_no, name, pin)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def verify_user(roll_no: str, pin: str) -> str | None:
    """Verify user credentials. Returns name if valid, None otherwise."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM users WHERE roll_no = ? AND pin = ?",
        (roll_no, pin)
    )
    result = cursor.fetchone()
    conn.close()
    return result["name"] if result else None


def get_menu():
    """Get all available menu items."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu WHERE is_available = 1")
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


def get_all_menu():
    """Get all menu items (for vendor view)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM menu")
    items = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return items


def add_order(student_name: str, student_id: str, item_name: str, prediction: str) -> str:
    """Add a new order and return the generated Token ID."""
    token_id = f"#CR-{random.randint(10, 99)}"
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO orders (token_id, student_name, student_id, item_name, predicted_pickup_time)
           VALUES (?, ?, ?, ?, ?)""",
        (token_id, student_name, student_id, item_name, prediction)
    )
    conn.commit()
    conn.close()
    return token_id


def get_active_orders():
    """Get all orders that are not 'Collected' or 'Expired'."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT * FROM orders 
           WHERE status NOT IN ('Collected', 'Expired')
           ORDER BY order_time ASC"""
    )
    orders = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return orders


def get_active_orders_count() -> int:
    """Get count of active orders for congestion calculation."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM orders WHERE status NOT IN ('Collected', 'Expired')"
    )
    count = cursor.fetchone()[0]
    conn.close()
    return count


def update_status(order_id: int, new_status: str) -> bool:
    """Update order status. Returns True if successful."""
    valid_statuses = ['Received', 'Preparing', 'Ready', 'Collected', 'Expired']
    if new_status not in valid_statuses:
        return False
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE orders SET status = ? WHERE id = ?",
        (new_status, order_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def toggle_availability(item_name: str) -> bool:
    """Toggle the is_available flag for a menu item (86 logic)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE menu SET is_available = NOT is_available WHERE item_name = ?",
        (item_name,)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


def get_item_prep_time(item_name: str) -> int:
    """Get preparation time for a menu item."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT avg_prep_time FROM menu WHERE item_name = ?",
        (item_name,)
    )
    result = cursor.fetchone()
    conn.close()
    return result["avg_prep_time"] if result else 5
