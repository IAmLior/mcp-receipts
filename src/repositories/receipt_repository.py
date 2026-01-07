"""Repository interface for receipt persistence."""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from src.domain import Receipt


class ReceiptRepository(ABC):
    """Abstract repository interface for receipt persistence."""

    @abstractmethod
    def save(self, receipt: Receipt) -> None:
        """
        Save a receipt to the repository.

        Args:
            receipt: Receipt entity to save

        Raises:
            StorageError: If save operation fails
            ConflictError: If receipt with same ID or serial already exists
        """
        pass

    @abstractmethod
    def get_by_id(self, receipt_id: UUID) -> Receipt:
        """
        Retrieve a receipt by its ID.

        Args:
            receipt_id: UUID of the receipt

        Returns:
            Receipt entity

        Raises:
            NotFoundError: If receipt is not found
            StorageError: If retrieval operation fails
        """
        pass

    @abstractmethod
    def get_by_serial(self, serial_number: str) -> Receipt:
        """
        Retrieve a receipt by its serial number.

        Args:
            serial_number: Serial number of the receipt

        Returns:
            Receipt entity

        Raises:
            NotFoundError: If receipt is not found
            StorageError: If retrieval operation fails
        """
        pass

    @abstractmethod
    def list(
        self,
        payer_name: Optional[str] = None,
        payee_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Receipt]:
        """
        List receipts with optional filters.

        Args:
            payer_name: Filter by payer name (exact match)
            payee_name: Filter by payee name (exact match)
            start_date: Filter by created_at >= start_date
            end_date: Filter by created_at <= end_date

        Returns:
            List of matching receipts (may be empty)

        Raises:
            StorageError: If list operation fails
        """
        pass

    @abstractmethod
    def update(self, receipt: Receipt) -> None:
        """
        Update an existing receipt in the repository.

        Args:
            receipt: Receipt entity to update

        Raises:
            NotFoundError: If receipt does not exist
            StorageError: If update operation fails
        """
        pass

    @abstractmethod
    def delete(self, receipt_id: UUID) -> None:
        """
        Delete a receipt from the repository.

        Args:
            receipt_id: UUID of the receipt to delete

        Raises:
            NotFoundError: If receipt does not exist
            StorageError: If delete operation fails
        """
        pass
