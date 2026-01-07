"""SQLite implementation of ReceiptRepository."""
import sqlite3
import logging
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID

from src.domain import Receipt, NotFoundError, StorageError, ConflictError
from src.repositories.receipt_repository import ReceiptRepository


class SQLiteReceiptRepository(ReceiptRepository):
    """SQLite implementation of receipt repository with transaction support."""

    def __init__(self, db_path: str, logger: logging.Logger) -> None:
        """
        Initialize SQLite repository.

        Args:
            db_path: Path to SQLite database file
            logger: Logger instance for operation logging
        """
        self._db_path = db_path
        self._logger = logger

    def _get_connection(self) -> sqlite3.Connection:
        """Create and return a database connection."""
        conn = sqlite3.Connection(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def save(self, receipt: Receipt) -> None:
        """Save a receipt to the database."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO receipts (
                    id, serial_number, payer_name, payee_name,
                    amount, currency, description, created_at,
                    vat_amount, total_amount
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(receipt.id),
                    receipt.serial_number,
                    receipt.payer_name,
                    receipt.payee_name,
                    str(receipt.amount),
                    receipt.currency,
                    receipt.description,
                    receipt.created_at.isoformat(),
                    str(receipt.vat_amount),
                    str(receipt.total_amount),
                ),
            )
            conn.commit()
            self._logger.info(f"Saved receipt {receipt.serial_number}")

        except sqlite3.IntegrityError as e:
            conn.rollback()
            self._logger.error(f"Conflict saving receipt: {e}")
            raise ConflictError(
                f"Receipt with ID {receipt.id} or serial "
                f"{receipt.serial_number} already exists"
            ) from e
        except sqlite3.Error as e:
            conn.rollback()
            self._logger.error(f"Storage error saving receipt: {e}")
            raise StorageError(f"Failed to save receipt: {e}") from e
        finally:
            conn.close()

    def get_by_id(self, receipt_id: UUID) -> Receipt:
        """Retrieve a receipt by its ID."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM receipts WHERE id = ?
                """,
                (str(receipt_id),),
            )
            row = cursor.fetchone()

            if row is None:
                raise NotFoundError(f"Receipt with ID {receipt_id} not found")

            return self._row_to_receipt(row)

        except sqlite3.Error as e:
            self._logger.error(f"Storage error retrieving receipt: {e}")
            raise StorageError(f"Failed to retrieve receipt: {e}") from e
        finally:
            conn.close()

    def get_by_serial(self, serial_number: str) -> Receipt:
        """Retrieve a receipt by its serial number."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM receipts WHERE serial_number = ?
                """,
                (serial_number,),
            )
            row = cursor.fetchone()

            if row is None:
                raise NotFoundError(
                    f"Receipt with serial {serial_number} not found"
                )

            return self._row_to_receipt(row)

        except sqlite3.Error as e:
            self._logger.error(f"Storage error retrieving receipt: {e}")
            raise StorageError(f"Failed to retrieve receipt: {e}") from e
        finally:
            conn.close()

    def list(
        self,
        payer_name: Optional[str] = None,
        payee_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Receipt]:
        """List receipts with optional filters."""
        conn = self._get_connection()
        try:
            # Build query with filters
            query = "SELECT * FROM receipts WHERE 1=1"
            params: List[str] = []

            if payer_name is not None:
                query += " AND payer_name = ?"
                params.append(payer_name)

            if payee_name is not None:
                query += " AND payee_name = ?"
                params.append(payee_name)

            if start_date is not None:
                query += " AND created_at >= ?"
                params.append(start_date.isoformat())

            if end_date is not None:
                query += " AND created_at <= ?"
                params.append(end_date.isoformat())

            query += " ORDER BY created_at DESC"

            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [self._row_to_receipt(row) for row in rows]

        except sqlite3.Error as e:
            self._logger.error(f"Storage error listing receipts: {e}")
            raise StorageError(f"Failed to list receipts: {e}") from e
        finally:
            conn.close()

    def _row_to_receipt(self, row: sqlite3.Row) -> Receipt:
        """Convert database row to Receipt entity."""
        return Receipt(
            id=UUID(row["id"]),
            serial_number=row["serial_number"],
            payer_name=row["payer_name"],
            payee_name=row["payee_name"],
            amount=Decimal(row["amount"]),
            currency=row["currency"],
            description=row["description"],
            created_at=datetime.fromisoformat(row["created_at"]),
            vat_amount=Decimal(row["vat_amount"]),
            total_amount=Decimal(row["total_amount"]),
        )

    def update(self, receipt: Receipt) -> None:
        """Update an existing receipt in the database."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE receipts SET
                    serial_number = ?,
                    payer_name = ?,
                    payee_name = ?,
                    amount = ?,
                    currency = ?,
                    description = ?,
                    created_at = ?,
                    vat_amount = ?,
                    total_amount = ?
                WHERE id = ?
                """,
                (
                    receipt.serial_number,
                    receipt.payer_name,
                    receipt.payee_name,
                    str(receipt.amount),
                    receipt.currency,
                    receipt.description,
                    receipt.created_at.isoformat(),
                    str(receipt.vat_amount),
                    str(receipt.total_amount),
                    str(receipt.id),
                ),
            )
            
            if cursor.rowcount == 0:
                raise NotFoundError(f"Receipt with ID {receipt.id} not found")
            
            conn.commit()
            self._logger.info(f"Updated receipt {receipt.serial_number}")

        except sqlite3.Error as e:
            conn.rollback()
            self._logger.error(f"Storage error updating receipt: {e}")
            raise StorageError(f"Failed to update receipt: {e}") from e
        finally:
            conn.close()

    def delete(self, receipt_id: UUID) -> None:
        """Delete a receipt from the database."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                DELETE FROM receipts WHERE id = ?
                """,
                (str(receipt_id),),
            )
            
            if cursor.rowcount == 0:
                raise NotFoundError(f"Receipt with ID {receipt_id} not found")
            
            conn.commit()
            self._logger.info(f"Deleted receipt {receipt_id}")

        except sqlite3.Error as e:
            conn.rollback()
            self._logger.error(f"Storage error deleting receipt: {e}")
            raise StorageError(f"Failed to delete receipt: {e}") from e
        finally:
            conn.close()

