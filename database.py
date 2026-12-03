"""SQLite setup and small database helpers for the restaurant application."""

import sqlite3


def get_connection(database_path):
    """Open a SQLite connection with named-column access and foreign keys enabled."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path):
    """Create the tables used by the application when they do not exist yet."""
    connection = get_connection(database_path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS foods (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL CHECK (price >= 0),
                description TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                total REAL NOT NULL CHECK (total >= 0),
                order_date TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS order_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                food_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL CHECK (quantity > 0),
                unit_price REAL NOT NULL CHECK (unit_price >= 0),
                FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
                FOREIGN KEY (food_id) REFERENCES foods(id) ON DELETE RESTRICT
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


def fetch_all(database_path, query, parameters=()):
    """Run a parameterized SELECT query and return all rows."""
    connection = get_connection(database_path)
    try:
        return connection.execute(query, parameters).fetchall()
    finally:
        connection.close()


def fetch_one(database_path, query, parameters=()):
    """Run a parameterized SELECT query and return one row, if present."""
    connection = get_connection(database_path)
    try:
        return connection.execute(query, parameters).fetchone()
    finally:
        connection.close()


def execute_write(database_path, query, parameters=()):
    """Run one parameterized write query and return its generated row ID."""
    connection = get_connection(database_path)
    try:
        with connection:
            cursor = connection.execute(query, parameters)
            return cursor.lastrowid
    finally:
        connection.close()
