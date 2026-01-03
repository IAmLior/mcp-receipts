"""Database connection and initialization utilities."""
import sqlite3
import logging
from typing import Optional


def get_db_connection(db_path: str) -> sqlite3.Connection:
    """
    Create and return a database connection.

    Args:
        db_path: Path to SQLite database file

    Returns:
        SQLite connection object
    """
    conn = sqlite3.Connection(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_database(db_path: str, logger: Optional[logging.Logger] = None) -> None:
    """
    Initialize database schema.

    Creates tables if they don't exist:
    - receipts: stores receipt data
    - counters: stores sequence counters for serial generation

    Args:
        db_path: Path to SQLite database file
        logger: Optional logger for operation logging
    """
    if logger:
        logger.info(f"Initializing database at {db_path}")

    conn = get_db_connection(db_path)
    try:
        cursor = conn.cursor()

        # Create receipts table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS receipts (
                id TEXT PRIMARY KEY,
                serial_number TEXT UNIQUE NOT NULL,
                payer_name TEXT NOT NULL,
                payee_name TEXT NOT NULL,
                amount TEXT NOT NULL,
                currency TEXT NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL,
                vat_amount TEXT NOT NULL,
                total_amount TEXT NOT NULL
            )
            """
        )

        # Create index on serial_number for fast lookups
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_serial_number
            ON receipts(serial_number)
            """
        )

        # Create index on created_at for date range queries
        cursor.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_created_at
            ON receipts(created_at)
            """
        )

        # Create counters table for serial number generation
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS counters (
                name TEXT PRIMARY KEY,
                value INTEGER NOT NULL
            )
            """
        )

        # Initialize receipt_serial counter if not exists
        cursor.execute(
            """
            INSERT OR IGNORE INTO counters (name, value)
            VALUES ('receipt_serial', 0)
            """
        )

        conn.commit()

        if logger:
            logger.info("Database initialized successfully")

    except sqlite3.Error as e:
        conn.rollback()
        if logger:
            logger.error(f"Failed to initialize database: {e}")
        raise
    finally:
        conn.close()
