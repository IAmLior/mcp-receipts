"""Receipt service for business logic operations."""
import logging
from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import uuid4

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
