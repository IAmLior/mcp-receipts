"""Concurrency-safe serial number generator using database counter."""
import sqlite3
import logging
from datetime import datetime

from src.domain import StorageError


class SerialNumberGenerator:
    """
    Thread-safe serial number generator backed by database counter.

    Serial format: RCP-YYYYMMDD-NNNNNN
    Example: RCP-20260103-000001
    """

    def __init__(self, db_path: str, logger: logging.Logger) -> None:
        """
        Initialize serial number generator.

        Args:
            db_path: Path to SQLite database file
            logger: Logger instance for operation logging
        """
        self._db_path = db_path
        self._logger = logger

    def generate(self, timestamp: datetime) -> str:
        """
        Generate a unique serial number.

        Uses database transaction with row-level locking to ensure
        no duplicates even under concurrent access.

        Args:
            timestamp: Timestamp to include in serial number

        Returns:
            Unique serial number string

        Raises:
            StorageError: If serial generation fails
        """
        conn = sqlite3.Connection(self._db_path)
        try:
            # Use IMMEDIATE transaction for write locking
            conn.isolation_level = "IMMEDIATE"
            cursor = conn.cursor()

            # Lock and increment counter atomically
            cursor.execute(
                """
                UPDATE counters
                SET value = value + 1
                WHERE name = 'receipt_serial'
                """
            )

            # Retrieve the new value
            cursor.execute(
                """
                SELECT value FROM counters
                WHERE name = 'receipt_serial'
                """
            )
            row = cursor.fetchone()

            if row is None:
                raise StorageError("Serial counter not initialized")

            counter_value = row[0]

            # Format serial: RCP-YYYYMMDD-NNNNNN
            date_part = timestamp.strftime("%Y%m%d")
            serial_number = f"RCP-{date_part}-{counter_value:06d}"

            conn.commit()
            self._logger.debug(f"Generated serial number: {serial_number}")

            return serial_number

        except sqlite3.Error as e:
            conn.rollback()
            self._logger.error(f"Failed to generate serial number: {e}")
            raise StorageError(f"Serial generation failed: {e}") from e
        finally:
            conn.close()
