"""Tests for receipt service."""
import tempfile
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from unittest.mock import Mock
import pytest

from src.services import ReceiptService, VATCalculator
from src.repositories import SQLiteReceiptRepository
from src.db import SerialNumberGenerator, init_database
from src.logging import setup_logger
from src.domain import ValidationError


class TestReceiptService:
    """Test receipt service business logic."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)

        logger = setup_logger(__name__, "ERROR")
        init_database(path, logger)

        yield path

        # Cleanup
        Path(path).unlink(missing_ok=True)

    @pytest.fixture
    def service(self, temp_db):
        """Create receipt service with all dependencies."""
        logger = setup_logger(__name__, "ERROR")
        repository = SQLiteReceiptRepository(temp_db, logger)
        serial_generator = SerialNumberGenerator(temp_db, logger)
        vat_calculator = VATCalculator(Decimal("0.17"))

        return ReceiptService(
            repository=repository,
            serial_generator=serial_generator,
            vat_calculator=vat_calculator,
            logger=logger,
        )

    def test_create_receipt(self, service):
        """Test creating a receipt with all calculations."""
        # Use fixed timestamp for deterministic test
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        receipt = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=timestamp,
        )

        assert receipt.payer_name == "John Doe"
        assert receipt.payee_name == "Jane Smith"
        assert receipt.amount == Decimal("100.00")
        assert receipt.currency == "USD"
        assert receipt.description == "Test payment"
        assert receipt.created_at == timestamp
        assert receipt.vat_amount == Decimal("17.00")
        assert receipt.total_amount == Decimal("117.00")
        assert receipt.serial_number == "RCP-20260103-000001"

    def test_create_receipt_without_description(self, service):
        """Test creating receipt without description."""
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        receipt = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("50.00"),
            currency="ILS",
            created_at=timestamp,
        )

        assert receipt.description is None
        assert receipt.amount == Decimal("50.00")

    def test_create_receipt_auto_timestamp(self, service):
        """Test creating receipt with automatic timestamp."""
        receipt = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("50.00"),
            currency="USD",
        )

        # Timestamp should be set automatically
        assert receipt.created_at is not None
        assert isinstance(receipt.created_at, datetime)

    def test_create_multiple_receipts(self, service):
        """Test creating multiple receipts with unique serials."""
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        receipt1 = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            created_at=timestamp,
        )

        receipt2 = service.create_receipt(
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            created_at=timestamp,
        )

        assert receipt1.serial_number == "RCP-20260103-000001"
        assert receipt2.serial_number == "RCP-20260103-000002"
        assert receipt1.id != receipt2.id

    def test_create_receipt_validation_error(self, service):
        """Test that validation errors are propagated."""
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        with pytest.raises(ValidationError):
            service.create_receipt(
                payer_name="",  # Invalid: empty name
                payee_name="Jane Smith",
                amount=Decimal("100.00"),
                currency="USD",
                created_at=timestamp,
            )

    def test_create_receipt_vat_calculation(self, service):
        """Test VAT calculation in receipt creation."""
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        receipt = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("58.82"),
            currency="USD",
            created_at=timestamp,
        )

        # 58.82 * 0.17 = 10.00 (rounded)
        assert receipt.vat_amount == Decimal("10.00")
        assert receipt.total_amount == Decimal("68.82")

    def test_create_receipt_persisted(self, service, temp_db):
        """Test that created receipt is persisted to database."""
        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        receipt = service.create_receipt(
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            created_at=timestamp,
        )

        # Verify persistence by creating new repository and retrieving
        logger = setup_logger(__name__, "ERROR")
        new_repository = SQLiteReceiptRepository(temp_db, logger)
        retrieved = new_repository.get_by_id(receipt.id)

        assert retrieved.serial_number == receipt.serial_number
        assert retrieved.amount == receipt.amount
