"""Receipt domain entity."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID
from typing import Optional

from .exceptions import ValidationError


@dataclass(frozen=True)
class Receipt:
    """
    Receipt domain entity representing a financial transaction.

    Attributes:
        id: Unique identifier (UUID)
        serial_number: Human-readable unique serial number
        payer_name: Name of the person/entity paying
        payee_name: Name of the person/entity receiving payment
        amount: Base amount before VAT
        currency: Currency code (e.g., "USD", "ILS")
        description: Optional description of the transaction
        created_at: Timestamp when receipt was created
        vat_amount: Calculated VAT amount
        total_amount: Total amount including VAT
    """

    id: UUID
    serial_number: str
    payer_name: str
    payee_name: str
    amount: Decimal
    currency: str
    description: Optional[str]
    created_at: datetime
    vat_amount: Decimal
    total_amount: Decimal

    def __post_init__(self) -> None:
        """Validate receipt data after initialization."""
        self._validate()

    def _validate(self) -> None:
        """
        Validate receipt fields.

        Raises:
            ValidationError: If any validation rule fails
        """
        if not self.payer_name or not self.payer_name.strip():
            raise ValidationError("payer_name cannot be empty")

        if not self.payee_name or not self.payee_name.strip():
            raise ValidationError("payee_name cannot be empty")

        if self.amount <= 0:
            raise ValidationError("amount must be greater than zero")

        if not self.currency or not self.currency.strip():
            raise ValidationError("currency cannot be empty")

        if self.vat_amount < 0:
            raise ValidationError("vat_amount cannot be negative")

        if self.total_amount <= 0:
            raise ValidationError("total_amount must be greater than zero")

        if not self.serial_number or not self.serial_number.strip():
            raise ValidationError("serial_number cannot be empty")
