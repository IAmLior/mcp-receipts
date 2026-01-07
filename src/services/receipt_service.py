"""Receipt service for business logic operations."""
import logging
from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from uuid import UUID, uuid4

from src.domain import Receipt
from src.repositories import ReceiptRepository
from src.db import SerialNumberGenerator
from src.services.vat_calculator import VATCalculator


class ReceiptService:
    """Service layer for receipt business logic."""

    def __init__(
        self,
        repository: ReceiptRepository,
        serial_generator: SerialNumberGenerator,
        vat_calculator: VATCalculator,
        logger: logging.Logger,
    ) -> None:
        """
        Initialize receipt service.

        Args:
            repository: Repository for receipt persistence
            serial_generator: Generator for unique serial numbers
            vat_calculator: Calculator for VAT computations
            logger: Logger instance for operation logging
        """
        self._repository = repository
        self._serial_generator = serial_generator
        self._vat_calculator = vat_calculator
        self._logger = logger

    def create_receipt(
        self,
        payer_name: str,
        payee_name: str,
        amount: Decimal,
        currency: str,
        description: Optional[str] = None,
        created_at: Optional[datetime] = None,
    ) -> Receipt:
        """
        Create a new receipt with VAT calculation and persistence.

        Args:
            payer_name: Name of the person/entity paying
            payee_name: Name of the person/entity receiving payment
            amount: Base amount before VAT
            currency: Currency code (e.g., "USD", "ILS")
            description: Optional description of the transaction
            created_at: Optional timestamp (defaults to current time)

        Returns:
            Created receipt entity

        Raises:
            ValidationError: If validation fails
            StorageError: If save operation fails
            ConflictError: If receipt with same ID or serial exists
        """
        # Use provided timestamp or current time
        timestamp = created_at or datetime.utcnow()

        # Generate unique serial number
        serial_number = self._serial_generator.generate(timestamp)

        # Calculate VAT and total
        vat_amount = self._vat_calculator.calculate_vat(amount)
        total_amount = self._vat_calculator.calculate_total(amount)

        # Create receipt entity (validation happens in __post_init__)
        receipt = Receipt(
            id=uuid4(),
            serial_number=serial_number,
            payer_name=payer_name,
            payee_name=payee_name,
            amount=amount,
            currency=currency,
            description=description,
            created_at=timestamp,
            vat_amount=vat_amount,
            total_amount=total_amount,
        )

        # Persist receipt
        self._repository.save(receipt)

        self._logger.info(
            f"Created receipt {receipt.serial_number} for "
            f"{payer_name} -> {payee_name}: "
            f"{amount} {currency} (total: {total_amount})"
        )

        return receipt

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
        self._logger.debug(f"Retrieving receipt by ID: {receipt_id}")
        receipt = self._repository.get_by_id(receipt_id)
        self._logger.info(f"Retrieved receipt {receipt.serial_number}")
        return receipt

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
        self._logger.debug(f"Retrieving receipt by serial: {serial_number}")
        receipt = self._repository.get_by_serial(serial_number)
        self._logger.info(f"Retrieved receipt {receipt.serial_number}")
        return receipt

    def search(
        self,
        payer_name: Optional[str] = None,
        payee_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Receipt]:
        """
        Search receipts with optional filters.

        Args:
            payer_name: Filter by payer name (exact match)
            payee_name: Filter by payee name (exact match)
            start_date: Filter by created_at >= start_date
            end_date: Filter by created_at <= end_date

        Returns:
            List of matching receipts (may be empty)

        Raises:
            StorageError: If search operation fails
        """
        self._logger.debug(
            f"Searching receipts with filters: payer={payer_name}, "
            f"payee={payee_name}, start_date={start_date}, end_date={end_date}"
        )
        receipts = self._repository.list(
            payer_name=payer_name,
            payee_name=payee_name,
            start_date=start_date,
            end_date=end_date,
        )
        self._logger.info(f"Found {len(receipts)} receipts")
        return receipts

    def update_description(
        self, receipt_id: UUID, new_description: Optional[str]
    ) -> Receipt:
        """
        Update the description of an existing receipt.

        Args:
            receipt_id: UUID of the receipt to update
            new_description: New description (can be None to clear)

        Returns:
            Updated receipt entity

        Raises:
            NotFoundError: If receipt is not found
            StorageError: If update operation fails
        """
        self._logger.debug(f"Updating description for receipt: {receipt_id}")
        
        # Get existing receipt
        receipt = self._repository.get_by_id(receipt_id)
        
        # Create updated receipt with new description
        updated_receipt = Receipt(
            id=receipt.id,
            serial_number=receipt.serial_number,
            payer_name=receipt.payer_name,
            payee_name=receipt.payee_name,
            amount=receipt.amount,
            currency=receipt.currency,
            description=new_description,
            created_at=receipt.created_at,
            vat_amount=receipt.vat_amount,
            total_amount=receipt.total_amount,
        )
        
        # Update in repository
        self._repository.update(updated_receipt)
        
        self._logger.info(f"Updated description for receipt {receipt.serial_number}")
        return updated_receipt

    def delete(self, receipt_id: UUID) -> None:
        """
        Delete a receipt.

        Args:
            receipt_id: UUID of the receipt to delete

        Raises:
            NotFoundError: If receipt is not found
            StorageError: If delete operation fails
        """
        self._logger.debug(f"Deleting receipt: {receipt_id}")
        
        # Get receipt first to log details
        receipt = self._repository.get_by_id(receipt_id)
        
        # Delete from repository
        self._repository.delete(receipt_id)
        
        self._logger.info(f"Deleted receipt {receipt.serial_number}")

