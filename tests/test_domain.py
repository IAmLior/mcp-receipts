"""Tests for domain models and exceptions."""
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
import pytest

from src.domain import (
    Receipt,
    ValidationError,
    NotFoundError,
    StorageError,
    ConflictError,
)


class TestReceipt:
    """Test Receipt entity validation."""

    def test_valid_receipt(self):
        """Test creating a valid receipt."""
        receipt = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=datetime(2026, 1, 3, 12, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        assert receipt.payer_name == "John Doe"
        assert receipt.amount == Decimal("100.00")

    def test_empty_payer_name(self):
        """Test receipt with empty payer name."""
        with pytest.raises(ValidationError, match="payer_name cannot be empty"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="",
                payee_name="Jane Smith",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )

    def test_empty_payee_name(self):
        """Test receipt with empty payee name."""
        with pytest.raises(ValidationError, match="payee_name cannot be empty"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="John Doe",
                payee_name="   ",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )

    def test_zero_amount(self):
        """Test receipt with zero amount."""
        with pytest.raises(ValidationError, match="amount must be greater than zero"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="John Doe",
                payee_name="Jane Smith",
                amount=Decimal("0"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("0"),
                total_amount=Decimal("0"),
            )

    def test_negative_amount(self):
        """Test receipt with negative amount."""
        with pytest.raises(ValidationError, match="amount must be greater than zero"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="John Doe",
                payee_name="Jane Smith",
                amount=Decimal("-10.00"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("0"),
                total_amount=Decimal("0"),
            )

    def test_empty_currency(self):
        """Test receipt with empty currency."""
        with pytest.raises(ValidationError, match="currency cannot be empty"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="John Doe",
                payee_name="Jane Smith",
                amount=Decimal("100.00"),
                currency="",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )

    def test_negative_vat(self):
        """Test receipt with negative VAT."""
        with pytest.raises(ValidationError, match="vat_amount cannot be negative"):
            Receipt(
                id=uuid4(),
                serial_number="RCP-20260103-000001",
                payer_name="John Doe",
                payee_name="Jane Smith",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("-1.00"),
                total_amount=Decimal("99.00"),
            )

    def test_empty_serial_number(self):
        """Test receipt with empty serial number."""
        with pytest.raises(ValidationError, match="serial_number cannot be empty"):
            Receipt(
                id=uuid4(),
                serial_number="",
                payer_name="John Doe",
                payee_name="Jane Smith",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime.utcnow(),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )

    def test_receipt_is_frozen(self):
        """Test that receipt is immutable."""
        receipt = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime.utcnow(),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        with pytest.raises(Exception):  # FrozenInstanceError
            receipt.amount = Decimal("200.00")


class TestExceptions:
    """Test domain exceptions."""

    def test_validation_error(self):
        """Test ValidationError."""
        error = ValidationError("Invalid data")
        assert str(error) == "Invalid data"

    def test_not_found_error(self):
        """Test NotFoundError."""
        error = NotFoundError("Receipt not found")
        assert str(error) == "Receipt not found"

    def test_storage_error(self):
        """Test StorageError."""
        error = StorageError("Database error")
        assert str(error) == "Database error"

    def test_conflict_error(self):
        """Test ConflictError."""
        error = ConflictError("Duplicate serial")
        assert str(error) == "Duplicate serial"
